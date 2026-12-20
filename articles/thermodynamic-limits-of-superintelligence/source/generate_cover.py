"""Generate Cerebro's quantitative cover infographic from the article's scenario."""
from math import log10, log2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H=1600,840
paper='#f3f0e9'; ink='#1b201d'; muted='#525b54'; rule='#c9cdc2'
accent='#345c45'; dark='#18241f'; lime='#cce8ab'
fontdir=Path('/usr/share/fonts/truetype/dejavu')
im=Image.new('RGB',(W,H),paper)
d=ImageDraw.Draw(im)
def text(x,y,s,size,colour=ink,face='Sans',anchor='lt'):
    f=ImageFont.truetype(str(fontdir/f'DejaVu{face}.ttf'),size)
    d.text((x,y),s,font=f,fill=colour,anchor=anchor)
def line(points,colour,width=1):
    d.line(points,fill=colour,width=width)
def rect(bounds,colour):
    d.rectangle(bounds,fill=colour)

p0=0.0554
benchmarks=[(3.63,'3.63 TW','2025 world electricity'),(510,'510 TW','Net heat: +1 W/m²'),(121500,'121,500 TW','All absorbed sunlight')]
years=[2*log2(p/p0) for p,_,_ in benchmarks]
assert [round(t) for t in years]==[12,26,42]

# Asymmetric editorial focal panel.
rect((0,0,534,H),dark)
rect((45,45,53,53),lime)
text(66,40,'CEREBRO',23,lime,'Sans-Bold')
text(46,98,'THE PHYSICAL LIMITS',21,lime,'SansMono')
text(46,127,'OF AI SCALING',21,lime,'SansMono')
line([(46,178),(487,178)],'#53685a',2)
text(36,219,'42',184,lime,'Serif')
text(48,413,'YEARS',35,lime,'Sans-Bold')
text(48,471,'to a power demand',33,paper,'Serif')
text(48,513,'as large as Earth’s',33,paper,'Serif')
text(48,555,'absorbed sunlight.',33,paper,'Serif')
line([(46,619),(487,619)],'#53685a',2)
text(48,642,'IF COMPUTATIONAL POWER',21,lime,'SansMono')
text(48,673,'DOUBLES EVERY TWO YEARS',21,lime,'SansMono')
text(48,720,'From 55.4 GW in 2025.',23,paper)
text(48,754,'Illustrative scenario, not a forecast.',19,'#c4d1c4')

# Quantitative panel: straight exponential trajectory on a logarithmic axis.
text(581,43,'A FINITE PLANET',30,accent,'Sans-Bold')
text(581,88,'The arithmetic of exponential power growth',32,ink,'Serif')
text(581,136,'Continuous power demand  /  TW  /  logarithmic scale',21,muted,'SansMono')
x0,x1=655,1515
y0,y1=677,197
lx,ux=log10(0.03),log10(200000)
def xx(t): return x0+(x1-x0)*t/43.5
def yy(p): return y0-(y0-y1)*(log10(p)-lx)/(ux-lx)

for p,label in [(0.1,'0.1'),(1,'1'),(10,'10'),(100,'100'),(1000,'1k'),(10000,'10k'),(100000,'100k')]:
    y=yy(p)
    line([(x0,y),(x1,y)],rule,1)
    text(x0-11,y,label,17,muted,'SansMono','rm')
line([(x0,y0),(x1,y0)],ink,2)
line([(x0,y0),(x0,y1)],ink,2)
for t in [0,10,20,30,40]:
    x=xx(t)
    line([(x,y0),(x,y0+8)],ink,2)
    text(x,y0+16,str(2025+t),19,muted,'SansMono','mt')

# Highlight milestones, with each label directly next to its intersection.
for (p,amount,label),t in zip(benchmarks,years):
    x,y=xx(t),yy(p)
    line([(x0,y),(x,y)],accent,2)
    for sy in range(int(y)+8,y0,12):
        line([(x,sy),(x,min(sy+5,y0))],rule,2)
line([(xx(0),yy(p0)),(xx(years[-1]),yy(benchmarks[-1][0]))],accent,6)

# Endpoint markers and annotations, placed on the open side of the trajectory.
def dot(x,y):
    d.ellipse((x-8,y-8,x+8,y+8),fill=lime,outline=accent,width=3)
dot(xx(0),yy(p0))
text(x0+60,yy(p0)-29,'55.4 GW',24,ink,'Sans-Bold')
text(x0+60,yy(p0)+1,'2025 data centres',18,muted)
for (p,amount,label),t in zip(benchmarks[:2],years[:2]):
    x,y=xx(t),yy(p)
    dot(x,y)
    text(x+17,y+9,f'{round(t)} YEARS / {amount}',22,accent,'Sans-Bold')
    text(x+17,y+40,label,21,ink)
x,y=xx(years[-1]),yy(benchmarks[-1][0])
dot(x,y)
text(x-195,y+13,'42 YEARS   /   121,500 TW',26,accent,'Sans-Bold','rt')
text(x-195,y+43,'All absorbed sunlight',23,ink,'Sans','rt')

line([(581,724),(1545,724)],rule,2)
text(581,744,'P(t) = 0.0554 × 2^(t/2) TW',22,accent,'SansMono')
text(581,777,'t = years since 2025. Heat benchmark assumes net additional energy.',19,muted)
text(1545,807,'Sources: IEA · EIA · NASA | Calculations: Khalid Saqr',16,muted,'Sans','rt')

out=Path(__file__).resolve().parents[1]/'figures'/'scaling-ceiling.webp'
im.save(out,'WEBP',lossless=True,method=6)
