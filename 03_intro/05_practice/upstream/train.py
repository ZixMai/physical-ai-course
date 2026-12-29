"""Локальный запуск PPO. Настройки награды и инициализации задают обёртки практики."""
import argparse
import json
from pathlib import Path
from time import monotonic

from mujoco_playground import registry
from rsl_rl.runners import OnPolicyRunner

from config import ENV_NAME, batch, build_runner_cfg
from device_utils import apply_mjx_overrides_to_playground_cfg


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exp_name", required=True)
    parser.add_argument("--device", choices=["cpu"], default="cpu")
    for option, default in dict(num_envs=64, max_iters=1001, save_interval=50, seed=1).items():
        parser.add_argument("--" + option, type=int, default=default)
    args = parser.parse_args()
    if Path(args.exp_name).name != args.exp_name or args.exp_name in ("", ".", ".."):
        parser.error("Нужно имя эксперимента без пути")
    return args


def main():
    args = parse_args()
    folder = Path("logs") / args.exp_name
    folder.mkdir(parents=True, exist_ok=False)
    params = registry.get_default_config(ENV_NAME)
    apply_mjx_overrides_to_playground_cfg(params)
    world = registry.load(ENV_NAME, config=params)
    vector = batch(world, args.num_envs, args.seed, params.episode_length)
    policy = build_runner_cfg(world.observation_size)
    policy.update(seed=args.seed, save_interval=args.save_interval, max_iterations=args.max_iters)
    (folder / "config.json").write_text(json.dumps(policy, indent=2))
    print("Параллельных сред:", args.num_envs, "веса награды:", params.reward_config.scales)
    runner = OnPolicyRunner(vector, policy, str(folder), device=args.device)
    start = monotonic()
    runner.learn(num_learning_iterations=args.max_iters, init_at_random_ep_len=False)
    print(f"Обучение завершено за {monotonic() - start:.0f} с")


if __name__ == "__main__":
    main()
