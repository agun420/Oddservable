"""Run from kit root: python tests/check.py [original-stills-directory]."""
import json
import subprocess as sp
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motion.scene import Scene
from motion.trace import Path as Curve
from motion.camera import view

root=Path(__file__).resolve().parents[1]
s=Scene(root/'ears.json')
curve=Curve([(0,0),(0,0),(20,0),(100,0)])
assert np.allclose(curve.at(0),(0,0)) and np.allclose(curve.at(1),(100,0))
line=Curve([(0,0),(20,0),(100,0)])
assert abs(line.at(.5)[0]-50)<.01
white=Image.new('RGB',(108,192),'white')
for x,y in [(-500,-500),(500,500),(0,50),(100,190)]:
    assert view(white,0,[(0,1.06,x,y)]).getextrema()==((255,255),)*3
for preview,size in [(False,(1080,1920)),(True,(540,960))]:
    path=root/'renders'/('ears-preview.mp4' if preview else 'ears.mp4')
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    assert len(info)==1
    v=info[0]
    assert (v['width'],v['height'])==size and v['avg_frame_rate']=='30/1'
    lines=sp.check_output(['ffmpeg','-v','error','-i',path,'-f','framemd5','-']).decode().splitlines()
    hashes=[row.split(',')[-1].strip() for row in lines if not row.startswith('#')]
    assert len(hashes)==s.frames and len(set(hashes[s.hold:]))==1
    assert len(set(hashes[:60]))>10
    print(f'{path.name}: {len(hashes)} decoded frames; {len(hashes[s.hold:])} identical hold frames')
if len(sys.argv)>1:
    refs=sorted(Path(sys.argv[1]).glob('frame-*.png'))
    if not refs:
        raise SystemExit('No original frame-NNNNN.png files found')
    failures=[]
    for ref in refs:
        i=int(ref.stem.split('-')[-1])
        expected=np.array(Image.open(ref).convert('RGB'))
        actual=np.asarray(s.frame(i))
        if not np.array_equal(actual,expected):
            failures.append(i)
    if failures:
        raise SystemExit(f'Pixel mismatch at frames {failures}')
    print(f'{len(refs)} raw reference frames identical')
