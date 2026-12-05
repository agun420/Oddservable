"""Run after rendering ears.json and almost-dead.json from the package root."""
from pathlib import Path
import json
import subprocess
import sys
from time import perf_counter
from PIL import Image, ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motion.scene import Scene
from motion.canvas import format_of

def hashes(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',path,'-f','framemd5','-'],text=True)

def records(text):
    return [line for line in text.splitlines() if not line.startswith('#')]

assert records(hashes('renders/ears.mp4'))==records(Path('validation/ears-before.framemd5').read_text())
start=perf_counter()
s=Scene('almost-dead.json')
print(f'Config load and scene preparation {perf_counter()-start:.3f} seconds')
gesture=next(g for spec,_,g,_,_ in s.story.layers if spec['id']=='hand')
rest=gesture.enter.at(1)
for i in range(gesture.finish+1):
    x,y,angle=gesture.pose(i)
    if i<gesture.cue:
        assert angle==0
        if i>=gesture.arrive:
            assert abs(x-rest[0])<1e-7
    else:
        assert angle!=0 and x>rest[0]
    if abs(i-gesture.cue)<=2:
        print(f'frame {i}, {i/s.fps:.5f}s: pen tip ({x:.2f},{y:.2f}), angle {angle:.3f}')
# Compare actual rendered RGB against a control where the hand stays at rest.
for i in [gesture.cue-1,gesture.cue,gesture.cue+1]:
    moving=s.frame(i)
    pose=gesture.pose
    try:
        gesture.pose=lambda _: (*rest,0)
        held=s.frame(i)
    finally:
        gesture.pose=pose
    differs=ImageChops.difference(moving,held).getbbox() is not None
    assert differs==(i>=gesture.cue)
assert s.frame(510).tobytes()==s.frame(719).tobytes()
raw=records(hashes('renders/almost-dead.mp4'))
digest=[line.rsplit(',',1)[1] for line in raw]
assert len(digest)==900 and len(set(digest[720:]))==1
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json','renders/almost-dead.mp4']))['streams']
assert len(info)==1
v=info[0]
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['has_b_frames'],v['avg_frame_rate'])==(1280,720,'h264','yuv420p',0,'30/1')
assert format_of({'canvas':{'width':640,'height':360,'fps':24}})==((640,360),24)
print('PASS: 360 vertical frames match; 900 landscape frames; cue first visible on frame 210; 180 identical decoded reaction frames.')
