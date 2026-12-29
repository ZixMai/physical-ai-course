"""Собрать только материалы исследовательской работы, без профиля и окружений."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
root = here.parents[1]
practice = root / '03_intro/05_practice'
out = root / 'PandaPickCube.zip'
prefix = here.relative_to(root).as_posix()
names = ['baseline_full','num_envs_32','box_target_strong','qpos_strong','floor_strong']
files = [practice / p for p in ('setup.sh','run.sh','record.py','requirements.in','requirements.lock')]
files += [here / p for p in ('REPORT.md','parameters.md','hypothesis.md','solution.md','task.md','curves.png',
    'train_local.py','experiment.sh','evaluate.py','evaluate.sh','evaluate_series.sh','series.sh',
    'record_runs.py','record_runs.sh','verify_project.sh','rescore.py','analyze.py')]
files += [here / 'results' / f'{p}.csv' for p in names+['curves','summary','rescore']]
files += [here / 'results' / f'{p}.log' for p in names+['baseline_full-original','floor_strong-original']]
files += [here / 'movies' / f'{p}.{suffix}' for p in names for suffix in ('mp4','csv')]
ext = here / "extension"
files += sorted(ext.glob("*.py"))
files += [ext / f for f in (
    "README.md", "plan.md", "run.sh", "warm.sh", "inference.sh", "scores.csv", "episodes.csv",
    "stages.csv", "stages.png", "clone.pt", "waypoints.pt", "imitated.pt", "warm_default.pt",
    "warm_floor.pt", "delivery.mp4", "miss.mp4", "noise.mp4", "shift_half.mp4", "noise_half.mp4",
    "imitated.mp4", "warm_default.mp4", "warm_floor.mp4", "imitated-inference.log",
    "warm_default-inference.log", "warm_floor-inference.log", "warm_default.log", "warm_floor.log",
    "learn.log", "clone.log", "stress_video.log", "verify.log"
)]
files += sorted((practice / 'upstream').rglob('*.py'))
files.append(practice / 'recorded/baseline_full/config.json')
assert max(f.stat().st_size for f in files)<25*1024**2
with ZipFile(out, 'w', compression=ZIP_DEFLATED) as z:
    for source in files:
        blob = source.read_bytes()
        if source.suffix == '.log':
            cleaned = re.sub(r'\x1b\[[\d;]*m', '', blob.decode())
            cleaned = cleaned.replace(str(root),'PROJECT').replace(str(Path.home()),'HOME')
            blob = re.sub(r'/private/var/folders/[^ \n]+', 'TEMP', cleaned).encode()
        if source.name == 'parameters.md':
            blob = blob.replace(b'../../03_intro/05_practice/recorded/baseline_full/config.json',
                                b'results/config.json')
        if source.suffix != '.mp4':
            assert not any(token in blob for token in (b'/Users/',b'/var/folders/',b'@gmail.',b'@yandex.',b'ghp_'))
        z.writestr(source.relative_to(root).as_posix(),blob)
    z.write(practice/'recorded/baseline_full/config.json',prefix+'/results/config.json')
    report = (here/'REPORT.md').read_text()
    z.writestr('README.md',re.sub(r'\]\((?!https?://)',']('+prefix+'/',report))
    z.writestr('.gitignore','.venv/\n.cache/\n__pycache__/\nupstream/logs/\n.env\n.DS_Store\n')
with ZipFile(out) as z:
    assert z.testzip() is None
    for name in z.namelist():
        if name.endswith('.md'):
            for path in re.findall(r'\]\((?!https?://)([^)]+)\)',z.read(name).decode()):
                assert (Path(name).parent / path).as_posix() in z.namelist(), (name,path)
    print(out.name,len(z.namelist()),'files,',out.stat().st_size,'bytes')
