"""Парные прогоны без перемешивания стартов. Результат сохраняется после каждой попытки."""
from pathlib import Path
import csv
import numpy as np
import torch
from inference import run_episode_bc, run_episode_rl, load_bc_policy, load_rl_policy
from env import PandaPickCubeEnv

def compare(names, filename="rollout.csv", count=50):
    torch.set_num_threads(1)
    env = PandaPickCubeEnv()
    try:
        seeds = np.random.RandomState(999).randint(0, 2**31, size=count)
        with open(filename, "w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["policy", "episode", "seed", "steps", "success", "outcome"])
            for name in names:
                if name == "rl":
                    model = load_rl_policy("checkpoints/rl_expert.pt", "cpu")
                    run = run_episode_rl
                else:
                    model = load_bc_policy(Path("logs") / name / "checkpoints/best.pt", "cpu")
                    run = run_episode_bc
                hits = 0
                for i, seed in enumerate(seeds, 1):
                    ok, steps = run(env, model, "cpu", int(seed))
                    diag = env.get_rollout_diagnostic()
                    assert bool(ok) == (diag == "success")
                    writer.writerow([name, i, seed, steps, int(ok), diag])
                    stream.flush()
                    hits += int(ok)
                    print(name, i, hits, steps, diag, flush=True)
    finally:
        env.close()

if __name__ == "__main__":
    compare(["rl", "bc_10k", "bc_1k"])
