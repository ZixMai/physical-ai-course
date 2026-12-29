"""Воспроизводимая проверка клавиш телеуправления в симуляции."""
from pathlib import Path
import numpy as np
from teleop import TeleopController, PandaPickCubeEnv
from collect_data import save_npz_episode

def record():
    folder = Path("dataset/key_trial")
    folder.mkdir(exist_ok=True, parents=True)
    env = PandaPickCubeEnv()
    ctl = TeleopController()
    try:
        obs = env.reset(seed=17)
        frames, commands = [], []
        for key in [265] * 5 + [264] * 5 + [263] * 3 + [262] * 3 + [32, 32]:
            ctl.key_callback(key)
            frames.append(obs)
            commands.append(ctl.action.copy())
            obs, success, done = env.step(ctl.action)
            if done:
                break
        ends = np.zeros(len(frames), dtype=np.float32)
        ends[-1] = 1
        save_npz_episode(folder, 0, np.stack(frames), np.stack(commands), ends, success)
        print(len(frames), "success", int(success))
    finally:
        env.close()

if __name__ == "__main__":
    record()
