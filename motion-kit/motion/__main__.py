import argparse
from pathlib import Path
from .scene import Scene
from .encode import encode
from .plate import debug

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('config',type=Path)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--preview',action='store_true')
    modes.add_argument('--debug',metavar='PNG',type=Path)
    modes.add_argument('--frame',type=int,metavar='N')
    args=parser.parse_args()
    scene=Scene(args.config,args.preview)
    if args.debug:
        if scene.story:
            scene.story.debug(args.debug)
        else:
            debug(scene.base,scene.config,args.debug)
    elif args.frame is not None:
        if not 0<=args.frame<scene.frames:
            parser.error('frame outside episode')
        scene.frame(args.frame).save(f'frame-{args.frame:05}.png')
    else:
        target=scene.base/scene.config['output']
        if args.preview:
            target=target.with_name(target.stem+'-preview.mp4')
        elapsed=encode(scene,target)
        print(f'{target}: {scene.frames} frames in {elapsed:.2f}s')

if __name__=='__main__':
    main()
