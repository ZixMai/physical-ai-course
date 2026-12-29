"""В сохранённых запусках физика MJX вычислялась на CPU."""
def apply_mjx_overrides_to_playground_cfg(cfg):
    with cfg.unlocked():
        cfg.impl = "jax"
    return cfg
