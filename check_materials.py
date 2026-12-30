"""Проверка локальных ссылок, комплектности запусков и итоговых оценок без сети."""
import csv
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parent
practice = root / '03_intro/05_practice'
project = root / '04_architecture/04_practice'
sources = [root / 'README.md', root / 'PROGRESS.md', root / 'COURSE.md']
for directory in root.glob('[0-9][0-9]_*'):
    for path in directory.rglob('*.md'):
        if not any(item.startswith('.') or item in {'node_modules', 'logs'} for item in path.relative_to(root).parts):
            sources.append(path)
links = 0
for doc in sources:
    text = doc.read_text()
    if re.search(r'https?://|www\.', text, re.I):
        raise ValueError(f'Внешний адрес в {doc.relative_to(root)}')
    for target in re.findall(r'\]\(([^)]+)\)', text):
        url = urlsplit(target)
        path = (doc.parent / unquote(url.path)).resolve()
        if url.scheme or url.netloc or not path.is_relative_to(root) or not path.exists():
            raise ValueError(f'{doc.relative_to(root)} → {target}')
        if url.fragment and f'id="{url.fragment}"' not in path.read_text():
            raise ValueError(f'Нет раздела {target}')
        links += 1
print(f'Проверено Markdown-файлов: {len(sources)}, локальных ссылок: {links}')

runs = list((practice / 'recorded').glob('*/config.json'))
weights = 0
for cfg in runs:
    params = json.loads(cfg.read_text())
    folder = cfg.parent
    expected = set(range(0, params['max_iterations'], params['save_interval']))
    expected.add(params['max_iterations'] - 1)
    actual = {int(p.stem.split('_')[1]) for p in folder.glob('model_*.pt') if p.stat().st_size > 0}
    if expected != actual or not any(folder.glob('events.out.tfevents.*')):
        raise ValueError(f'Проверьте файлы серии {folder.name}')
    weights += len(actual)
if len(runs) != 9 or weights != 57:
    raise ValueError('Неполный комплект исходных запусков')
print(f'Запусков: {len(runs)}, контрольных точек: {weights}')

def read_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))

ext = project / 'extension'
series = {r['run']: r for r in read_csv(ext / 'scores.csv')}
episodes = read_csv(ext / 'episodes.csv')
if len(series) != 77 or len(episodes) != 1490:
    raise ValueError('Проверьте число серий и эпизодов')
for name, row in series.items():
    samples = [e for e in episodes if e['run'] == name]
    hits = sum(float(e['distance_m']) < 0.05 for e in samples)
    if len(samples) != int(row['n']) or hits != int(row['success']):
        raise ValueError(f'Ошибка в сводке {name}')
print(f'Проверено серий: {len(series)}, эпизодов: {len(episodes)}')

# Сопоставляем лучшую эпоху и оценку каждой модальности на тех же стартах.
four = root / '06_testing/05_practice'
for mode, expected in (("image",44),("both",48),("proprio",1),("identity",46)):
    curve = read_csv(four/"results"/(mode+".csv"))
    values = read_csv(four/"results"/(mode+"_rollouts.csv"))
    assert [int(r["epoch"]) for r in curve] == list(range(1,101))
    assert [int(r["seed"]) for r in values] == list(range(999,1049))
    assert sum(int(r["success"]) for r in values) == expected
    assert (four/"results"/(mode+".pt")).stat().st_size
    print(mode, expected, 'из 50, лучшая эпоха', min(curve,key=lambda r:float(r['val_mse']))['epoch'])
for split,n,frames in (("train_1k",1000,44699),("eval",200,9079)):
    info = json.loads((four/"dataset"/split/"meta/info.json").read_text())
    assert info["total_episodes"] == n and info["total_frames"] == frames
    assert info["features"]["observation.proprio"]["shape"] == [16]

# Итоговый проект имеет собственную опись, модели и проверку контактов.
if __name__ == "__main__":
    import subprocess
    import sys
    subprocess.run([sys.executable, "verify_release.py"], cwd=root/"07_final/project", check=True)
