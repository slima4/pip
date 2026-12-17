from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import glob, os
for name,f in [('body','Arial'),('bold','Arial Bold'),('display','DIN Alternate Bold'),('mono','Andale Mono'),('italic','Georgia Italic')]:
 fm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+f+'.ttf'))
W,H=1200,820
c=Canvas('output/pdf/Sleep-Signal.pdf',pagesize=(W,H))
c.setTitle('Sleep Signal  /  Game concept book')
c.setAuthor('Sleep Signal  /  Visual development')
ink='#102023'; paper='#FFF4E4';gold='#FFBF41'; mist='#C7D5D4';green='#85E4CF'; red='#EA4A2E'
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,size=19,font='body',col=paper):
 c.setFillColor(HexColor(col));c.setFont(font,size);c.drawString(x,H-y,s)
 if x+fm.stringWidth(s,font,size)>W-10:print('over',s)
def para(x,y,s,w,size=19,step=26,col=mist):
 line=''
 for word in s.split():
  n=(line+' '+word).strip()
  if fm.stringWidth(n,'body',size)>w:
   txt(x,y,line,size,'body',col);y+=step;line=word
  else:line=n
 txt(x,y,line,size,'body',col)
 return y
def art(i,x,y,w,h):
 c.drawImage(glob.glob('concept/art/0%d-*.png'%i)[0],x,H-y-h,w,h)
def logo(x,y,d,color):
 for i in [0,2,4]:rect(x+i*d/9,y+i*d/9,d-2*i*d/9,d-2*i*d/9,color if i!=2 else ink)
def panel():
 rect(0,0,W,H,ink)
def foot(i,x=36):
 logo(x,763,21,gold);txt(x+34,778,'SLEEP SIGNAL     /     0%d'%i,14,'mono',paper)
def section(x,y,k,title,body,w):
 txt(x,y,k,15,'mono',gold)
 txt(x,y+37,title,29,'display')
 return para(x,y+68,body,w,18,24)
panel()
# Custom monospaced pixel lettering
letters={'S':[15,16,16,14,1,1,30],'L':[16]*6+[31],'E':[31,16,16,30,16,16,31],'P':[30,17,17,30,16,16,16],'I':[31,4,4,4,4,4,31],'G':[15,16,16,23,17,17,15],'N':[17,25,25,21,19,19,17],'A':[14,17,17,31,17,17,17]}
def word(x,y,s,d,col):
 for char in s:
  for j,row in enumerate(letters[char]):
   for k in range(5):
    if row&(16>>k):rect(x+d*k,y+d*j,d+.15,d+.15,col)
  x+=d*6
logo(39,34,26,gold)
txt(79,53,'GAME CONCEPT    /    VISUAL DEVELOPMENT     01',16,'mono',paper)
txt(870,53,'THREE.JS    /    WEB    /    3D',15,'mono',mist)
word(40,100,'SLEEP',14,paper);word(504,100,'SIGNAL',14,gold)
txt(40,252,'A little repair robot can hear the dreams of sleeping machines. One of them knows its name.',25,'italic')
for i,cx in enumerate([1250,1325,1130]):
 x=40+i*376
 c.saveState();path=c.beginPath();path.rect(x,H-730,368,430);c.clipPath(path,stroke=0)
 art(i+1,x+184-cx*0.48,300,1672*.48,941*.48);c.restoreState()
 txt(x,771,'ABC'[i]+'   /   '+['EXPLORATION','MYSTERY','PURSUIT'][i],16,'mono',[green,'#FFC2C7','#FFAA67'][i])
c.showPage()
for i,(title,tag,col,blurb) in enumerate([
('The Waking Lake','EXPLORATION   /   FIRST CHOICE',green,'A low note ripples across the lake. Echo it at three pillars to raise the path. The giant wakes and whispers “Pip” in your voice.'),
('The Lantern Exchange','MYSTERY   /   MEMORY TRADING','#FFC2C7','A merchant offers Pip a memory of tomorrow. Borrow the cube and follow its melody through the market. Which robot remembers a day that hasn’t happened yet?'),
('The Walking Observatory','PURSUIT   /   TIMED TRAVERSAL','#FFAA67','Every footstep leaves a square of solid ground in the shifting sand. Run from print to print, then catch a ride on the giant’s foot before the eclipse ends.')]):
 panel();art(i+1,0,0,W,W*941/1672)
 txt(37,723,'ABC'[i]+'   /   '+tag,15,'mono',col)
 txt(35,779,title,41,'display')
 para(525,722,blurb,630,20,27,paper)
 txt(1152,799,'0%d'%(i+2),13,'mono',col)
 c.showPage()
panel()
art(4,0,0,825,550)
txt(36,610,'THE PLAYER     /     CHARACTER STUDIES',15,'mono',gold)
txt(33,696,'Pip',79,'display')
txt(190,685,'A repair robot with a very good ear.',29,'italic')
foot(5)
txt(860,60,'CAMERA   /   THIRD PERSON',15,'mono',green)
txt(858,119,'Seen from behind',38,'display')
para(860,165,'Keep Pip low in frame, boots visible. Pull back while running so the player can see where to land.',290,19,26)
section(860,305,'01    /    MOTION','The scarf','The tails trail behind each turn and settle when Pip stops to listen.',290)
section(860,460,'02    /    DIRECTION','The antenna','The tip leans toward a nearby signal. Face the source and it stands upright.',290)
section(860,622,'03    /    RHYTHM','The backpack','The square flashes with every note. A short blink and a long glow teach the rhythm even with sound off.',290)
c.showPage()
panel()
art(5,0,0,755,755)
logo(32,777,21,gold);txt(68,793,'SLEEP SIGNAL    /    06                   LEVEL PLAN    /    THE WAKING LAKE',14,'mono')
txt(792,54,'A    /    OPENING PLAYTEST',15,'mono',green)
txt(790,115,'The first five minutes',39,'display')
para(792,158,'Walk with WASD. Move the mouse to look. Tap or hold Space to send a note.',361,18,24)
section(792,247,'01    /    NEAR SHORE','Send a blink','The first pillar blinks once. Tap Space to copy it. A ripple races along the stone to the next island.',364)
section(792,411,'02    /    MIDDLE ISLAND','Hold the note','The second pillar stays lit. Hold Space until the square on Pip’s pack fills up. The last pillar starts to sing.',364)
section(792,575,'03    /    FAR ISLAND','Play both back','Tap, then hold. The submerged steps rise and the giant opens one eye. Miss a note and the pillar repeats the cue.',364)
rect(792,739,360,1,'#476160')
txt(792,772,'Can a new player wake the giant',20,'italic',green)
txt(792,799,'with the sound turned off?',20,'italic',green)
c.showPage();c.save()
