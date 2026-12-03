"""Standalone flat-stage/prop primitives; original film geometry, no film inputs required."""
from pathlib import Path
from io import BytesIO
import math,re
from models import fragment,doc
from animation import actor,POSES
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
ROOT=Path(__file__).resolve().parents[1]
INK='#655f53';DARK='#332f30';W=1920;H=1080
fontdata=(ROOT/'assets/fonts/NotoSansBengali.ttf').read_bytes();hbfont=hb.Font(hb.Face(fontdata));hb.ot_font_set_funcs(hbfont)
tt=TTFont(BytesIO(fontdata));gs=tt.getGlyphSet();gn=tt.getGlyphOrder();UPM=tt['head'].unitsPerEm
def path(d,f='none',s=INK,w=3):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def rect(x,y,w,h,f,r=0,s=INK,sw=3):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'

def ell(x,y,rx,ry,f,s=INK,w=3):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'

def line(x,y,a,b,c=INK,w=3):return path(f'M{x} {y}L{a} {b}','none',c,w)

def poly(p,f,s=INK,w=3):return path('M'+' L'.join(f'{x} {y}' for x,y in p)+'Z',f,s,w)

def group(s,x=0,y=0,k=1):return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'

def label(text,x,y,size=32,col=DARK,center=False):
 buf=hb.Buffer();buf.add_str(text);buf.guess_segment_properties();hb.shape(hbfont,buf)
 scale=size/UPM;adv=sum(p.x_advance for p in buf.glyph_positions);x-=adv*scale/2 if center else 0
 out='';xx=0
 for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
  pen=SVGPathPen(gs);gs[gn[info.codepoint]].draw(pen)
  out+=f'<g transform="translate({xx+pos.x_offset} {pos.y_offset})"><path d="{pen.getCommands()}"/></g>';xx+=pos.x_advance
 return f'<g fill="{col}" stroke="none" transform="translate({x} {y}) scale({scale} {-scale})">{out}</g>'

def svg(layers):return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+''.join(f'<g id="{k}">{v}</g>' for k,v in layers.items())+'</svg>'

def palette(night=False):
 return dict(wall='#ddd5bf' if not night else '#778589',trim='#b9c4ad' if not night else '#5d747b',floor='#cfbda0' if not night else '#77766f',sky='#dce5d7' if not night else '#344b5a',leaf='#83956c' if not night else '#536f64',wood='#ac8460' if not night else '#796e60',light='#f5eedc' if not night else '#e2c889')

def floor(y=815,col='#cbbb9d',inside=True):
 s=rect(0,y,1920,1080-y,col,0,'none')
 if inside:
  s+=line(0,y,1920,y,'#a3947e',4)
  for xx in [-800,-100,600,1300,2000,2700]:s+=line(960+(xx-960)*.33,y,xx,1080,'#b5a88f',2)
  s+=path(f'M0 {y+115}Q960 {y+85}1920 {y+115}','none','#b5a88f',2)
 return s

def window(x,y,w=260,h=330,night=False,curtain=False):
 p=palette(night);s=rect(x-12,y-12,w+24,h+24,p['wood'],9)+rect(x,y,w,h,p['sky'],4)
 s+=ell(x+w*.7,y+h*.28,22,22,'#f1e5b9' if night else '#faf2d6','none')
 s+=path(f'M{x} {y+h*.73}Q{x+w*.18} {y+h*.5} {x+w*.4} {y+h*.78}Q{x+w*.7} {y+h*.55} {x+w} {y+h*.77}L{x+w} {y+h}H{x}Z',p['leaf'],'none')
 for a in [.25,.5,.75]:s+=line(x+w*a,y+4,x+w*a,y+h-4,'#77827a',5)
 s+=line(x,y+h*.5,x+w,y+h*.5,'#77827a',5)+rect(x-22,y+h, w+44,16,p['wood'],4)
 if curtain:
  s+=line(x-35,y-28,x+w+35,y-28,DARK,6)
  s+=path(f'M{x-28} {y-20}H{x+56}Q{x+42} {y+h*.5} {x+14} {y+h-20}L{x-22} {y+h-28}Z','#b7b29a')
  s+=path(f'M{x+w-56} {y-20}H{x+w+28}L{x+w+22} {y+h-28}L{x+w-14} {y+h-20}Q{x+w-42} {y+h*.5} {x+w-56} {y-20}Z','#b7b29a')
 return s

def door(x,y,w=240,h=580,open=True,night=False):
 p=palette(night);s=rect(x-16,y-16,w+32,h+24,p['wood'],8)+rect(x,y,w,h,'#6c776b' if open else p['wood'],4)
 if open:s+=poly([(x,y+4),(x+w*.45,y+26),(x+w*.45,y+h-5),(x,y+h)],'#b49671')+line(x+w*.39,y+190,x+w*.39,y+230,DARK,5)
 else:
  for yy in [y+35,y+h*.52]:s+=rect(x+24,yy,w-48,h*.37,'none',5,'#856d53',3)
  s+=ell(x+w-28,y+h*.53,5,7,'#d2bb7e')
 return s+rect(x-27,y+h,w+54,18,'#a79981',4)

def plant(x,y,k=1,night=False):
 p=palette(night);s=''
 for dx,dy in [(-35,-140),(30,-185),(-55,-210),(65,-120),(0,-245)]:
  s+=path(f'M0-20Q{dx*.4}-90 {dx} {dy}','none','#728060',5)
  s+=path(f'M{dx} {dy}q-55-32-28-70q65 15 28 70Z',p['leaf'])
 s+=path('M-49-55Q0-40 49-55L35 10Q0 27-35 10Z','#b87856')+ell(0,-55,49,11,'#ce9d72')
 return group(s,x,y,k)

def chair(x,y,k=1,empty=True):
 s=path('M-73-258Q0-280 73-258L69-115H-69Z','#bb9870')
 for xx in [-40,-14,14,40]:s+=line(xx,-242,xx,-134,'#876b51',5)
 s+=rect(-84,-116,168,27,'#a67f5a',8)+line(-65,-90,-74,0,'#866c53',12)+line(64,-90,76,0,'#866c53',12)
 return group(s,x,y,k)

def stool(x,y,k=1):return group(ell(0,-90,68,19,'#b7936a')+line(-43,-77,-53,0,'#8b7158',10)+line(43,-77,53,0,'#8b7158',10)+line(-43,-25,43,-25,'#8b7158',6),x,y,k)

def table(x,y,w=400,h=220,col='#a98660'):
 return line(x-w*.4,y-h+28,x-w*.42,y,INK,14)+line(x+w*.4,y-h+28,x+w*.42,y,INK,14)+rect(x-w/2,y-h,w,35,col,10)+line(x-w*.4,y-60,x+w*.4,y-60,'#937858',8)

def cup(x,y,k=1,blue=False,crack=False):
 col='#83aeb6' if blue else ('#d7b16c' if crack else '#e6dcc0')
 s=path('M23-38Q57-41 48-13Q42-1 26-10','none',INK,5)
 s+=path('M-27-44Q0-37 27-44L24-5Q0 8-24-5Z',col)+ell(0,-44,27,7,'#eee0bc' if not blue else '#bed4d2')+ell(0,-44,20,3,'#7f654b','none')
 if crack:s+=path('M-8-35L-3-25L-9-18L-3-8','none','#78664b',2)
 return group(s,x,y,k)

def kettle(x,y,k=1):
 return group(path('M-22-55Q-57-77-49-19','none',INK,7)+path('M-34-44Q-41 5-16 12H26Q52 0 40-44Z','#9aaba6')+path('M38-22L67-59L74-54L54-4Z','#9aaba6')+ell(4,-45,36,8,'#c0cbc1')+ell(4,-58,9,7,'#887457'),x,y,k)

def photo(x,y,w=180,h=235,new=False,garland=False):
 s=rect(x,y,w,h,'#9d7655' if not new else '#b0804c',8,DARK,4)+rect(x+12,y+12,w-24,h-24,'#dbd3bc',3)
 # The recognisable portrait uses the locked Anwar head/wardrobe, not a substitute face.
 f=fragment('anwar','front','smile');f=re.sub(r'id="([^"]+)"',r'id="portrait-\1"',f);f=re.sub(r'url\(#([^\)]+)\)',r'url(#portrait-\1)',f)
 s+=f'<svg x="{x+20}" y="{y+20}" width="{w-40}" height="{h-40}" viewBox="115 85 210 300">'+doc(f,440,640).split('>',1)[1].rsplit('</svg>',1)[0]+'</svg>'
 if not new:s+=path(f'M{x+w-13} {y+h-22}l-12 8 9 6','none','#e5cba4',3)
 if garland:
  for i in range(23):
   u=i/22;xx=x+10+(w-20)*u;yy=y+22+115*math.sin(math.pi*u)
   s+=ell(xx,yy,9,9,'#faf3d9','#c5c4a7',1.5)
 return s

def wallclock(x,y,night=False):
 return ell(x,y,48,48,'#e6deca')+ell(x,y,39,39,'#f6efdb')+line(x,y,x-2,y-24,DARK,3)+line(x,y,x+25,y+6,DARK,3)+ell(x,y,3,3,DARK)

def shelf(x,y,w=330,old=True,new=False):
 s=rect(x-8,y-5,w+16,21,'#a3805b',5)+poly([(x+12,y+16),(x+58,y+16),(x+16,y+56)],'#b39a74')+poly([(x+w-12,y+16),(x+w-58,y+16),(x+w-16,y+56)],'#b39a74')
 if old:s+=cup(x+82,y-9,.72,crack=True)
 if new:s+=cup(x+215,y-9,.8,blue=True)
 return s

def basket(x,y,k=1):
 s=path('M-68-60Q0-112 68-60L51 5Q0 29-51 5Z','#b69b65')
 for xx in [-35,-15,10,32]:s+=line(xx,-55,xx*.8,4,'#8e805b',2)
 for xx,dy in [(-40,-99),(-10,-115),(27,-107),(48,-86)]:s+=path(f'M{xx} -53Q{xx-48} {dy-27} {xx-9} {dy}Q{xx+40} {dy-8} {xx} -53Z','#7d9361')
 return group(s,x,y,k)


def mitu_sleeping_area():
 p=palette(True)
 bg=rect(0,0,1920,1080,'#7e8c8b',0,'none')+floor(832,'#7b7e74')+window(170,215,324,349,True,True)
 bg+=door(680,246,218,586,True,True)+rect(1630,494,149,303,'#9b9175',13)
 bg+=rect(1075,742,705,105,'#b1ad94',12)+rect(1084,699,683,58,'#d0c8aa',15)+rect(1582,675,160,54,'#ddd3b5',17)
 bg+=line(1105,848,1105,947,INK,11)+line(1745,848,1745,947,INK,11)
 bg+=rect(1000,698,57,130,'#968c71',6)+line(1028,691,1028,623,INK,5)+path('M975 632L996 576H1061L1080 632Z','#cbb578')
 sleeper=actor('piu',1,220,ground=474.5,scale=1,poses=POSES['rest'],emotion='neutral',isblink=True,ident='sleep')
 fixed=f'<g id="sleeping-piu-fixture" stroke="{DARK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" transform="translate(1810 555) rotate(90) scale(.8)">{sleeper}</g>'
 # Blanket covers body only; the child's face stays clear on the pillow.
 blanket=path('M1100 704Q1310 672 1575 713V812H1092Z','#99a88e')+path('M1110 721Q1330 691 1572 731','none','#c2c5a6',4)
 bg+=blanket
 return {'background':bg,'midground':'','foreground':'','fixed-character-fixture':fixed+blanket}


def namespace_ids(fragment,prefix):
 """Namespace one imported SVG fragment before composing duplicate props/portraits."""
 assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*',prefix)
 fragment=re.sub(r'id="([^"]+)"',lambda m:'id="'+prefix+'-'+m.group(1)+'"',fragment)
 fragment=re.sub(r'url\(#([^\)]+)\)',lambda m:'url(#'+prefix+'-'+m.group(1)+')',fragment)
 fragment=re.sub(r'(href=")#([^"]+)',lambda m:m.group(1)+'#'+prefix+'-'+m.group(2),fragment)
 return fragment
