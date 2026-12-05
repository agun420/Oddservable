from PIL import Image
import numpy as np

def view(image, t, keys):
    times, scales, xs, ys = zip(*keys)
    zoom,x,y = [np.interp(t,times,v) for v in (scales,xs,ys)]
    w,h=image.size
    cw,ch=w/zoom,h/zoom
    left=float(np.clip(x-cw/2,0,w-cw))
    top=float(np.clip(y-ch/2,0,h-ch))
    if zoom==1:
        return image
    return image.resize(image.size, Image.Resampling.BILINEAR,
                        box=(left,top,min(w,left+cw),min(h,top+ch)))
