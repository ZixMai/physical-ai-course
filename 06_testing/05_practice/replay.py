"""Добавляем датчики к собственному кэшу без повторного рендера.
Команды воспроизводятся в той же физической сцене и сверяются с записью."""
from pathlib import Path
import numpy as np
from env import PandaPickCubeEnv
from collect_data import LeRobotWriter

class Replay(PandaPickCubeEnv):
    def _get_obs(self):
        return None  # RGB берём из исходного кэша до действия

def reconstruct(env, file):
    with np.load(file) as data:
        env.reset(seed=int(data["seed"]))
        actions, state, images = data["actions"], data["state"], data["obs"]
        proprio = []
        for i, action in enumerate(actions):
            proprio.append(env.get_proprio())
            _, success, done = env.step(action)
            assert bool(done) == (i == len(actions)-1)
        assert bool(success) and int(data["success"])
        values = np.stack(proprio)
        np.testing.assert_array_equal(values[:, :8], state)
        return images, state, values, actions

if __name__ == "__main__":
    import sys
    env = Replay()
    try:
        for split in sys.argv[1:]:
            path = Path("../../05_components/03_practice/raw") / split
            files = sorted(path.glob("[0-9][0-9][0-9][0-9][0-9].npz"))
            assert len(files) == {"train_1k": 1000, "eval": 200}[split]
            w = LeRobotWriter("dataset/" + split)
            try:
                for i, file in enumerate(files, 1):
                    w.add_episode(*reconstruct(env, file))
                    if i % 100 == 0:
                        print("Verified", split, i, flush=True)
            finally:
                w.finalize()
    finally:
        env.close()
