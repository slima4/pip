"""Rebuild the art bible on macOS with ReportLab and local system fonts."""
from argparse import ArgumentParser
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from sheets import pages, continuation

parser = ArgumentParser(description=__doc__)
parser.add_argument('--volume', type=int, choices=(1, 2), default=1)
volume = parser.parse_args().volume
first = 1 if volume == 1 else 7
selected = pages if volume == 1 else continuation
filename = 'Lantern-Exchange.pdf' if volume == 1 else 'Lantern-Exchange-07-12.pdf'
folder = Path(__file__).resolve().parent
pdf = folder.parents[1] / 'output/pdf' / filename
pdf.parent.mkdir(parents=True,exist_ok=True)
for font, fn in [('sans','Arial'),('title','DIN Alternate Bold'),('code','Andale Mono')]:
    fm.registerFont(TTFont(font, '/System/Library/Fonts/Supplemental/'+fn+'.ttf'))
W,H=1640,1000
navy='#111328'
ivory='#FFF1D6'
amber='#FFBD54'
lavender='#BBBDE6'
ash='#D7DAF5'
rule='#414461'
palette=['#191931','#373052','#4157A2','#9187D1','#C1323E','#FF7551','#FFB548','#FFF1B6']
c=Canvas(str(pdf), pagesize=(W,H))
c.setTitle('The Lantern Exchange | Environment art bible')
c.setAuthor('Sleep Signal')
c.setSubject(f'District B, visual development, volume {volume}')
def box(x,y,w,h,fill):
    c.setFillColor(HexColor(fill))
    c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def label(x,y,s,size=18,font='code',fill=ivory,align='left'):
    width=fm.stringWidth(s,font,size)
    if align=='right': x-=width
    if align=='center': x-=width/2
    assert x>0 and x+width<W and y<H, (x,y,s,width)
    c.setFillColor(HexColor(fill))
    c.setFont(font,size)
    c.drawString(x,H-y,s)
def wrap(s,width,size=20):
    lines=[]
    for token in s.split():
        if not lines or fm.stringWidth(lines[-1]+' '+token,'sans',size)>width: lines.append(token)
        else: lines[-1]+=' '+token
    return lines
def emblem(x,y):
    for j in [0,8,16]:
        box(x+j,y+j,40-2*j,40-2*j,navy if j==8 else amber)
def image(path,x,y,w,h):
    pic=ImageReader(str(path))
    px,py=pic.getSize()
    scale=min(w/px,h/py)
    dx,dy=scale*px,scale*py
    x+=(w-dx)/2
    y+=(h-dy)/2
    c.drawImage(pic,x,H-y-dy,dx,dy)
    return x,y,dx,dy
def start(title):
    c.bookmarkPage(title)
    c.addOutlineEntry(title,title)
    box(0,0,W,H,navy)
    emblem(39,35)
    label(99,50,'SLEEP SIGNAL',20,'code',amber)
    label(99,75,'DISTRICT B',16,'code',lavender)
if volume == 1:
    start('The Lantern Exchange')
    label(352,81,'The Lantern Exchange',68,'title')
    label(1600,55,'ENVIRONMENT ART BIBLE',23,'code',amber,'right')
    label(1600,83,'THREE.JS    /    VISUAL DEVELOPMENT    01',16,'code',lavender,'right')
    image(folder.parent/'art/02-lantern-exchange.png',38,116,1322,744)
    for i,(name,col) in enumerate(zip(['Iron','Shadow','Skyline','Steam','Canvas','Paper','Brass','Light'],palette)):
        top=116+i*94
        box(1392,top,71,81,col)
        label(1484,top+36,name,24,'title')
        label(1484,top+63,col,16,'code',lavender)
    label(40,914,'ART DIRECTION',17,'code',amber)
    label(40,952,'Keep the distant city cool. Let paper lanterns warm the street. Save the brightest square of light for the memory in the merchant’s hand.',24,'sans',ivory)
    c.showPage()
for n,(title,order,entries,extra,*pins) in enumerate(selected,first):
    start(title)
    label(352,79,title,57,'title')
    label(1600,53,'THE LANTERN EXCHANGE',18,'code',lavender,'right')
    label(1600,83,f'SHEET  {n:02d}  /  {first+len(selected)-1:02d}',23,'code',amber,'right')
    ax,ay,aw,ah=image(next((folder/'art').glob(f'{n:02d}-*.png')),38,118,1176,784)
    if pins:
        for i,(px,py) in enumerate(pins[0]):
            x,y=ax+px*aw,ay+py*ah
            box(x-17,y-17,34,34,navy)
            box(x-14,y-14,28,28,amber)
            label(x,y+7,chr(65+i),21,'title',navy,'center')
    x=1248
    label(x,137,order,17,'code',amber)
    box(x,153,354,1,rule)
    sz=19 if len(entries)>4 else 20
    step=sz+5
    lines=[wrap(body,352,sz) for heading,body in entries]
    used=sum(len(a)*step+37 for a in lines)
    gap=(560-used)/(len(entries)-1)
    print(n, 'gap',gap)
    y=194
    for i,((heading,body),chunk) in enumerate(zip(entries,lines)):
        label(x,y,chr(65+i),21,'code',amber)
        label(x+35,y,heading,28,'title')
        y+=30
        for line in chunk:
            label(x,y,line,sz,'sans',ash)
            y+=step
        y+=7+gap
    box(x,756,354,1,rule)
    label(x,791,extra[0],17,'code',amber)
    for i,line in enumerate(wrap(extra[1],353,19)):
        label(x,822+i*24,line,19,'sans',ivory)
    for i,col in enumerate(palette):box(38+43*i,943,41,17,col)
    label(416,958,'THE LANTERN EXCHANGE     /     ENVIRONMENT ART BIBLE',16,'code',lavender)
    label(1600,958,'CONCEPT STUDY    •    PROPOSED SCALE',16,'code',lavender,'right')
    c.showPage()
c.save()
