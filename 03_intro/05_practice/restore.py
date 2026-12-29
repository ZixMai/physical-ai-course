"""Развернуть выбранные сохранённые запуски в рабочей папке, не затирая новые."""
import argparse
from pathlib import Path
from shutil import copytree

base = Path(__file__).resolve().parent
runs = {p.parent.name: p.parent for p in (base / "recorded").glob("*/config.json")}
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("names", nargs="*", help="Имена из recorded, по умолчанию все")
args = cli.parse_args()
for name in args.names or sorted(runs):
    if name not in runs:
        cli.error(f"Нет данных для {name}")
    dst = base / "upstream/logs" / name
    if dst.exists():
        print(f"{name} уже существует, пропуск")
        continue
    copytree(runs[name], dst)
    print(f"{name} — восстановлено")
