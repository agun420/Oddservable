"""Ordered layer stack. Layer exposures and freezes are half-open frame intervals."""
import json
from PIL import Image, ImageDraw
from .canvas import format_of
from .camera import view
from .gesture import Gesture
from . import timeline

class Story:
    def __init__(self,base,c,scale):
        size,self.fps=format_of(c,scale)
        native,_=format_of(c)
        self.background=Image.new('RGBA',size,'black')
        self.font=str(base/c['font'])
        self.scale=scale
        pointsets=json.loads((base/c['landmarks']).read_text())['layers']
        self.layers=[]
        self.timelines=[]
        self.freezes={}
        self.duration=c['duration']
        for beat in c['beats']:
            if beat['type']=='freeze':
                for name in beat['layers']:
                    self.freezes.setdefault(name,[]).append((round(beat['start']*self.fps),round(beat['end']*self.fps)))
            elif beat['type']=='timeline':
                self.timelines.append(beat)
            else:
                raise ValueError('Unknown layered beat '+beat['type'])
        for spec in c['layers']:
            name=spec['id']
            points={k:(x*scale,y*scale) for k,(x,y) in pointsets.get(name,{}).items()}
            pose=None
            with Image.open(base/spec['asset']) as src:
                art=src.convert('RGBA')
            if 'gesture' in spec:
                art=art.resize(tuple(max(1,round(n*scale)) for n in art.size))
                pose=Gesture(spec['gesture'],points,art,scale,self.fps)
                art=Image.new('RGBA',size)
            else:
                if art.size!=native:
                    raise ValueError('Layer must be registered to canvas: '+name)
                art=art.resize(size)
            factor=spec['parallax']
            if factor<0:
                raise ValueError('Negative parallax')
            keys=[]
            for key in c['camera']:
                zoom=key['scale']
                if zoom<1 or (keys and key['time']<=keys[-1][0]):
                    raise ValueError('Invalid camera keys')
                # Scale the bounded source window displacement about the canvas centre.
                x,y=key['focus']
                keys.append((key['time'],1+(zoom-1)*factor,x*scale,y*scale))
            self.layers.append((spec,art,pose,keys,points))
        ids=[s['id'] for s,*_ in self.layers]
        if len(set(ids))!=len(ids) or set(self.freezes)-set(ids):
            raise ValueError('Duplicate or unknown layer ID')

    def frame(self,index):
        t=index/self.fps
        result=self.background.copy()
        for spec,art,gesture,keys,_ in self.layers:
            if not spec.get('start',0)<=t<spec.get('end',self.duration):
                continue
            sample=index
            for start,end in self.freezes.get(spec['id'],[]):
                if start<=index<end:
                    sample=start
                    break
            plane=art
            if gesture:
                plane=art.copy()
                gesture.draw(plane,sample-round(spec.get('start',0)*self.fps))
            result.alpha_composite(view(plane,sample/self.fps,keys))
        for beat in self.timelines:
            if beat['start']<=t<beat['end']:
                timeline.draw(result,beat,t-beat['start'],self.font,self.scale)
        return result.convert('RGB')

    def debug(self,output):
        # One contact sheet; show each layer in its registered, pre-camera coordinates.
        w,h=self.background.size
        sheet=Image.new('RGB',(w,h*len(self.layers)),'black')
        for i,(spec,art,gesture,_,points) in enumerate(self.layers):
            plane=art.copy()
            if gesture:
                gesture.draw(plane,gesture.arrive)
            pen=ImageDraw.Draw(plane)
            pen.text((10,10),spec['id'],fill='white')
            for name,(x,y) in points.items():
                pen.ellipse((x-4,y-4,x+4,y+4),fill='gold')
                pen.text((x+6,y),name,fill='white',stroke_width=1,stroke_fill='black')
            sheet.paste(plane,(0,i*h),plane)
        sheet.save(output)
