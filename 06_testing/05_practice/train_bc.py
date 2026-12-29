"""Обучение BC-модели (CNN + MLP) на LeRobotDataset v3.0.

Запуск:
    python3 train_bc.py --train_dir dataset/train_1k --eval_dir dataset/eval --exp_name bc_1k --epochs 100 --batch_size 64 --lr 1e-4
    python3 train_bc.py --train_dir dataset/train_10k --eval_dir dataset/eval --exp_name bc_10k --epochs 100 --batch_size 64 --lr 1e-4
"""

import argparse
import os
import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.utils.tensorboard import SummaryWriter

from model import BCPolicy


def train_step(
    model,
    optimizer,
    obs_batch,
    action_batch,
    proprio_batch=None,
):
    optimizer.zero_grad(set_to_none=True)
    pred = model(obs_batch) if proprio_batch is None else model(obs=obs_batch, proprio=proprio_batch)
    if pred.shape != action_batch.shape:
        raise ValueError("Shape mismatch")
    loss = nn.functional.mse_loss(pred, action_batch)
    loss.backward()
    optimizer.step()
    return loss.item()


def parse_args():
    parser = argparse.ArgumentParser(description="Обучение BC-модели")
    parser.add_argument("--train_dir", type=str, required=True,
                        help="Корень тренировочного LeRobotDataset")
    parser.add_argument("--eval_dir", type=str, required=True,
                        help="Корень eval LeRobotDataset")
    parser.add_argument("--exp_name", type=str, required=True,
                        help="Название эксперимента (bc_1k, bc_10k)")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--batch_size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--num_workers", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--obs_mode",
        choices=["image", "both", "proprio"],
        default="image",
        help="Наблюдения BC-политики: image, both или proprio",
    )
    parser.add_argument(
        "--proprio_encoder_type",
        choices=["mlp", "identity"],
        default="mlp",
        help="Ablation proprio: MLP или прямая конкатенация после нормализации",
    )
    return parser.parse_args()


class EpisodeDataset(Dataset):
    """Чтение выбранных каналов из LeRobot v3."""
    def __init__(self, data_dir: str, obs_mode: str = "image"):
        from lerobot.datasets.lerobot_dataset import LeRobotDataset

        if obs_mode not in ("image", "proprio", "both"):
            raise ValueError(obs_mode)
        self.obs_mode = obs_mode
        self.dataset = LeRobotDataset(
            repo_id="local/practice4",
            root=data_dir,
            video_backend="torchcodec",
        )
        print(
            f"Loaded {self.dataset.meta.total_episodes} episodes, "
            f"{len(self)} steps from {data_dir}"
        )

    def __len__(self):
        return len(self.dataset)

    def __getitem__(self, idx):
        sample = self.dataset[idx]
        out = {"action": sample["action"].float()}
        if self.obs_mode != "proprio":
            out["image"] = sample["observation.images.front"].float()
        if self.obs_mode != "image":
            out["proprio"] = sample["observation.proprio"].float()
        return out


def compute_proprio_stats(dataset):
    values = torch.stack([dataset[i]["proprio"] for i in range(len(dataset))]).float()
    return values.mean(0), values.std(0, unbiased=False)


def inputs(batch, model, device):
    return (batch["image"].to(device) if model.use_image else None,
            batch["proprio"].to(device) if model.use_proprio else None)


@torch.no_grad()
def evaluate(model, eval_loader, criterion, device):
    model.eval()
    total = count = 0
    for batch in eval_loader:
        rgb, proprio = inputs(batch, model, device)
        target = batch["action"].to(device)
        total += len(target) * criterion(model(obs=rgb, proprio=proprio), target).item()
        count += len(target)
    if not count:
        raise ValueError("Empty evaluation dataset")
    return total / count


def main():
    args = parse_args()
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    train_dataset = EpisodeDataset(args.train_dir, obs_mode=args.obs_mode)
    eval_dataset = EpisodeDataset(args.eval_dir, obs_mode=args.obs_mode)

    mean, std = compute_proprio_stats(train_dataset) if args.obs_mode != "image" else (None, None)
    model = BCPolicy(use_image=args.obs_mode != "proprio", use_proprio=args.obs_mode != "image",
                     proprio_mean=mean, proprio_std=std,
                     proprio_encoder_type=args.proprio_encoder_type).to(device)

    pin = (device == "cuda")
    train_loader = DataLoader(
        train_dataset, batch_size=args.batch_size, shuffle=True,
        num_workers=args.num_workers, pin_memory=pin, drop_last=True,
    )
    eval_loader = DataLoader(
        eval_dataset, batch_size=args.batch_size, shuffle=False,
        num_workers=args.num_workers, pin_memory=pin,
    )

    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    criterion = nn.MSELoss()

    log_dir = os.path.join("logs", args.exp_name)
    ckpt_dir = os.path.join("logs", args.exp_name, "checkpoints")
    os.makedirs(ckpt_dir, exist_ok=True)
    writer = SummaryWriter(log_dir=log_dir)

    best_eval_loss = float("inf")
    best_epoch = 0

    print(f"\nОбучение: {args.exp_name}")
    print(f"  Train: {len(train_dataset)} steps | Eval: {len(eval_dataset)} steps")
    print(f"  Epochs: {args.epochs} | Batch: {args.batch_size} | LR: {args.lr}")
    print()

    for epoch in range(1, args.epochs + 1):
        t0 = time.time()

        model.train()
        train_loss_sum = 0.0
        n_batches = 0
        for batch in train_loader:
            obs, proprio = inputs(batch, model, device)
            actions = batch["action"].to(device)
            loss_value = train_step(model, optimizer, obs, actions, proprio)
            train_loss_sum += loss_value
            n_batches += 1

        train_loss = train_loss_sum / max(n_batches, 1)
        eval_loss = evaluate(model, eval_loader, criterion, device)

        writer.add_scalar("train/loss", train_loss, epoch)
        writer.add_scalar("eval/loss", eval_loss, epoch)

        if eval_loss < best_eval_loss:
            best_eval_loss = eval_loss
            best_epoch = epoch
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "eval_loss": eval_loss,
                "train_loss": train_loss,
                "obs_mode": args.obs_mode,
                "proprio_encoder_type": args.proprio_encoder_type,
            }, os.path.join(ckpt_dir, "best.pt"))

        elapsed = time.time() - t0
        print(f"Epoch {epoch:3d}/{args.epochs} | "
              f"train_loss: {train_loss:.4f} | eval_loss: {eval_loss:.4f} | "
              f"{elapsed:.0f}s")

    torch.save({
        "epoch": args.epochs,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "eval_loss": eval_loss,
        "train_loss": train_loss,
        "obs_mode": args.obs_mode,
        "proprio_encoder_type": args.proprio_encoder_type,
    }, os.path.join(ckpt_dir, "last.pt"))

    writer.close()

    print()
    print(f"Checkpoint saved: {ckpt_dir}/last.pt")
    print(f"Best checkpoint: {ckpt_dir}/best.pt (epoch {best_epoch}, eval_loss={best_eval_loss:.4f})")


if __name__ == "__main__":
    main()
