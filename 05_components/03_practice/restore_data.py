"""Собирает большие локальные файлы по манифесту. Никаких запросов к сети."""
from pathlib import Path
import hashlib
import json
import shutil

def restore():
    root = Path(__file__).resolve().parent
    for name, spec in json.loads((root / "parts.json").read_text()).items():
        target = (root / name).resolve()
        if not target.is_relative_to(root):
            raise ValueError(name)
        if not target.exists():
            tmp = target.with_suffix(target.suffix + ".partial")
            with tmp.open("wb") as out:
                for i in range(spec["n"]):
                    with Path(f"{target}.part{i:02d}").open("rb") as src:
                        shutil.copyfileobj(src, out)
            with tmp.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != spec["sha256"]:
                    raise ValueError(f"Повреждены части {target.name}")
            tmp.rename(target)
        with target.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == spec["sha256"]
        print(name, "OK")

if __name__ == "__main__":
    restore()
