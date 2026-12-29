"""Показать пары кадр–команда, включая последний доступный шаг."""
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def visualize(file, output):
    with np.load(file, allow_pickle=False) as data:
        images, actions = data["obs"], data["actions"]
        n = len(images)
        print(images.shape, actions.shape, "success", int(data["success"]))
        if (n < 1 or images.shape != (n, 84, 84, 3) or actions.shape != (n, 8)
                or images.dtype != np.uint8 or not np.isfinite(actions).all()):
            raise ValueError("Нарушена схема эпизода")
        if data["dones"].shape != (n,) or not data["dones"][-1] or data["dones"][:-1].any():
            raise ValueError("Проверьте границы эпизода")
    indices = np.linspace(0, n-1, min(n, 4), dtype=int)
    fig, axes = plt.subplots(1, len(indices), figsize=(3.6 * len(indices), 4.2), squeeze=False)
    for ax, i in zip(axes.flat, indices):
        ax.imshow(images[i])
        ax.set(xticks=[], yticks=[], title=f"Шаг {i}")
        rows = [" ".join(f"{x:+.2f}" for x in row) for row in actions[i].reshape(2, 4)]
        ax.set_xlabel("\n".join(rows), family="monospace", fontsize=11)
    fig.suptitle("Камера захвата и 8 команд • последняя координата управляет пальцами")
    fig.tight_layout()
    fig.savefig(output, dpi=125)
    plt.close(fig)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", nargs="?", default="dataset/demo/episode_0000.npz")
    p.add_argument("--out", default="episode_frames.png")
    args = p.parse_args()
    visualize(args.file, args.out)
