import json
from pathlib import Path as File
from PIL import ImageColor
from . import plate, effects, labels, camera
from .trace import Path
from .canvas import format_of
from .story import Story

class Scene:
    def __init__(self, filename, preview=False):
        file=File(filename).resolve()
        c=self.config=json.loads(file.read_text())
        self.base=file.parent
        self.s=s=.5 if preview else 1
        _,self.fps=format_of(c,s)
        self.frames=round(c['duration']*self.fps)
        self.hold=round(c['hold_start']*self.fps)
        if not 0<self.hold<self.frames:
            raise ValueError("Require at least one animated frame and one held frame")
        self.story = Story(self.base,c,s) if 'layers' in c else None
        if self.story:
            self.image = self.story.background
            return
        self.image,self.points=plate.read(self.base,c,s)
        self.paths={name:Path([self.points[k] for k in knots]) for name,knots in c['paths'].items()}
        self.font=str(self.base/c['font'])
        self.keys=[]
        for key in c['camera']:
            x,y=self.points[key['focus']]
            if key['scale']<1 or (self.keys and key['time']<=self.keys[-1][0]):
                raise ValueError("Camera scales must be >=1 and times strictly increasing")
            self.keys.append((key['time'],key['scale'],x,y))
        if not self.keys:
            raise ValueError("Missing camera key")
        self.beats=[]
        for b in c['beats']:
            kind=b['type']
            if not 0<=b['start']<b['end']<=c['duration']:
                raise ValueError(f"Invalid times: {b}")
            if kind in ('trace','particles'):
                self.paths[b['path']]
            elif kind=='membrane':
                a,z=b['ends']
                self.points[a],self.points[z]
            elif kind in ('arc','pulse','label','sparkle','flash'):
                self.points[b['at']]
            else:
                raise ValueError(f"Unknown primitive {kind}")
            self.beats.append((b,ImageColor.getrgb(b.get('color','#f1c45f'))))
        self.completed={}

    def frame(self,index):
        index=min(index,self.hold)
        if self.story:
            return self.story.frame(index)
        t=index/self.fps
        img=self.image.copy()
        for i,(b,color) in enumerate(self.beats):
            kind=b['type']
            active=b['start']<=t<b['end']
            if t<b['start'] or (not active and kind!='trace'):
                continue
            u=min(1,(t-b['start'])/(b['end']-b['start']))
            pt=self.points.get(b.get('at'))
            path=self.paths.get(b.get('path'))
            if kind=='trace':
                if active:
                    path.draw(img,u,color,self.s)
                else:
                    if i not in self.completed:
                        from PIL import Image
                        layer=Image.new('RGBA',img.size)
                        path.draw(layer,1,color,self.s,False)
                        box=layer.getbbox()
                        self.completed[i]=(layer.crop(box),box[:2])
                    tile,xy=self.completed[i]
                    img.paste(tile,xy,tile)
            elif kind in ('pulse','arc'):
                effects.pulse(img,pt,(u*b.get('cycles',1))%1,b.get('radius',72),color,self.s,kind=='arc')
            elif kind=='membrane':
                effects.membrane(img,[self.points[k] for k in b['ends']],u,color,self.s,b.get('amplitude',35))
            elif kind=='particles':
                effects.particles(img,path,u,color,self.s,b.get('count',6),b.get('cycles',2))
            elif kind=='label':
                labels.label(img,b['text'],self.font,pt,u,self.s,b.get('fade',.15))
            elif kind=='sparkle':
                effects.sparkle(img,pt,u,color,self.s)
            elif kind=='flash':
                effects.flash(img,pt,u,color,self.s)
        img=camera.view(img,t,self.keys)
        if t<self.config['question']['end']:
            labels.card(img,self.config['question']['text'],self.font,self.s)
        else:
            mark=labels.lettering(self.config['watermark'],self.font,round(28*self.s),'#f1c45f')
            labels.place(img,mark,(img.width-mark.width/2-28*self.s, img.height*.945))
        return img
