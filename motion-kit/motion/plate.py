import json
from .canvas import format_of
from PIL import Image, ImageDraw, ImageFont

def read(base, config, scale):
    with Image.open(base/config['plate']) as f:
        if f.size!=format_of(config)[0]:
            raise ValueError("Plate must match canvas")
        img=f.convert('RGB')
    size=format_of(config,scale)[0]
    points=json.loads((base/config['landmarks']).read_text())
    for name,(x,y) in points.items():
        if not (0<=x<img.width and 0<=y<img.height):
            raise ValueError(f"Point outside plate: {name}")
    return img.resize(size), {k:(x*scale,y*scale) for k,(x,y) in points.items()}

def debug(base,config,output):
    img,points=read(base,config,1)
    pen=ImageDraw.Draw(img)
    font=ImageFont.truetype(str(base/config['font']),22)
    for name,(x,y) in points.items():
        pen.line((x-9,y,x+9,y),fill='white',width=2)
        pen.line((x,y-9,x,y+9),fill='white',width=2)
        pen.text((x+12,y),name,font=font,fill='white',stroke_width=2,stroke_fill='black')
    img.save(output)
