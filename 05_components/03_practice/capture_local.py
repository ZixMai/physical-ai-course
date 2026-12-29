"""Воспроизводимый кэш демонстраций для локального обучения и конвертации."""
from pathlib import Path
import time
import numpy as np
import torch
from collect_data import PandaPickCubeEnv, collect_episode, load_rl_policy, save_npz_episode

SPLITS = {"test_5": (5, 2026), "eval": (200, 100), "train_1k": (1000, 42), "train_10k": (10000, 43)}

def collect(names):
    torch.set_num_threads(1)
    policy = load_rl_policy("checkpoints/rl_expert.pt", "cpu")
    env = PandaPickCubeEnv()
    try:
        for name in names:
            count, seed = SPLITS[name]
            folder = Path("raw") / name
            folder.mkdir(parents=True, exist_ok=True)
            rng = np.random.RandomState(seed)
            i = attempts = steps = 0
            start = time.monotonic()
            while i < count and attempts < count * 3:
                dest = folder / f"{i:05d}.npz"
                roll_seed = rng.randint(0, 2**31)
                attempts += 1
                if dest.exists():
                    with np.load(dest) as episode:
                        if int(episode["seed"]) == roll_seed:
                            steps += len(episode["actions"])
                            i += 1
                    continue
                obs, state, actions, dones, success = collect_episode(env, policy, "cpu", roll_seed)
                if not success:
                    continue
                tmp = dest.with_suffix(".tmp.npz")
                np.savez(tmp, obs=obs, actions=actions, state=state, dones=dones, success=success, seed=roll_seed)
                tmp.replace(dest)
                if not i and name == "test_5":
                    Path("dataset/demo").mkdir(parents=True, exist_ok=True)
                    save_npz_episode("dataset/demo", 0, obs, actions, dones, success)
                steps += len(obs)
                i += 1
                if i % 50 == 0 or i == count or i == 1:
                    print(name, i, attempts, steps, round(time.monotonic() - start, 1), flush=True)
            if i != count:
                raise RuntimeError(f"Мало успешных демонстраций {name}: {i}")
    finally:
        env.close()

if __name__ == "__main__":
    import sys
    collect(sys.argv[1:] or ["test_5", "eval", "train_1k"])
