"""Безоконная проверка движения, захвата и сброса MuJoCo."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

import mujoco
import numpy as np
from mujoco_playground import registry
from config import ENV_NAME
from device_utils import apply_mjx_overrides_to_playground_cfg

cfg = registry.get_default_config(ENV_NAME)
apply_mjx_overrides_to_playground_cfg(cfg)
env = registry.load(ENV_NAME, config=cfg)
model = env.mj_model
data = mujoco.MjData(model)
mujoco.mj_resetDataKeyframe(model, data, 0)
mujoco.mj_forward(model, data)
initial = data.qpos.copy()
print('MuJoCo', mujoco.__version__, ENV_NAME, model.nu, 'actuators')
print('Initial qpos', initial, 'cube origin', env._init_obj_pos)
print('Actuators', [model.actuator(i).name for i in range(model.nu)])
print('Gripper range', model.actuator_ctrlrange[7])
with mujoco.Renderer(model, height=480, width=640) as renderer:
    import imageio.v3 as iio
    for name in ['start', 'move', 'close', 'reset']:
        if name == 'move':
            data.ctrl[0] += 0.3
            mujoco.mj_step(model, data, nstep=150)
        elif name == 'close':
            data.ctrl[7] = model.actuator_ctrlrange[7, 0]
            mujoco.mj_step(model, data, nstep=150)
        elif name == 'reset':
            mujoco.mj_resetDataKeyframe(model, data, 0)
            mujoco.mj_forward(model, data)
            assert np.allclose(data.qpos, initial)
        renderer.update_scene(data)
        print(name, data.qpos[:9])
        iio.imwrite('../' + name + '.png', renderer.render())
