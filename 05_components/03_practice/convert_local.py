"""Перенос завершённой выборки из локального кэша в LeRobot v3."""
import sys
from pathlib import Path
import numpy as np
from capture_local import SPLITS
from collect_data import LeRobotWriter
from lerobot.datasets.lerobot_dataset import LeRobotDataset

for split in sys.argv[1:]:
    files = sorted((Path("raw") / split).glob("[0-9][0-9][0-9][0-9][0-9].npz"))
    assert len(files) == SPLITS[split][0]
    dest = Path("dataset") / split
    writer = LeRobotWriter(str(dest))
    count = 0
    try:
        for i, file in enumerate(files):
            with np.load(file) as e:
                assert e["success"] and e["dones"][-1]
                writer.add_episode(e["obs"], e["state"], e["actions"])
                count += len(e["obs"])
    finally:
        writer.finalize()
    reader = LeRobotDataset("local/practice3", root=dest, video_backend="torchcodec")
    assert len(reader) == count and reader.meta.total_episodes == len(files)
    print(split, count, reader.meta.fps, reader[0]["observation.images.front"].shape,
          reader[count-1]["action"].shape)
