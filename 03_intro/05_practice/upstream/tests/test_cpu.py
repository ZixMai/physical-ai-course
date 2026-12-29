import sys
from pathlib import Path

import jax
import numpy as np
import pytest
import torch

import inference as sim
import train


@pytest.fixture(scope="module")
def world():
    return sim.scene()[0]


def test_scene(world):
    assert world.action_size == 8 and world.observation_size == 66
    assert np.isclose(world.dt, 0.02)


def test_rollout(world):
    def no_action(_):
        return torch.zeros(8)
    states, reward, grasp, hit, error = sim.rollout_single_episode(
        world, no_action, jax.random.PRNGKey(42), 2, False,
        jax.jit(world.reset), jax.jit(world.step), cube_x=0.26,
    )
    assert np.isclose(sim._box_pos(states[0])[0], 0.26)
    assert len(states) == 3 and np.isfinite(reward)
    assert hit == (error < 0.05) and not grasp


def test_short_run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["train", "--exp_name", "check", "--max_iters", "2",
                                     "--num_envs", "8", "--save_interval", "1"])
    train.main()
    path = Path("logs/check/model_1.pt")
    assert path.is_file()
    assert sim.build_runner(path).get_inference_policy(device="cpu") is not None
    with pytest.raises(FileExistsError):
        train.main()
