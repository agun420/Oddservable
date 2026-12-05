from math import ceil
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw

@lru_cache(maxsize=128)
def lettering(text,font,size,color):
    face=ImageFont.truetype(font,max(size,1))
    pen=ImageDraw.Draw(Image.new('L',(1,1)))
    kw=dict(font=face,stroke_width=2,align='center',spacing=3)
    x,y,r,b=pen.multiline_textbbox((0,0),text,**kw)
    tile=Image.new('RGBA',(ceil(r-x)+4,ceil(b-y)+4))
    ImageDraw.Draw(tile).multiline_text((2-x,2-y),text,fill=color,stroke_fill='#16130f',**kw)
    return tile

def place(img,tile,point,opacity=1):
    x,y=point
    mask=tile.getchannel('A')
    if opacity<1:
        mask=mask.point(lambda a:round(a*opacity))
    img.paste(tile,(round(x-tile.width/2),round(y-tile.height/2)),mask)

def label(img,text,font,point,u,scale,fade):
    tile=lettering(text,font,round(46*scale),'#f7f0df')
    opacity=min(1,u/fade,(1-u)/fade) if fade else 1
    place(img,tile,point,opacity)

def card(img,text,font,scale):
    place(img,lettering('?',font,round(85*scale),'#f1c45f'),(img.width*.5,img.height*.18))
    tile=lettering(text,font,round(72*scale),'#f7f0df')
    if tile.width>img.width*.9:
        raise ValueError("Break title into shorter lines")
    place(img,tile,(img.width*.5,img.height*.32))
