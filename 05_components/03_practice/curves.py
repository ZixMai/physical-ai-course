"""Экспорт двух журналов в CSV и график в едином масштабе."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

fig, axes = plt.subplots(1, 2, figsize=(11,4), sharey=True)
with open("loss.csv", "w", newline="") as out:
    table = csv.writer(out)
    table.writerow(["policy", "epoch", "train", "eval"])
    for model, color in (("bc_1k", "#ae4226"), ("bc_10k", "#086662")):
        acc = EventAccumulator(str(Path("logs") / model)).Reload()
        curves = []
        for ax, tag in zip(axes, ["train/loss", "eval/loss"]):
            series = {v.step: v.value for v in acc.Scalars(tag)}
            assert sorted(series) == list(range(1,101))
            curves.append(series)
            ax.semilogy(list(series), list(series.values()), label=model, color=color)
            ax.set(xlabel="Эпоха", title=tag)
            ax.grid(alpha=0.25)
            ax.legend()
        for step in range(1,101):
            table.writerow([model,step,curves[0][step],curves[1][step]])
axes[0].set_ylabel("MSE, логарифмическая шкала")
fig.tight_layout()
fig.savefig("loss.png",dpi=145)
