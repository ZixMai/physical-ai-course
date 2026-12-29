"""Воспроизведение политик на CPU с теми же порогами, что в таблицах."""
import argparse
from pathlib import Path

import imageio.v2 as iio
import jax
import numpy as np
import torch
from mujoco_playground import registry, wrapper_torch
from rsl_rl.runners import OnPolicyRunner

from config import ENV_NAME, batch, build_runner_cfg
from device_utils import apply_mjx_overrides_to_playground_cfg


def scene():
    cfg = apply_mjx_overrides_to_playground_cfg(registry.get_default_config(ENV_NAME))
    return registry.load(ENV_NAME, config=cfg), cfg


def build_runner(checkpoint_path, device="cpu"):
    world, cfg = scene()
    vector = batch(world, 1, 1, cfg.episode_length)
    runner = OnPolicyRunner(vector, build_runner_cfg(world.observation_size), None, device=device)
    runner.load(str(checkpoint_path), map_location=device)
    return runner


def _box_pos(state):
    return np.asarray(state.data.qpos[9:12], dtype=np.float64)


@torch.no_grad()
def rollout_single_episode(env, policy, rng, episode_length, is_dict_obs, jit_reset, jit_step,
                           cube_x=None, cube_y=None, obs_noise=0.0):
    state = jit_reset(rng)
    # Как в исходных измерениях, при подмене qpos первое наблюдение остаётся от reset.
    for index, value in enumerate((cube_x, cube_y), 9):
        if value is not None:
            data = state.data
            state = state.replace(data=data.replace(qpos=data.qpos.at[index].set(value)))
    history = [state]
    total = 0.0
    peak = float(state.data.qpos[11])
    for _ in range(episode_length):
        x = wrapper_torch._jax_to_torch(state.obs["state"] if is_dict_obs else state.obs)
        if obs_noise:
            x = x + torch.randn_like(x) * obs_noise
        action = policy({"state": x}).flatten().clamp(-1, 1)
        state = jit_step(state, wrapper_torch._torch_to_jax(action))
        history.append(state)
        total += float(state.reward)
        peak = max(peak, float(state.data.qpos[11]))
        if bool(state.done):
            break
    error = float(np.linalg.norm(_box_pos(state) - np.asarray(state.info["target_pos"]).ravel()))
    return history, total, peak > 0.2, error < 0.05, error


def run_record(env, policy, args, cfg, is_dict_obs, record_path):
    reset, step = jax.jit(env.reset), jax.jit(env.step)
    hits = grips = 0
    rewards = []
    Path(record_path).parent.mkdir(exist_ok=True, parents=True)
    with iio.get_writer(str(record_path), fps=round(0.5 / env.dt)) as video:
        for seed in range(args.seed, args.seed + args.episodes):
            trajectory, reward, grip, hit, error = rollout_single_episode(
                env, policy, jax.random.PRNGKey(seed), cfg.episode_length, is_dict_obs,
                reset, step, args.cube_x, args.cube_y, args.obs_noise,
            )
            hits += int(hit)
            grips += int(grip)
            rewards.append(reward)
            print(f"seed={seed} reward={reward:.2f} grasp={grip} success={hit} error_m={error:.6f}")
            for frame in env.render(trajectory[::2], height=480, width=640):
                video.append_data(frame)
    print(f"Захватов {grips}/{args.episodes}, success rate = {hits}/{args.episodes}, "
          f"средняя награда {np.mean(rewards):.2f}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--checkpoint", required=True)
    cli.add_argument("--record", required=True)
    cli.add_argument("--device", default="cpu", choices=["cpu"])
    cli.add_argument("--episodes", type=int, default=10)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--cube_x", type=float)
    cli.add_argument("--cube_y", type=float)
    cli.add_argument("--obs_noise", type=float, default=0.0)
    args = cli.parse_args()
    torch.manual_seed(args.seed)
    actor = build_runner(args.checkpoint).get_inference_policy(device=args.device)
    env, cfg = scene()
    run_record(env, actor, args, cfg, isinstance(env.observation_size, dict), args.record)
