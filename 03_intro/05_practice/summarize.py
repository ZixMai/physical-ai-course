"""Общий реестр CSV первой практики и проверка целостности видео обеих практик."""
import csv
from pathlib import Path
from statistics import mean
import imageio.v2 as iio

base = Path(__file__).resolve().parent
folder = base / 'upstream/logs/my_first_run'
if not (folder / 'video.csv').exists():
    folder = base / 'recorded/my_first_run'
if len(list(folder.glob('*.csv'))) < 14:
    raise RuntimeError(f'Неполный набор измерений в {folder}')
project = base.parents[1] / '04_architecture/04_practice'
fields = ['series','n','grasp','success','steps','reward','error_cm','peak_z_cm','motion_cm','arm_rad']
with (base/'overview.csv').open('w',newline='') as stream:
    writer = csv.writer(stream)
    writer.writerow(fields)
    for path in sorted(folder.glob('*.csv')):
        with path.open() as f:
            a = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
        assert len(a) == (3 if path.stem.startswith('video') else 10)
        assert all(r['success']==(r['distance_m']<.05) and r['grasp']==(r['max_z_m']>.2) for r in a)
        def avg(k,scale=1):
            return round(scale*mean(r[k] for r in a),2)
        writer.writerow([path.stem,len(a),sum(int(r['grasp']) for r in a),sum(int(r['success']) for r in a),
                         avg('steps'),avg('reward'),avg('distance_m',100),round(max(r['max_z_m'] for r in a)*100,2),
                         avg('displacement_m',100),avg('arm_travel_rad')])
for directory in (folder,project/'movies'):
    for path in sorted(directory.glob('*.mp4')):
        if path.is_symlink():
            continue
        with path.with_name(path.stem.removesuffix('-original')+'.csv').open() as f:
            expected = sum(int(r['steps'])//2 + 1 for r in csv.DictReader(f))
        with iio.get_reader(str(path)) as video:
            meta = video.get_meta_data()
            frames = video.count_frames()
            assert frames == expected and meta['fps']==25 and meta['size']==(640,480)
            assert all(video.get_data(idx).std()>5 for idx in (0,frames//2,frames-1))
            print(path.name,frames,meta['size'],meta['fps'],'OK')
