"""Настройки CPU для повторения сохранённых экспериментов."""
import json
from pathlib import Path

import jax
import torch
from mujoco_playground import wrapper_torch

ENV_NAME = "PandaPickCube"
BASE = Path(__file__).resolve().parents[1] / "recorded/baseline_full/config.json"
jax.config.update("jax_default_matmul_precision", "highest")


def build_runner_cfg(obs_size):
    # RSL-RL меняет переданный словарь. Каждый запуск получает новую копию.
    cfg = json.loads(BASE.read_text())
    if isinstance(obs_size, dict) and "privileged_state" in obs_size:
        cfg["obs_groups"]["critic"] = ["privileged_state"]
    return cfg


def batch(env, count, seed, horizon):
    vector = wrapper_torch.RSLRLBraxWrapper(
        env, num_actors=count, seed=seed, episode_length=horizon,
        action_repeat=1, device_rank=None,
    )
    vector.device = torch.device("cpu")
    vector.cfg = {}
    return vector
