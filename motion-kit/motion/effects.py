from functools import lru_cache
import math
import numpy as np
from PIL import Image, ImageDraw

@lru_cache(maxsize=256)
def sprite(radius, color):
    """Vectorized premultiplied RGB contribution, restricted to its local tile."""
    y,x = np.ogrid[-radius:radius+1,-radius:radius+1]
    d = (x*x+y*y)/radius**2
    gain = np.exp(-4*d)*(1-np.minimum(d,1)) + .8*np.exp(-50*d)
    return np.rint(gain[:,:,None]*color).astype(np.uint16)

def light(img, point, radius, color, gain=1):
    r = max(1, round(radius))
    x,y = map(round, point)
    left,top = max(0,x-r),max(0,y-r)
    right,bottom = min(img.width,x+r+1),min(img.height,y+r+1)
    if right<=left or bottom<=top:
        return
    tile = sprite(r,color)[top-y+r:bottom-y+r,left-x+r:right-x+r]
    pixels = np.asarray(img.crop((left,top,right,bottom)), dtype=np.uint16)
    pixels += (tile*gain).astype(np.uint16) if gain!=1 else tile
    img.paste(Image.fromarray(pixels.clip(0,255).astype('uint8')), (left,top))

def pulse(img, point, u, radius, color, scale, arc=False):
    x,y = point
    r = max(1,radius*(.1+.9*u)*scale)
    pen = ImageDraw.Draw(img,'RGBA')
    pen.arc((x-r,y-r,x+r,y+r), -62 if arc else 0, 62 if arc else 360,
            fill=(*color,round(255*(1-u))),width=max(1,round(4*scale)))

def membrane(img, ends, u, color, scale, amplitude):
    a,b = map(np.asarray,ends)
    delta = b-a
    normal = np.array([-delta[1],delta[0]])/max(1,np.linalg.norm(delta))
    t = np.linspace(0,1,40)[:,None]
    curve = a+t*delta + normal*4*t*(1-t)*amplitude*scale*math.sin(math.pi*u)
    ImageDraw.Draw(img).line(list(map(tuple,curve)),fill=color,width=max(1,round(5*scale)))

def particles(img,path,u,color,scale,count,cycles):
    for i in range(count):
        light(img,path.at((u*cycles+i/count)%1),7*scale,color)

def sparkle(img,point,u,color,scale):
    light(img,point,16*scale,color,math.sin(math.pi*u)**2)

def flash(img,point,u,color,scale):
    light(img,point,100*scale,color,(1-u)**2)
