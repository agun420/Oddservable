"""Repeat one independently coded hold picture to guarantee decoded pixel equality."""
import subprocess as sp
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter

def encode(scene,output):
    start=perf_counter()
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    w,h=scene.image.size
    args=['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','rgb24',
          '-video_size',f'{w}x{h}','-framerate',str(scene.fps),'-i','pipe:0','-an','-c:v','libx264',
          '-threads','2','-preset','veryfast','-crf','22','-pix_fmt','yuv420p',
          '-bf','0','-f','h264']
    with TemporaryDirectory(dir=output.parent) as tmp:
        root=Path(tmp)
        stream=root/'motion.h264'
        with sp.Popen([*args,str(stream)],stdin=sp.PIPE) as proc:
            try:
                for index in range(scene.hold):
                    proc.stdin.write(scene.frame(index).tobytes())
                proc.stdin.close()
            except BaseException:
                proc.kill()
                raise
            if proc.wait():
                raise RuntimeError("ffmpeg animation encode failed")
        hold=sp.run([*args,'pipe:1'],input=scene.frame(scene.hold).tobytes(),
                    capture_output=True,check=True).stdout
        with stream.open('ab') as dest:
            for _ in range(scene.frames-scene.hold):
                dest.write(hold)
        result=root/'result.mp4'
        sp.run(['ffmpeg','-v','error','-r',str(scene.fps),'-i',str(stream),'-map','0:v:0',
                '-c','copy','-movflags','+faststart',str(result)],check=True)
        result.replace(output)
    return perf_counter()-start
