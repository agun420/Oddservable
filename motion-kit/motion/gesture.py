"""Sample in frame space. The cue frame shows the first displaced pull pose."""
import math
from PIL import Image
from .trace import Path

class Gesture:
    def __init__(self, spec, points, asset, scale, fps):
        self.enter, self.pull = [Path([points[name] for name in spec[field]])
                                 for field in ('enter_path','pull_path')]
        if self.enter.at(1) != self.pull.at(0):
            raise ValueError("Gesture paths must meet at the marked rest point")
        self.arrive,self.cue,self.finish = [round(spec[k]*fps) for k in ('arrive','pull_at','finish')]
        if any(abs(spec[k]*fps-round(spec[k]*fps))>1e-7 for k in ('arrive','pull_at','finish')):
            raise ValueError("Gesture times must land on a frame")
        if not 0<self.arrive<self.cue<self.finish:
            raise ValueError("Expected arrive < pull_at < finish")
        self.asset=asset.convert('RGBa')
        self.pivot=tuple(v*scale for v in spec['pivot'])
        self.angle=spec.get('degrees',0)
        self.hover=spec.get('hover_px',1)*scale

    def pose(self,i):
        if i<self.arrive:
            u=i/self.arrive
            return (*self.enter.at(1-(1-u)**3),0)
        if i<self.cue:
            u=(i-self.arrive)/max(1,self.cue-self.arrive-1)
            x,y=self.enter.at(1)
            return x,y+self.hover*math.sin(2*math.pi*u),0
        u=min(1,(i-self.cue+1)/(self.finish-self.cue))
        eased=1-(1-u)**2
        return (*self.pull.at(eased), self.angle*eased)

    def draw(self, layer,i):
        x,y,angle=self.pose(i)
        # Pad into a transparent square centred on the pivot so rotation cannot clip the hand.
        px,py=self.pivot
        if not hasattr(self,'tile'):
            radius=math.ceil(math.hypot(max(px,self.asset.width-px),max(py,self.asset.height-py)))+2
            self.radius=radius
            self.tile=Image.new('RGBa',(2*radius,2*radius))
            self.tile.paste(self.asset,(round(radius-px),round(radius-py)))
        tile=self.tile.rotate(angle,Image.Resampling.BICUBIC) if angle else self.tile
        layer.alpha_composite(tile.convert('RGBA'),(round(x-self.radius),round(y-self.radius)))
