from PIL import ImageDraw
from .labels import lettering,place

def draw(image,beat,t,font,scale):
    """Coordinates are normalized to the canvas; times are local to the beat."""
    w,h=image.size
    y=round(h*beat.get('axis_y',.48))
    left,right=[round(w*v) for v in beat['span']]
    fraction=min(1,t/beat['draw_seconds'])
    gold='#f1c45f'
    pen=ImageDraw.Draw(image)
    pen.line((left,y,left+(right-left)*fraction,y),fill=gold,width=max(1,round(3*scale)))
    for m in beat['markers']:
        age=t-m['at']
        if age<0:
            continue
        x=round(left+(right-left)*m['position'])
        r=max(2,round(6*scale))
        pen.ellipse((x-r,y-r,x+r,y+r),fill=gold)
        amount=m['value']*min(1,age/m['count_seconds']) if m.get('count_seconds') else m['value']
        figure=m['format'].format(amount)
        for text,size,dy,color in [(m['date'],27,-52,gold),(figure,54,60,'#f7f0df'),(m['label'],24,134,gold)]:
            place(image,lettering(text,font,round(size*scale),color),(x,y+dy*scale))
