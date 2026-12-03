"""27 original Bangladesh-style stage variants, with rebuildable vector layers.
Research coverage and artistic/physical continuity remain incomplete: see docs/KNOWN_ISSUES.md.
"""
import math,re
import xml.etree.ElementTree as ET
import stage_primitives as E
I='#584936';WOOD='#87502f';SHADOW='#513d2b';CREAM='#f7e5b9';TEAL='#287f7a';RED='#aa3d32';GOLD='#d5a13f';GREEN='#3f7939';METAL='#9aafb3'
def p(d,f='none',s=I,w=3):return E.path(d,f,s,w)
def r(x,y,w,h,f,rad=0,s=I,sw=3):return E.rect(x,y,w,h,f,rad,s,sw)
def e(x,y,rx,ry,f,s=I,w=3):return E.ell(x,y,rx,ry,f,s,w)
def l(x,y,a,b,c=I,w=3):return E.line(x,y,a,b,c,w)
def poly(pts,f,s=I,w=3):return E.poly(pts,f,s,w)
def g(s,x=0,y=0,k=1):return E.group(s,x,y,k)
def text(t,x,y,size=26,c=I,center=False):return E.label(t,x,y,size,c,center)
def named(name,s):return f'<g data-object="{name}">{s}</g>'
def flower(x,y,k=1,col='#dc7953'):
 s=''
 for i in range(6):
  a=i*math.pi/3;s+=e(math.cos(a)*11,math.sin(a)*11,7,7,col,'none')
 return g(s+e(0,0,5,5,'#efcb62','none'),x,y,k)
def leaf(x,y,ang=0,k=1,col=GREEN):
 return f'<g transform="translate({x} {y}) rotate({ang}) scale({k})">'+p('M0 0Q-66-12-30-77Q22-51 0 0Z',col)+p('M0 0L-24-59','none','#56773e',2)+'</g>'
def bush(x,y,k=1,col=GREEN):
 s=''
 for xx,yy,rx,ry in [(-65,-16,73,44),(0,-45,77,68),(77,-20,77,48),(-20,2,90,40)]:s+=e(xx,yy,rx,ry,col,'none')
 return g(s,x,y,k)
def banana(x,y,k=1):
 s=p('M-12 0Q-20-140 15-330L28-325Q8-140 14 0Z','#a6a257')
 for a,d in [(-1,0),(1,0),(-1,70),(1,95),(-1,155),(1,160)]:
  yy=-340+d
  s+=p(f'M16 {yy}Q{a*90} {yy-115} {a*180} {yy-38}Q{a*80} {yy-42} 16 {yy}Z','#447c3b' if d%2 else '#61933d')
  s+=p(f'M16 {yy}Q{a*80} {yy-92} {a*176} {yy-38}','none','#b5b35c',2)
 return named('banana-clump',g(s,x,y,k))
def tree(x,y,k=1,col='#376b3a'):
 s=p('M-36 0L-26-280L-99-380L-74-392L0-317L50-445L75-432L29-265L44 0Z','#80603a')
 for xx,yy,rx,ry in [(-100,-393,140,97),(30,-489,146,100),(134,-376,143,119),(-39,-319,143,97)]:s+=e(xx,yy,rx,ry,col,'none')
 s+=bush(-105,-402,.66,'#4f843a')+bush(97,-465,.65,'#5b8c3d')
 return named('mango-tree',g(s,x,y,k))
def palm(x,y,k=1):
 s=p('M-15 0Q20-250 0-450L14-450Q48-230 17 0Z','#8f7950')
 for a in range(0,360,45):
  s+=f'<g transform="translate(7 -451) rotate({a})">'+p('M0 0Q90-90 182 9Q99-33 0 0Z','#39733e')+'</g>'
 for i in range(5):s+=e((i-2)*10,-437+(i%2)*12,12,15,'#8d9847')
 return g(s,x,y,k)
def pot(x,y,k=1,col='#b65f36',plant=True):
 s=''
 if plant:
  for dx,dy,a in [(-34,-90,-35),(28,-130,35),(-9,-172,0),(48,-56,65)]:
   s+=p(f'M0-25Q{dx} {dy/2} {dx} {dy}','none','#55743c',4)+leaf(dx,dy,a,.8)
 s+=p('M-45-45H45L34 6Q0 26-34 6Z',col)+e(0,-45,45,10,'#cf8d50')
 return named('terracotta-pot',g(s,x,y,k))
def pitcher(x,y,k=1):
 s=p('M-20-89H20L17-58Q67-17 36 13Q0 36-36 13Q-67-17-17-58Z','#be713f')+e(0,-89,23,7,'#d9a06a')+p('M-39-8Q0 7 39-8','none','#9b5532',3)
 return named('water-kolshi',g(s,x,y,k))
def bucket(x,y,k=1,col='#3c8c9b'):
 return g(p('M-40-60H40L30 5Q0 20-30 5Z',col)+e(0,-60,40,9,'#92c1c1')+p('M-36-63Q0-137 36-63','none',I,4),x,y,k)
def pump(x,y,k=1):
 s=poly([(-118,16),(110,16),(160,70),(-150,70)],'#a1946c')+r(-50,-26,96,42,'#a59a75',3)
 s+=r(-20,-205,40,185,'#2d8075',9)+p('M-20-180H-65V-148H-44V-159H-18Z','#368d7a')+r(-25,-221,50,24,'#498f7b',5)
 s+=p('M3-218Q-2-277 65-279L109-310','none',I,9)+e(0,-215,9,9,'#a9b99e')
 return named('hand-tubewell',g(s,x,y,k))
def fence(x,y,w=300,h=155):
 s=''
 for xx in range(int(x),int(x+w)+1,26):s+=l(xx,y,xx,y-h,'#8e794b',8)
 for yy in [y-h+18,y-30]:s+=l(x,yy,x+w,yy,'#b29a57',9)
 for xx in range(int(x),int(x+w),52):s+=l(xx,y-h+16,min(xx+50,x+w),y-31,'#755f3d',3)
 return named('bamboo-fence',s)
def woven(x,y,w,h,col='#c59c54'):
 s=r(x,y,w,h,col,5)+r(x+11,y+11,w-22,h-22,'none',3,'#886535',3)
 for yy in range(int(y+21),int(y+h-11),14):s+=l(x+14,yy,x+w-14,yy,'#b68a48',2)
 for xx in range(int(x+24),int(x+w-10),28):s+=l(xx,y+14,xx,y+h-14,'#d7b872',2)
 return s

def mat(x,y,w=380,h=130,col='#ae744b'):
 pts=[(x,y),(x+w,y),(x+w+45,y+h),(x-45,y+h)]
 s=poly(pts,col)+poly([(x+12,y+14),(x+w-12,y+14),(x+w+24,y+h-15),(x-24,y+h-15)],'#c5a667')
 for yy in range(int(y+25),int(y+h-15),16):s+=l(x-10,yy,x+w+10,yy,'#97764d',2)
 for xx in range(int(x+30),int(x+w),54):s+=poly([(xx,y+34),(xx+16,y+55),(xx,y+76),(xx-16,y+55)],'#a24e3d','none')
 return named('shitalpati-floor-mat',s)
def cloth(x,y,w=130,h=180,col='#bc5143',check=True):
 s=p(f'M{x} {y}Q{x+w/2} {y+15} {x+w} {y}L{x+w-4} {y+h}Q{x+w/2} {y+h-12} {x+7} {y+h}Z',col)
 for xx in range(int(x+18),int(x+w-7),27):s+=l(xx,y+13,xx,y+h-14,'#efc78b',3)
 if check:
  for yy in range(int(y+22),int(y+h),31):s+=l(x+9,yy,x+w-6,yy,'#e2ac79',3)
 return s

def room(wall='#e3c78f',fl='#a36d48',rural=False):
 s=r(0,0,1920,1080,wall,0,'none')
 s+=poly([(0,0),(1920,0),(1785,122),(155,122)],'#a48052' if rural else '#e9d6ac','none')
 s+=poly([(0,0),(155,122),(155,812),(0,932)],'#c6a570' if rural else '#d9ba8f','none')
 s+=poly([(1785,122),(1920,0),(1920,940),(1785,812)],'#b98d5d' if rural else '#c9a781','none')
 s+=poly([(0,932),(155,812),(1785,812),(1920,940),(1920,1080),(0,1080)],fl,'none')
 s+=l(155,812,1785,812,'#855c3e',5)+r(153,790,1634,22,'#98613e',0,'none')
 if rural:
  for xx in range(190,1800,190):s+=l(xx,122,xx-120,0,'#705139',11)
  s+=r(140,114,1660,24,'#664730',3)+r(140,144,1660,10,'#aa8150',2)
 else:
  for yy in [900,1005]:s+=l(0,yy,1920,yy,'#b69b7c',2)
  for xx in [-600,0,600,1200,1800,2400]:s+=l(960+(xx-960)*.33,812,xx,1080,'#b69b7c',2)
 return s

def vent(x,y,w=180,h=75):
 s=r(x,y,w,h,'#947b55',3)
 for yy in range(int(y+12),int(y+h-10),22):
  for xx in range(int(x+11),int(x+w-8),28):s+=r(xx,yy,16,12,'#534f38',1,'none')
 return named('ventilation-jaali',s)
def window(x,y,w=330,h=340,curtain=True,urban=False):
 s=r(x-15,y-16,w+30,h+35,'#805336',3)+r(x,y,w,h,'#8ecedd',1)
 clip=f'window-view-{x}-{y}-{w}-{h}'
 s+=f'<defs><clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#{clip})">'
 if urban:
  for xx,yy,ww in [(x,y+94,70),(x+65,y+54,112),(x+196,y+120,133)]:
   s+=r(xx,yy,ww,h-(yy-y),'#bda282',0,'none')
   for wy in range(int(yy+20),int(y+h-20),49):
    for wx in range(int(xx+13),int(xx+ww-12),38):s+=r(wx,wy,17,26,'#6d8e91',0,'none')
 else:
  s+=bush(x+40,y+h,1.45,'#5d8c43')+bush(x+w-27,y+h+10,1.25,'#3e733b')
 s+='</g>'
 for xx in range(int(x+30),int(x+w),42):s+=l(xx,y+5,xx,y+h-5,'#456f66',4)
 s+=l(x,y+h*.5,x+w,y+h*.5,'#456f66',5)+r(x-25,y+h+3,w+50,16,'#a36d3d',3)
 # Hinged painted shutters are separate from curtains; visible domestic joinery.
 if not urban:
  for side in [-1,1]:
   sx=x-64 if side==-1 else x+w+6
   s+=r(sx,y,58,h,'#33867d',3)
   for yy in range(int(y+19),int(y+h-8),31):s+=l(sx+8,yy,sx+50,yy,'#225d58',3)
 if curtain:
  s+=l(x-42,y-38,x+w+42,y-38,SHADOW,5)
  for sx in [x-31,x+w-44]:
   s+=p(f'M{sx} {y-32}H{sx+75}L{sx+60} {y+h-15}L{sx+2} {y+h-7}Q{sx+20} {y+h*.55} {sx} {y-32}Z','#c9684a')
   for yy in [y+35,y+128,y+230]:s+=flower(sx+34,yy,.55,'#e6af65')
   s+=l(sx+13,y+8,sx+25,y+h-30,'#a94d37',3)
 return named('window',s)
def door(x,y,w=230,h=560):
 s=r(x-18,y-18,w+36,h+30,'#6f4930',4)+r(x,y,w,h,'#434b38',1)
 s+=poly([(x+3,y+4),(x+w*.42,y+32),(x+w*.42,y+h-14),(x+3,y+h)],'#9e6339')
 for yy in [y+45,y+h*.54]:s+=poly([(x+14,yy),(x+w*.35,yy+17),(x+w*.35,yy+h*.30),(x+14,yy+h*.30-8)],'#895030')
 s+=l(x+w*.36,y+h*.46,x+w*.36,y+h*.55,'#d5b16b',5)+r(x-28,y+h,w+56,22,'#bc9a68',3)
 return named('door',s)
def switch(x,y):
 return named('switch-and-surface-wire',p(f'M{x+28} {y}V164H1760','none','#86724d',3)+r(x,y,57,72,'#e9d7b0',5)+r(x+10,y+15,14,23,'#bcb7a3',2)+r(x+33,y+15,14,23,'#bcb7a3',2)+e(x+28,y+57,3,3,I))
def calendar(x,y):
 s=r(x,y,139,172,'#f4e8c7',2)+r(x,y,139,38,'#ad3f31',0,'none')+text('বাংলা পঞ্জিকা',x+70,y+27,17,'#fff1c5',True)
 for yy in range(3):
  for xx in range(7):s+=text(str((yy*7+xx+1)%30),x+11+xx*18,y+65+yy*30,12,'#ad3f31' if xx==5 else '#665342')
 return named('undated-calendar',s)
def fan(x,y,k=1,wall=False):
 s=''
 if wall:
  s+=r(-20,50,40,31,'#667f75',5)+l(0,57,0,3,'#526b65',8)
 for i in range(3):
  s+=f'<g transform="rotate({i*120})">'+p('M-5-7Q-73-86-119-44Q-134-10-25 7Z','#6e8b7e')+'</g>'
 s+=e(0,0,21,18,'#99b1a3')
 if wall:
  s+=e(0,0,111,111,'none','#657d73',4)
  for a in range(0,180,30):s+=l(-108*math.cos(a*math.pi/180),-108*math.sin(a*math.pi/180),108*math.cos(a*math.pi/180),108*math.sin(a*math.pi/180),'#8da397',2)
 return named('wall-fan' if wall else 'ceiling-fan',g(s,x,y,k))
def trunk(x,y,w=260,h=110):
 s=r(x,y,w,h,'#487e7a',9)+r(x,y,w,22,'#76aaa0',7)+r(x+14,y+30,w-28,h-45,'none',5,'#305f5b',3)
 for xx in [x+25,x+w-38]:s+=r(xx,y+7,17,39,'#c1b78a',3)
 s+=r(x+w/2-19,y+48,38,19,'#c1b78a',3)+l(x+w/2-10,y+56,x+w/2+10,y+56,I,3)
 return named('steel-storage-trunk',s)
def alna(x,y,k=1):
 s=l(-100,0,-100,-340,WOOD,10)+l(100,0,100,-340,WOOD,10)+l(-114,-320,114,-320,WOOD,10)+l(-105,-70,105,-70,WOOD,7)
 s+=cloth(-80,-310,73,170,'#b95647')+cloth(8,-310,76,210,'#365c82')
 s+=l(-119,0,-76,0,I,7)+l(77,0,120,0,I,7)
 return named('alna-clothes-stand',g(s,x,y,k))
def hurricane(x,y,k=1):
 s=r(-33,-8,66,17,'#ac7036',6)+p('M-22-17L-17-84H17L22-17Z','#d2d5ad')+r(-26,-96,52,16,'#9d6631',5)+p('M-30-16Q-70-126 0-126Q70-126 30-16','none',I,6)+e(0,-42,9,23,'#f5c65e','none')+l(-16,-13,16,-13,I,4)
 return named('hurricane-lantern',g(s,x,y,k))
def taka_scale(x,y,k=1):
 s=r(-32,-10,64,21,'#7b9690',5)+l(0,-10,0,-125,I,6)+l(-72,-112,72,-112,I,5)
 for xx in [-69,69]:s+=l(xx,-112,xx,-69,I,2)+e(xx,-63,42,10,'#acb9a5')
 return named('balance-scale',g(s,x,y,k))
def sack(x,y,k=1,col='#d0b17a'):
 s=p('M-58-105Q-42-163 46-144L65-108L60 10Q0 39-62 10Z',col)+e(1,-112,59,17,'#d6bf87')
 for xx,yy in [(-29,-113),(-12,-123),(10,-112),(35,-117),(-8,-101),(25,-100)]:s+=e(xx,yy,12,5,'#ab8749','none')
 s+=r(-34,-65,68,44,'#e7cf9b',2)+text('চাল',0,-32,24,'#825f38',True)
 return named('grain-sack',g(s,x,y,k))
def jar(x,y,k=1,col='#c28b38'):
 s=r(-27,-75,54,75,'#c5c8a2',8)+r(-23,-53,46,44,col,5,'none')+r(-30,-84,60,15,'#a54b37',4)+r(-18,-46,36,24,'#f0dda6',2,'none')
 return g(s,x,y,k)
def bowl(x,y,k=1):return g(p('M-45-18Q-36 21 0 22Q36 21 45-18Z','#a0b6b5')+e(0,-18,45,9,'#cad2c0')+e(0,-18,33,5,'#778e86'),x,y,k)
def steelpot(x,y,k=1):
 return named('aluminium-hari',g(p('M-45-58Q-57-4-25 6H25Q57-4 45-58Z','#a7b8b7')+e(0,-58,47,12,'#c6d0c7')+p('M-49-20Q-83-43-51-51M49-20Q83-43 51-51','none',I,5)+e(0,-68,12,6,'#8b9d93'),x,y,k))
def quilt(x,y,w=350,h=85,col='#8d4a61'):
 s=r(x,y,w,h,col,6)
 for xx in range(int(x+25),int(x+w-15),45):
  s+=poly([(xx,y+16),(xx+13,y+35),(xx,y+54),(xx-13,y+35)],'#d49f7b','none')
 s+=l(x+8,y+9,x+w-8,y+9,'#e0b881',3)+l(x+8,y+h-11,x+w-8,y+h-11,'#e0b881',3)
 return named('kantha-blanket',s)
def shelf(x,y,w=300):return r(x,y,w,18,'#a87942',3)+poly([(x+12,y+18),(x+49,y+18),(x+12,y+54)],'#805733')+poly([(x+w-12,y+18),(x+w-49,y+18),(x+w-12,y+54)],'#805733')
def hero_shelf(x,y,w=330,old=True,new=False):
 s=shelf(x,y,w)
 if old:s+=named('P01-cracked-memory-cup',E.cup(x+72,y-9,.8,crack=True))
 if new:s+=named('P05-new-blue-cup',E.cup(x+222,y-9,.8,blue=True))
 return named('hero-prop-shelf',s)
def tea_table(x=950,y=990):
 return named('tea-table',E.table(x,y,330,175,'#96603a')+named('service-cup',E.cup(x-50,y-177,.85))+E.kettle(x+66,y-180,.8))
def chair(x,y,k=1):
 s=p('M-73-265Q0-291 73-265L68-118H-68Z','#a16c3c')
 for xx in [-43,-14,14,43]:s+=r(xx-5,-247,10,108,'#61472e',4,'none')
 s+=r(-80,-118,160,25,'#b78449',7)+l(-61,-93,-72,0,SHADOW,10)+l(61,-93,72,0,SHADOW,10)+l(-65,-44,65,-44,'#8e623d',6)
 return named('wooden-chair',g(s,x,y,k))
def cane_seat(x,y,k=1):
 s=p('M-70-95Q-105-263-30-280H65Q128-228 92-95Z','#ba8f4b')
 for xx in range(-50,81,18):s+=l(xx,-239,xx,-118,'#dfbd72',5)
 s+=r(-83,-104,181,32,'#ab793d',15)+l(-55,-72,-65,0,I,9)+l(65,-72,78,0,I,9)
 return named('cane-chair',g(s,x,y,k))

def house(storm=False,night=False,gate=False):
 bg=r(0,0,1920,1080,'#86cbdc',0,'none')
 bg+=p('M0 300Q150 250 350 321Q650 210 940 302Q1230 211 1510 311Q1720 233 1920 301V850H0Z','#83ac65','none')
 bg+=palm(1770,710,1.15)+tree(120,835,1.35)+banana(435,796,1.15)+bush(1880,760,1.7)
 bg+=r(0,810,1920,270,'#c59b60',0,'none')+p('M0 930Q400 1020 920 910L1630 875L1920 1080H0Z','#d8b876','none')
 # Raised three-bay tin/wood home: gable + deep veranda + separate side service wing.
 bg+=poly([(475,378),(625,239),(1656,239),(1798,378)],'#758f98')
 for xx in range(620,1660,52):bg+=l(xx,250,xx+76,365,'#acc0bd',3)
 bg+=l(625,232,1654,232,'#5b7176',10)+poly([(493,379),(1734,379),(1734,811),(493,811)],'#b3b4a0')
 for xx in range(505,1720,26):bg+=l(xx,396,xx,794,'#8c9b92',2)
 for xx in [503,900,1320,1726]:bg+=r(xx,383,13,426,'#786044',2)
 bg+=r(492,695,1241,116,'#a28f69',0,'none')
 bg+=poly([(470,421),(1736,421),(1807,531),(408,531)],'#8b9ea0')
 for xx in range(477,1725,57):bg+=l(xx,433,xx+24,522,'#bed0c8',3)
 bg+=r(415,529,1396,24,'#715238',2)+r(450,550,1314,34,'#7b7656',0,'none')
 # Quiet shaded veranda back wall; shutter left, actual doorway right.
 bg+=r(520,584,1186,224,'#bca679',0,'none')+window(735,575,245,170,False)+door(1353,558,190,250)
 bg+=r(441,807,1360,39,'#b29569',3)+r(415,846,1411,35,'#c8af82',3)+r(391,881,1458,24,'#d4ba88',3)
 for xx in [485,1137,1747]:bg+=r(xx,548,18,295,'#855c37',3)+r(xx-5,565,28,16,'#ba8a4e',2)
 bg+=chair(1225,812,.55)+r(1043,684,94,85,'#bba373',5)+quilt(1043,675,94,30)
 # Side kitchen volume and practical water corner, not decorative potted-plant clones.
 bg+=poly([(0,582),(265,567),(349,669),(0,679)],'#8f9e93')+r(0,677,290,145,'#b39a6b',0)+fence(10,896,300,145)
 bg+=pump(177,930,.72)+bucket(270,973,.63)+pitcher(338,958,.7)
 bg+=p('M34 967Q150 940 268 981Q161 1018 34 991Z','#7faaa0','none')
 bg+=fence(20,844,377,180)+fence(1810,866,110,168)
 # Vegetables on a bamboo trellis and a domestic washing line at the edge.
 bg+=l(1788,430,1910,387,'#7f7951',6)+l(1897,387,1897,811,'#7f7951',7)
 for xx,yy in [(1795,425),(1845,413),(1895,397)]:bg+=bush(xx,yy,.43,'#547b3a')
 bg+=p('M1800 430Q1837 502 1885 419','none','#5c7b3e',4)+e(1841,485,13,32,'#91aa49')
 bg+=l(20,580,399,595,'#6e6947',3)+cloth(30,583,73,109,'#b35b45')+cloth(151,586,86,132,'#486e8d')
 bg+=pot(1861,963,.7,plant=True)+E.basket(1570,941,.6)
 # Named flat shadow shapes, no texture noise.
 bg+=p('M1410 905L1813 905L1920 985L1596 961Z','#ae8855','none')
 fg=leaf(30,1080,-35,2.3,'#315b35')+leaf(1880,1080,45,2.2,'#315b35')
 if gate:fg+=rickshaw(1557,1010,.82)
 if storm:
  bg+=p('M0 115Q180 13 370 128Q620 17 829 102Q1080 0 1320 108Q1630 0 1920 86V0H0Z','#344d65','none')
  for xx in range(50,1920,113):fg+=l(xx,124+(xx%5)*44,xx-26,205+(xx%5)*44,'#9bb7ba',3)
  for xx in [419,1803]:fg+=p(f'M{xx} 557Q{xx+10} 753 {xx-14} 885','none','#91b5b7',4)
  fg+=e(366,972,77,13,'none','#abc8c1',3)
 return {'background':nightify(bg) if night else bg,'midground':'','foreground':nightify(fg) if night else fg}

def rickshaw(x,y,k=1):
 s=''
 for xx in [-130,134]:
  s+=e(xx,0,72,72,'#45443c')+e(xx,0,61,61,'#d4c9a1')
  for a in range(0,360,30):s+=l(xx,0,xx+59*math.cos(a*math.pi/180),59*math.sin(a*math.pi/180),'#7d8e83',2)
 s+=l(-130,0,134,0,'#287e76',10)+p('M-110-23L-92-186H103L129-23Z','#b14338')+r(-89,-200,198,38,'#d4a04a',10)
 s+=p('M-124-208Q-155-445 32-452Q196-451 178-211Z','#287e76')+p('M-110-210Q-137-426 31-433Q174-433 160-211Z','#b94a3d')
 for j in range(6):s+=p(f'M{-90+j*44}-216Q{-123+j*41}-401 31-428','none','#e4b454',4)
 s+=p('M-108-193Q20-250 158-193','none','#e5bc62',8)
 for xx in [-64,17,97]:s+=flower(xx,-291,.9,'#f0bc5a')
 s+=poly([(-84,-129),(101,-129),(115,-31),(-95,-31)],'#256c78')+flower(0,-82,1.4,'#da9e4b')
 # The third wheel, cycle diamond, saddle and fork distinguish it from a two-wheel cart.
 s+=e(322,0,66,66,'#45443c')+e(322,0,55,55,'#d4c9a1')
 for a in range(0,360,30):s+=l(322,0,322+53*math.cos(a*math.pi/180),53*math.sin(a*math.pi/180),'#7d8e83',2)
 s+=p('M134 0L197-98L249 0H134L220-117L249 0M249 0L309-114L322 0','none','#287e76',8)
 s+=l(192,-105,227,-105,I,9)+l(307,-114,298,-153,I,6)+l(298,-153,329,-162,I,7)+e(249,0,15,15,'#6f7c63')+l(249,0,262,19,I,4)

 return named('cycle-rickshaw-painted-canopy',g(s,x,y,k))

def nightify(s):
 # Material-aware solid palette. Characters and hero props are appended later, untouched.
 mapping={'#e5c8b8':'#656c7a','#ced0a0':'#626f64','#86cbdc':'#263e60','#83ac65':'#3a6354','#e3c78f':'#666b71','#bca679':'#67665b','#c59b60':'#5f6b65','#d8b876':'#7c8071','#b3b4a0':'#6f7c7f','#8b9ea0':'#526a77','#758f98':'#4a626e','#a36d48':'#68615b','#e9d6ac':'#657078','#d9ba8f':'#5b636a','#c9a781':'#5b6467','#8ecedd':'#2c5273','#e7c795':'#6e6e71','#f0d2a3':'#6d6b70','#d9bb83':'#656c64','#f7e5b9':'#b5ac8c','#447c3b':'#315c42','#61933d':'#3e6b45','#3f7939':'#2f5940','#376b3a':'#294e3b','#4f843a':'#376443','#5b8c3d':'#407147','#3e733b':'#315642','#5d8c43':'#426c4b','#aa3d32':'#7e3e36','#c9684a':'#925b45','#a28f69':'#626b60','#b29569':'#7c7a65','#c8af82':'#8b8871','#d4ba88':'#9a9478'}
 return re.sub(r'#[0-9a-fA-F]{6}',lambda m:mapping.get(m.group().lower(),m.group()),s)

def veranda(dusk=False,wedding=False,post=False):
 bg=room('#e3c78f','#ab794f',True)
 # Tin side liner, exposed framing and overhead shelf are structural, not a generic room.
 bg+=r(155,158,1630,83,'#aaa78c',0,'none')
 for xx in range(172,1780,34):bg+=l(xx,160,xx,236,'#848c78',2)
 bg+=r(150,237,1640,20,'#795431',0)+vent(715,175,230,64)+vent(1160,175,204,64)
 bg+=window(260,321,298,300,True)+door(1480,279,238,533)
 bg+=switch(1402,441)+calendar(739,287)
 bg+=woven(164,665,171,100)+l(236,646,236,664,I,3)
 bg+=r(176,788,330,88,'#956239',5)+quilt(176,772,330,40,'#875468')+trunk(169,896,240,105)
 bg+=shelf(943,301,190)+bowl(994,296,.6)+bowl(1065,296,.6)
 bg+=chair(1255,985,.9)+E.stool(589,974,.7)+mat(740,859,377,125)
 bg+=alna(1804,855,.62)+hurricane(1755,777,.65)
 # Permanent photo and shelf stay exactly fixed across all veranda variants.
 if post:
  bg+=r(1588,302,126,509,'#c6b687',0,'none')+shelf(1597,512,107)+steelpot(1654,504,.55)+r(1592,696,122,20,'#687e73',1)+r(1604,715,110,96,'#896844',0)
 if dusk:bg=nightify(bg)
 bg+=named('P03-anwar-portrait',E.photo(1118,288,176,222))+hero_shelf(1088,571,290,True,post)
 bg+=tea_table(950,1004) if not wedding else chair(775,988,.9)+chair(1112,988,.9)
 if wedding:
  bg+=p('M156 260Q947 399 1780 260','none','#8f7445',4)
  for j in range(37):
   xx=161+j*44.6;yy=260+120*math.sin(math.pi*j/36)
   bg+=flower(xx,yy,.55,'#e8a544')
 if dusk:bg+=hurricane(1026,818,.8)
 return {'background':bg,'midground':'','foreground':p('M0 1038L157 950V1080H0Z','#805e3c','none')}

def kitchen(close=False):
 bg=room('#f0d2a3','#bca379')
 # Continuous L counter and return establish actual domestic depth.
 bg+=r(156,438,1628,320,'#c1d4cb',0,'none')
 for yy in range(442,741,55):bg+=l(157,yy,1783,yy,'#96b3a7',2)
 for xx in range(161,1780,94):bg+=l(xx,440,xx,754,'#9bb6a8',2)
 bg+=r(154,430,1633,15,'#3f827f',0,'none')
 bg+=window(1351,245,306,300,False,True)+vent(1097,189,169,85)
 bg+=r(180,214,349,197,'#886445',5)
 for xx in [194,360]:
  bg+=r(xx,226,153,165,'#a97e4b',3)+r(xx+18,246,114,125,'none',2,'#6e5437',2)+l(xx+130,291,xx+130,322,'#d9c18a',5)
 bg+=shelf(624,303,373)+(named('P01-cracked-memory-cup',E.cup(724,292,.88,crack=True)) if not close else '')
 # Metal dish rack with plates, bowls, tumblers: no extra hero-looking cups.
 bg+=r(1014,301,242,255,'none',3,'#78978e',6)
 for yy in [393,475,548]:bg+=r(1004,yy,262,12,'#91aaa0',2)
 for xx in [1040,1081,1122,1163,1204]:bg+=e(xx,355,13,34,'#e4e4ca')
 for xx in [1048,1128,1208]:bg+=bowl(xx,454,.68)
 for xx in [1040,1104,1168,1224]:bg+=r(xx,502,26,43,'#c4d1bd',3)
 bg+=r(180,552,344,410,'#9aaeb0',13)+r(193,568,317,132,'#b7c7c0',9)+l(186,711,516,711,'#6f8b86',4)+l(479,604,479,659,I,6)+l(479,753,479,844,I,6)
 for xx,yy in [(214,585),(260,585)]:bg+=flower(xx,yy,.7,'#ce9270')
 bg+=r(580,655,1195,186,'#926e43',4)+poly([(578,631),(1744,631),(1786,657),(580,657)],'#5c7976')
 # Lower shelves with stacked vessels and a cloth door, not showroom cabinets.
 bg+=r(601,684,208,130,'#5b6047',2)+steelpot(647,789,.7)+steelpot(749,791,.66)
 bg+=cloth(830,679,136,153,'#bf6749')+cloth(977,679,135,153,'#bf6749')
 bg+=r(1130,679,211,141,'#bb8b4f',2)+r(1358,679,392,141,'#b78b53',2)
 for xx in [1142,1470]:bg+=l(xx+80,709,xx+80,745,'#ead0a0',5)
 # Sink / water filter separated from cooking area.
 bg+=e(1247,641,91,16,'#b2c1b5')+e(1247,640,68,9,'#577e78')+p('M1281 623V576Q1281 543 1250 543Q1214 543 1214 570','none','#8aa8a0',8)
 bg+=r(579,440,123,161,'#c4d5c5',9)+r(592,451,97,69,'#86b3b5',5)+l(640,597,640,617,I,5)
 bg+=r(1415,600,237,32,'#62716a',5)
 for xx in [1467,1593]:bg+=e(xx,595,28,9,'#293f3c')+e(xx,595,14,4,'#a2b3a3')
 bg+=steelpot(1586,590,.8)+named('service-kettle',E.kettle(1455,578,.7))
 # Bangla labelled spice shelf, hanging ladles, working counter food/prep clusters.
 bg+=shelf(176,458,363)
 for j,t in enumerate(['হলুদ','মরিচ','লবণ']):bg+=jar(224+j*113,451,.75,['#d6a036','#ba583b','#dfd9ba'][j])+text(t,224+j*113,430,13,I,True)
 bg+=l(778,420,944,420,'#7e704f',5)
 for j in range(4):
  xx=798+j*43;bg+=l(xx,422,xx,491,'#8eaaa3',5)+e(xx,509,12,21,'#bdcbc1')
 bg+=r(1167,613,47,16,'#c7a164',2)+bowl(1158,600,.55)
 bg+=bucket(1754,943,.82)+r(1497,904,129,88,'#b39b63',4)
 for j in range(3):bg+=e(1521+j*35,909,20,13,'#af7050')
 bg+=cloth(1628,817,105,115,'#b65542')+mat(1020,875,276,92)
 fg=''
 if close:
  fg=r(0,950,1920,130,'#926b45',0,'none')+poly([(0,915),(1920,915),(1920,955),(0,955)],'#608a84')+named('P01-cracked-memory-cup',E.cup(1178,916,2.15,crack=True))+bowl(1580,913,1.25)
 return {'background':bg,'midground':'','foreground':fg}

def childhood():
 bg=room('#d9bb83','#b28c5a',True)+window(251,305,285,300,True)+door(1484,273,236,539)
 bg+=vent(630,189,230,73)+vent(1100,189,235,73)+calendar(1004,302)
 bg+=r(177,686,399,154,'#725132',7)+r(165,671,423,25,'#ae7b43',4)+quilt(180,692,386,64,'#aa5460')
 bg+=trunk(185,897,271,119)+alna(1778,860,.72)+shelf(1090,377,283)
 for xx in [1132,1214,1302]:bg+=steelpot(xx,368,.55)
 bg+=woven(646,272,188,133)+mat(600,859,675,155)
 bg+=p('M160 154H1755','none','#b29561',3)+hurricane(962,277,.65)
 bg+=r(152,827,216,39,'#b68a50',3)
 # Child objects remain at edge; clear middle is for the three-person memory scene.
 bg+=r(512,907,69,48,'#9c563c',5)+e(512,957,10,10,'#63583e')+e(579,957,10,10,'#63583e')+p('M534 923Q560 891 571 920','none','#d5ad68',3)
 return {'background':bg,'midground':'','foreground':''}

def grocery(sold=False):
 bg=r(0,0,1920,1080,'#b9d5ce',0,'none')+r(0,840,1920,240,'#b99160',0,'none')
 bg+=poly([(167,228),(1566,228),(1660,332),(123,332)],'#819596')
 for xx in range(184,1560,57):bg+=l(xx,238,xx+36,324,'#bdc6b0',3)
 bg+=r(213,332,1365,543,'#b0905c',0)+r(325,355,1110,503,'#424c37',0)
 # Painted folded shutters, bamboo roof joists, electrical meter / hand lettering.
 for x in [225,1440]:
  bg+=r(x,354,87,504,'#3d8781',2)
  for xx in range(x+8,x+85,16):bg+=l(xx,361,xx,853,'#22605c',3)
 bg+=r(278,149,1227,119,'#a53e32',4)+r(290,161,1203,95,'none',1,'#d9b266',3)+text('আনোয়ার মুদি দোকান',894,225,54,'#f5dfad',True)
 bg+=r(1585,391,95,131,'#c3b38a',7)+e(1632,431,26,26,'#a3b3a0')+p('M1633 393V304H1376','none',I,3)
 bg+=text('চাল · ডাল · তেল · মসলা',897,301,23,'#eee0b5',True)
 for yy in [477,621,765]:bg+=r(341,yy,1077,19,'#9d743d',3)+r(341,yy+19,1077,9,'#5e492f',0,'none')
 if not sold:
  # Asymmetry: oil bottles, jars, paper cartons and stacked soap, not repeated identical jars.
  for row,yy in enumerate([469,613,757]):
   for j in range(10):
    xx=385+j*103
    if j<3:
     bg+=r(xx,yy-87,39,84,'#c7a147',8)+r(xx+7,yy-107,25,25,'#b3bb93',3)+r(xx+3,yy-60,33,32,'#dfce91',2,'none')
    elif j<7:bg+=jar(xx+10,yy,.87,['#c88536','#cd9c40','#99754b','#ae4f35'][j%4])
    else:
     bg+=r(xx-22,yy-77,58,76,['#b9573c','#3d8890','#c4a34c'][j%3],3)+r(xx-13,yy-57,40,24,'#efdbab',0,'none')
  for xx in [355,414,473,1220,1279,1338,1397]:
   bg+=l(xx,343,xx,614,'#c2a26b',2)
   for j in range(4):
    yy=349+j*59;col=['#b65239','#cf9e36','#3e8d83','#dfbd6d'][(j+xx)%4]
    bg+=p(f'M{xx-19} {yy}h40l-3 47h-33Z',col)+r(xx-10,yy+12,21,19,'#ead7a5',2,'none')
  bg+=sack(123,952,.97)+sack(267,998,.8)+sack(1555,951,.93)+sack(1718,984,.75,'#bcba7c')
 else:
  bg+=r(323,341,1115,134,'#6d8a83',0)
  for yy in range(350,475,17):bg+=l(329,yy,1430,yy,'#42685e',3)
  bg+=r(383,663,186,92,'#bc9b61',4)+r(1156,701,170,55,'#ad8b56',3)
 bg+=l(184,330,184,845,'#74543a',10)+l(1516,330,1516,846,'#74543a',10)
 bg+=r(0,269,101,349,'#d0b277',0)+text('নিত্যপণ্য',48,325,22,I,True)
 # Chalk credit board and packaging are readable local functions, not copied brands.
 bg+=r(26,428,132,201,'#385b4a',4)+text('বাকি খাতা',92,463,18,'#ede0b5',True)
 for j in range(4):bg+=l(42,492+j*30,136,492+j*30,'#b7c0a1',2)
 fg=r(315,841,1116,195,'#8f6239',5)+poly([(294,802),(1437,802),(1473,841),(315,841)],'#c3a06b')
 for xx in [343,720,1098]:fg+=r(xx,867,294,132,'none',3,'#65482c',3)
 if not sold:
  fg+=taka_scale(525,797,.9)+r(1168,784,129,18,'#d8c99a',3)+r(1178,764,116,18,'#ac5940',3)+l(1208,770,1270,770,'#e4c889',2)
  fg+=jar(1355,801,.9,'#c99542')
 return {'background':bg,'midground':'','foreground':fg}

def hospital():
 bg=room('#e2dcc1','#a9b5aa')
 bg+=poly([(1321,122),(1785,286),(1785,812),(1321,1017)],'#c3d2c2')
 bg+=r(155,596,1166,216,'#719a89',0,'none')+l(155,596,1320,596,'#557f72',5)
 for yy in [650,703,756]:bg+=l(155,yy,1320,yy,'#88aa98',2)
 bg+=window(235,281,260,260,False,True)+r(695,270,280,543,'#497d72',4)+r(715,289,240,170,'#b4c8b5',3)
 bg+=r(714,477,243,46,'#e2dbb9',2)+text('চিকিৎসা কক্ষ',834,511,25,I,True)+r(755,223,159,36,'#325d73',2)+text('কক্ষ ০২',834,250,23,'#efdfb5',True)
 bg+=l(931,583,931,638,'#dad5b4',6)+vent(1000,201,205,66)
 bg+=r(1050,312,170,243,'#8e6c42',4)+r(1061,324,148,218,'#e8dfbb',0)
 bg+=text('নোটিশ',1134,352,23,RED,True)
 for yy in range(377,520,28):bg+=l(1076,yy,1195,yy,'#9f9b7b',2)
 bg+=r(154,129,1645,24,'#9ea894',0)+r(660,143,440,24,'#eee6c8',7)+fan(530,219,.55,True)
 bg+=r(282,709,321,83,'#537e6b',5)+r(264,793,355,27,'#70927b',5)+l(285,820,285,924,I,9)+l(594,820,594,924,I,9)
 bg+=r(1120,636,161,96,'#d2d8b7',3)+text('নীরবতা',1200,676,23,'#8b4437',True)+text('বজায় রাখুন',1200,706,20,I,True)
 # Receding repeated openings and beams create corridor depth.
 for xx,yy,ww,hh in [(1380,356,109,401),(1554,411,87,323),(1690,455,64,268)]:
  bg+=r(xx,yy,ww,hh,'#628575',2)+r(xx+10,yy+15,ww-20,82,'#a6bdae',2)+r(xx-5,yy-38,ww+10,24,'#365f74',2)
 bg+=l(1360,788,1756,752,'#597c6c',6)+bucket(1723,919,.73,'#4d8b75')
 bg+=r(1370,179,310,54,'#315a75',3)+text('বহির্বিভাগ',1502,217,28,'#f3e4ba',True)+p('M1618 205h39m-12-12 12 12-12 12','none','#f3e4ba',4)
 bg+=r(1610,846,98,88,'#b4b79b',4)+text('পানি',1659,878,19,I,True)+r(1628,881,65,15,'#879d89',3)
 return {'background':bg,'midground':'','foreground':''}

def living(night=False,ownphoto=False):
 bg=room('#e5c8b8','#bca17a')+window(240,280,319,323,True,True)+door(1507,270,215,542)
 bg+=r(154,160,1631,25,'#c1a375',1)+fan(1000,192,.7)+calendar(1301,308)
 bg+=E.wallclock(1210,286)+switch(1420,444)
 # Proper wood-framed sofa with textile cover and embroidered cushions.
 bg+=r(185,671,412,193,'#754b30',15)+r(172,744,438,112,'#6c4630',12)+r(195,710,389,110,'#a94c49',12)
 for xx in [216,399]:
  bg+=r(xx,711,155,98,'#bb6b59',10)+flower(xx+77,753,1.1,'#e6ac70')
 bg+=r(163,750,35,135,'#6c4630',7)+r(582,750,35,135,'#6c4630',7)+l(199,869,199,930,I,9)+l(581,869,581,930,I,9)
 bg+=cloth(302,681,109,139,'#d6ba7e',False)
 # Glass-front display cabinet sits beyond the doorway, not across its opening.
 bg+='<g transform="translate(140 0)">'
 bg+=r(1600,426,154,386,'#875c3c',5)+r(1612,445,130,262,'#6a8c82',3)
 for yy in [532,622,710]:bg+=r(1613,yy,129,10,'#b38851',2)
 for yy in [512,601,687]:
  for xx in [1640,1706]:bg+=bowl(xx,yy,.45)
 bg+=r(1612,724,130,66,'#a37746',2)+l(1677,727,1677,786,I,3)
 bg+='</g>'
 bg+=r(1326,678,137,141,'#8b663e',6)+cloth(1315,666,162,70,'#d8c498',False)+r(1351,571,87,93,'#526a61',5)
 bg+=e(1394,603,25,25,'#8ca48f')+l(1393,647,1393,662,I,4)
 bg+=mat(227,909,325,122)+E.table(360,1050,370,119,'#96633c')+r(217,915,159,17,'#d2b576',2)+r(238,896,145,17,'#a65e42',2)
 bg+=named('service-cup',E.cup(478,933,.65))+r(624,879,101,119,'#bd8c3e',10)+p('M640 883V864Q673 839 709 864V883','none',I,6)
 # Book/homework cluster tucked away from the face/action area.
 bg+=shelf(657,345,359)
 for j in range(8):bg+=r(677+j*36,278+(j%3)*8,25,64-(j%3)*8,['#9d4940','#4d7e85','#bd9a49'][j%3],2)+l(684+j*36,301,694+j*36,301,'#e1c68b',2)
 bg+=pot(1799,930,.8)
 if ownphoto:bg+=named('Mitu-separate-family-photo',E.photo(1004,298,158,204,True))
 else:bg+=r(1020,342,145,112,'#a67642',4)+river_picture(1032,354,121,88)
 if night:bg=nightify(bg)
 return {'background':bg,'midground':'','foreground':''}

def dhaka():
 bg=room('#a9c7bd','#a19e81')+window(1238,263,339,263,False,True)
 # Restricted rental-room storage, not a generic minimalist home office.
 bg+=r(186,273,256,548,'#687e6d',4)
 for yy in [409,550,693,802]:bg+=r(181,yy,267,17,'#9ca78a',3)
 for j in range(6):bg+=r(203+j*33,318,25,83,['#ab6b43','#537e8a','#b59a52'][j%3],2)
 bg+=trunk(203,576,215,103)+steelpot(234,541,.55)+steelpot(359,541,.55)
 bg+=r(201,710,216,84,'#b49865',4)+text('ফাইল',309,758,24,I,True)
 bg+=l(490,284,1158,254,'#746c4d',3)+cloth(527,282,103,154,'#496e85')+cloth(678,275,119,127,'#b85a47')
 bg+=p('M878 288Q906 238 934 288L966 319H845Z','none',I,4)+r(834,312,141,96,'#d4bc8b',7)
 bg+=calendar(1025,327)+fan(1698,290,.55,True)+switch(1165,535)
 bg+=r(535,650,482,27,'#a5804b',4)+l(559,677,559,922,I,9)+l(991,677,991,922,I,9)
 bg+=r(657,524,197,116,'#4e6260',5)+r(670,536,171,91,'#a2c0b2',3)+poly([(642,640),(867,640),(892,654),(625,654)],'#738c7b')
 bg+=r(897,603,51,43,'#c0a26a',3)+l(914,599,918,554,I,3)+r(567,626,67,16,'#c5b27a',2)
 bg+=l(731,678,731,736,'#6e755c',2)+p('M731 736Q812 767 836 728','none','#6e755c',2)+r(813,714,68,17,'#d2cab1',3)
 bg+=r(1273,680,446,150,'#72583a',6)+r(1244,662,489,28,'#ae986a',6)+quilt(1259,691,454,86,'#8d5263')+r(1580,611,133,50,'#e4d2a5',14)
 bg+=l(1270,833,1270,930,I,9)+l(1698,833,1698,930,I,9)+alna(1797,867,.65)
 bg+=bucket(1691,1019,.7)+r(1301,906,163,93,'#5e796b',10)+r(1333,895,99,18,'none',5)+mat(603,941,286,91)
 bg+=r(160,166,1610,26,'#7d9a8a',0)+vent(507,182,233,64)
 return {'background':bg,'midground':'','foreground':''}

def lane():
 bg=r(0,0,1920,1080,'#c9a168',0,'none')+r(0,0,1920,813,'#8acbdc',0,'none')+p('M0 278Q240 195 440 298Q730 200 1000 286Q1400 185 1920 260V813H0Z','#8aaa65','none')
 bg+=p('M600 770L1000 663L1380 770V890H600Z','#a5a96c','none')
 bg+=r(910,653,283,155,'#c5b27d',2)+poly([(882,656),(1216,656),(1166,603),(944,603)],'#75958f')+r(1085,698,54,110,'#507d66',2)+r(946,687,80,60,'#4b7663',2)
 bg+=palm(1292,668,.85)+tree(1415,817,.76,'#568044')+banana(594,816,.9)+banana(1710,793,1.4)
 bg+=poly([(0,502),(668,668),(725,833),(0,1018)],'#bfc0a6')+poly([(1920,440),(1325,641),(1325,835),(1920,1013)],'#adb8a5')
 for xx in range(20,650,37):bg+=l(xx,510+xx*.24,xx,964-xx*.19,'#8e9d8c',2)
 for xx in range(1360,1920,35):bg+=l(xx,628-(xx-1360)*.31,xx,850+(xx-1360)*.25,'#829785',2)
 bg+=poly([(0,448),(674,616),(705,672),(0,507)],'#697e81')+poly([(1920,385),(1302,594),(1276,650),(1920,449)],'#7b9292')
 for xx in range(15,650,55):bg+=l(xx,456+xx*.24,xx+20,502+xx*.24,'#aebdad',2)
 bg+=p('M724 814L1327 814L1920 1080H0Z','#c9a168','none')+p('M995 819L1152 819L1380 1080H608Z','#d7b67c','none')
 bg+=fence(15,1053,520,186)+fence(1456,1034,464,195)
 bg+=r(231,670,170,256,'#327b72',2)+r(246,685,138,224,'none',2,'#245d53',4)+l(312,688,312,904,I,3)
 bg+=poly([(1522,674),(1693,619),(1693,945),(1522,903)],'#975f37')
 for xx in range(1540,1690,30):bg+=l(xx,681-(xx-1540)*.3,xx,906+(xx-1540)*.18,'#704b2e',3)
 bg+=l(1742,177,1742,853,'#756547',11)+p('M0 230Q1031 507 1743 239Q1851 264 1920 244','none','#535c4a',3)+r(1722,270,43,65,'#b8ad7d',3)
 bg+=p('M65 303Q350 319 658 427','none',I,3)+cloth(20,304,90,112,'#a74c3f')+cloth(132,319,95,134,'#43848a')
 bg+=pot(109,993,.85)+pump(1825,1000,.62)+bucket(1742,1049,.55)+p('M1378 1012Q1533 975 1630 1031L1518 1061Z','#86aca1','none')
 fg=leaf(0,310,-45,2.9,'#345f39')+leaf(1920,241,65,2.8,'#345f39')
 return {'background':bg,'midground':'','foreground':fg}

def sewing():
 bg=room('#ced0a0','#ad8c62',True)+window(253,315,286,300,True)+door(1494,272,226,540)
 bg+=vent(621,186,215,62)+calendar(884,299)+switch(1417,458)
 bg+=r(181,719,387,123,'#885f3d',6)+r(170,701,409,24,'#b78a51',4)+quilt(192,679,242,31,'#9c5264')+quilt(202,649,224,29,'#4a7c7f')
 bg+=trunk(171,913,276,117)+mat(971,874,467,140)
 # Sewing supplies belong around the machine, leaving the two-shot lane open.
 bg+=shelf(1000,293,355)
 for j in range(9):
  xx=1021+j*38;bg+=r(xx,253-(j%2)*9,23,38+(j%2)*9,['#b95643','#c69e49','#567e7f'][j%3],3)+r(xx-3,248-(j%2)*9,29,8,'#c5ad74',2)
 bg+=l(1370,329,1370,575,'#886a43',4)
 for j in range(3):bg+=cloth(1304,346+j*75,111,60,['#446f89','#bc664d','#d1a453'][j])
 bg+=E.table(1182,970,540,270,'#996535')
 bg+=r(1005,665,345,28,'#293e36',7)+p('M1040 659V577Q1040 544 1081 544H1222Q1263 544 1263 584V659H1219V606H1100V659Z','#30483e')
 bg+=e(1274,580,47,47,'#324b3f')+e(1274,580,31,31,'#b9b78d')
 for a in range(0,360,60):bg+=l(1274,580,1274+31*math.cos(a*math.pi/180),580+31*math.sin(a*math.pi/180),I,3)
 bg+=e(1274,580,10,10,'#617b63')+l(1062,611,1062,666,'#d5ceb4',4)+r(1048,662,42,6,'#bec4ae',2)+r(1195,523,18,23,'#a68d63',3)
 bg+=p('M1068 575Q1130 560 1204 575','none','#c2a25b',3)+flower(1131,581,.45,'#c5a35b')
 bg+=p('M1047 683Q1022 739 1065 797L1165 786L1160 690Z','#4c9b9c')+l(1063,699,1075,777,'#91c3af',3)
 bg+=poly([(1085,851),(1262,851),(1288,911),(1061,911)],'#405e4b')+l(1125,838,1125,910,I,4)+l(1200,838,1200,910,I,4)
 bg+=E.stool(1370,1000,.82)+r(940,676,57,14,'#d3b065',2)+e(964,664,13,7,'none',I,3)+e(982,660,13,7,'none',I,3)+l(974,656,1004,627,I,4)
 bg+=p('M1283 620Q1381 723 1265 878','none','#665b3c',4)+p('M1032 702L1017 950H1345L1323 704','none','#4a5d48',7)
 bg+=r(662,301,149,179,'#e5d7ac',2)+text('মাপ',736,330,20,I,True)+p('M695 356L713 344L729 355L744 344L766 359L752 382L745 376V446H709V376L701 382Z','none','#9e7650',3)
 bg+=p('M1229 699Q1262 776 1291 721','none','#e0b74e',9)
 for yy in [714,728,742]:bg+=l(1240,yy,1249,yy,I,2)
 bg+=alna(1780,885,.7)+bucket(1649,1000,.6,'#9b7951')
 return {'background':bg,'midground':'','foreground':''}

def photo_room(state='return'):
 final=state=='final';ann=state=='anniversary'
 bg=room('#d9bb83','#a9784c',True)+window(258,304,286,300,True)+door(1514,272,220,540)
 bg+=vent(624,186,246,64)+vent(1156,186,221,64)+switch(1430,447)
 bg+=r(178,695,394,147,'#845d3a',6)+r(165,677,420,24,'#b1854b',4)+quilt(181,709,386,62,'#a45b65')
 bg+=trunk(182,892,259,116)+woven(653,296,185,120)+alna(1800,871,.67)
 bg+=shelf(870,284,214)+bowl(921,277,.6)+bowl(1004,277,.6)+hurricane(1751,780,.62)
 bg+=r(1115,752,339,72,'#92693e',5)+r(1100,733,369,22,'#bc9357',3)+l(1133,824,1133,913,I,9)+l(1433,824,1433,913,I,9)
 bg+=mat(735,869,405,130)+E.stool(560,969,.95)+chair(966,971,.93)
 bg+=named('P03-anwar-portrait',E.photo(1185,313,206,265,final,ann))+hero_shelf(1118,641,355,True,not final)
 if ann:bg+=r(1135,709,130,23,'#d0bf91',5)+e(1338,715,50,15,'#d5c49a')
 if final:bg+=named('final-tea-table',E.table(1370,1054,346,135,'#a27645')+named('P05-new-blue-cup',E.cup(1290,916,.85,blue=True))+E.kettle(1442,917,.75))
 return {'background':bg,'midground':'','foreground':''}

def river_picture(x,y,w,h):
 # Original tiny river/boat study, not copied reference imagery.
 s=r(x,y,w,h,'#9fcbd2',0,'none')+p(f'M{x} {y+h*.39}Q{x+w*.3} {y+h*.27} {x+w} {y+h*.4}V{y+h}H{x}Z','#4f8c83','none')
 s+=p(f'M{x} {y+h*.68}Q{x+w*.4} {y+h*.49} {x+w} {y+h*.75}V{y+h}H{x}Z','#98bbb0','none')
 s+=p(f'M{x+w*.18} {y+h*.56}Q{x+w*.48} {y+h*.83} {x+w*.78} {y+h*.54}L{x+w*.69} {y+h*.8}H{x+w*.32}Z','#775838')
 s+=p(f'M{x+w*.43} {y+h*.59}V{y+h*.17}L{x+w*.69} {y+h*.53}Z','#edc879')
 return s

def shopfront(x,y,w,h,kind='stationery',scale=1):
 s=r(0,0,w,h,'#b78d53',0)+r(18,98,w-36,h-110,'#3e6254',0)+r(12,8,w-24,74,'#a74533' if kind=='stationery' else '#335d7a',3)
 s+=text('করিম স্টেশনারি' if kind=='stationery' else 'ছবি বাঁধাই',w/2,58,34,'#f0d7a2',True)
 s+=poly([(-18,90),(w+18,90),(w+58,157),(-44,157)],'#547d75' if kind=='stationery' else '#9f6943')
 for xx in range(-22,int(w+23),45):s+=l(xx,100,xx+22,151,'#b1b48b',3)
 for yy in [249,361,460]:
  s+=r(35,yy,w-70,12,'#ad864a',2)
  for j in range(7):
   xx=46+j*(w-100)/7
   if kind=='stationery':
    s+=r(xx,yy-70,36,68,['#ac523d','#c0a049','#4e8991'][j%3],2)+r(xx+6,yy-57,24,26,'#e6d6a5',1,'none')
   else:
    if j%2==0:s+=r(xx,yy-77,62,69,'#ba9d58',2)+r(xx+9,yy-68,44,51,'#8fa28b',1)
 if kind=='stationery':
  for j in range(5):
   s+=r(48,301+j*13,131,12,['#d5c29b','#a0533d','#4d8081'][j%3],1)+l(59,307+j*13,158,307+j*13,'#e2d4ae',2)
  for xx in [424,485,546]:
   s+=r(xx,318,42,44,'#d6b25a',4)
   for dx in [8,20,32]:s+=l(xx+dx,318,xx+dx-5,277,['#be5741','#4c7e87','#b89945'][dx%3],5)
 s+=r(22,h-80,w-44,69,'#855936',3)
 if kind=='stationery':s+=text('ফটোকপি · খাতা · কলম',w/2,h-39,23,'#e8d0a0',True)
 for xx in [0,w-19]:
  s+=r(xx,155,19,h-156,'#276f6b',0)
 return g(s,x,y,scale)
def market():
 bg=r(0,0,1920,1080,'#9eced5',0,'none')+r(0,725,1920,355,'#bb9561',0,'none')
 # Vanishing lane lined by small successive stalls; central opening isn't empty grass.
 bg+=poly([(650,500),(918,540),(915,814),(650,929)],'#c1ae7c')+poly([(1274,500),(1024,540),(1027,814),(1274,929)],'#ad9b6f')
 for x,y,w,h in [(691,530,88,260),(798,553,64,230),(1194,536,60,239),(1095,554,64,219)]:
  bg+=r(x,y,w,h,'#5c7762',0)+r(x,y,w,33,'#a35138',2)+r(x+7,y+48,w-14,13,'#baa86d',1)
 bg+=r(903,619,135,206,'#b49964',0,'none')+r(915,654,109,152,'#556d51',1)+poly([(893,639),(1039,639),(1027,610),(902,610)],'#707d6d')
 bg+=palm(990,621,.65)+p('M913 814H1028L1575 1080H310Z','#d5b57e','none')
 bg+=shopfront(0,264,636,581,'stationery')+shopfront(1323,264,597,581,'frame')
 # Practical stock spills along the sides while protagonists keep a clear foreground lane.
 for j in range(4):bg+=r(85+j*95,643,65,113,['#b65a42','#487c8a','#c0a64f','#68864f'][j],3)+p(f'M{96+j*95} 642v-18q20-20 42 0v18','none',I,3)
 bg+=r(49,894,234,122,'#b1a16b',5)
 for yy in [920,964]:
  for xx in range(68,273,29):bg+=r(xx,yy,16,22,'#666f46',0,'none')
 bg+=sack(363,981,.75)+r(1500,918,196,102,'#997746',4)
 for xx in range(1520,1680,42):bg+=e(xx,918,23,23,'#749043')
 bg+=l(644,183,644,900,'#74633f',10)+l(1307,159,1307,898,'#74633f',10)+p('M0 158Q700 351 1304 205Q1628 237 1920 153','none','#565e46',4)
 bg+=p('M0 205Q811 444 1920 220','none','#6e7552',3)
 for xx,yy in [(275,272),(747,354),(1216,334),(1685,278)]:bg+=l(xx,yy-35,xx,yy,'#5b6045',3)+e(xx,yy+9,10,14,'#efdfac')
 bg+=r(1146,366,122,48,'#d2b780',2)+text('চা',1207,400,28,I,True)
 fg=poly([(0,1080),(0,1007),(296,1029),(340,1080)],'#82633f','none')+leaf(1910,1080,65,1.7,'#41643b')
 return {'background':bg,'midground':'','foreground':fg}

def frameshop():
 bg=room('#c2ac7c','#9d845a',True)+door(1530,270,202,542)
 bg+=r(186,162,1166,78,'#3b635f',3)+text('ছবি বাঁধাই ও ফ্রেম',772,216,43,'#f0deb4',True)
 # Moulding samples, nested empty frames and working materials identify an actual workshop.
 for j,(xx,yy,ww,hh) in enumerate([(201,284,164,225),(397,285,209,158),(647,284,172,221),(855,282,227,163)]):
  bg+=r(xx,yy,ww,hh,['#ac8847','#654b34','#ad7043'][j%3],2)+r(xx+13,yy+13,ww-26,hh-26,'#d3c5a0',1)+r(xx+21,yy+21,ww-42,hh-42,'none',1,'#b79a62',2)
 bg+=river_picture(222,305,122,183)+river_picture(676,313,114,163)
 for j in range(5):
  xx=1159+j*38
  for yy in [330,395,460]:bg+=p(f'M{xx} {yy+24}l25-24 25 24','none',['#b59550','#4b5845','#9d5939'][j%3],8)
 bg+=shelf(184,565,1171)
 for j in range(8):bg+=l(225+j*39,560,225+j*39,495+(j%2)*23,['#b18a46','#926239','#536449'][j%3],10)
 bg+=r(194,723,391,130,'#84623e',4)+poly([(177,699),(572,699),(596,723),(194,723)],'#c8ad75')
 bg+=named('new-frame-sample-portrait',E.photo(287,534,121,165,True))+r(439,673,62,22,'#d1c298',3)+l(457,669,517,643,I,5)
 bg+=trunk(174,904,220,111)
 # Glass panes stored in a rack; cutting table and right-angle tools occupy the return wall.
 for j in range(4):bg+=poly([(1608+j*24,902),(1625+j*24,595),(1711+j*24,569),(1701+j*24,905)],'#8fae9d',I,3)
 bg+=l(1584,912,1795,912,'#806444',8)+r(1644,321,90,156,'#8f6a43',4)+r(1663,336,52,115,'#bcaf83',2)
 bg+=calendar(1382,316)+fan(1406,216,.42,True)
 bg+=mat(470,930,240,101)+r(434,917,163,28,'#bd9b60',3)
 return {'background':bg,'midground':'','foreground':''}

def sleeping():
 bg=room('#e7c795','#a58b6d')+window(255,292,285,280,True,True)+door(680,267,218,545)
 bg+=r(164,171,1614,25,'#b1956b',0)+fan(1151,195,.64)+r(1000,698,57,130,'#966f45',5)
 bg+=r(1630,494,149,303,'#78553a',7)+r(1075,742,705,105,'#956b44',6)+r(1084,699,683,58,'#d6be92',14)+r(1582,675,160,54,'#e1cc9f',17)
 bg+=l(1105,848,1105,947,I,10)+l(1745,848,1745,947,I,10)
 # Tied-back mosquito net: no mesh/no opacity/no veil over the child's face.
 bg+=l(1106,175,1106,236,'#8f947b',3)+l(1756,175,1756,236,'#8f947b',3)
 bg+=p('M1106 236Q1430 318 1756 236L1749 302Q1432 367 1117 300Z','#c4c5ac')+p('M1106 236Q1072 440 1104 692L1144 661Q1120 422 1136 293Z','#c4c5ac')
 bg+=p('M1756 236Q1791 435 1760 665L1728 648Q1753 416 1727 294Z','#c4c5ac')+l(1108,654,1141,647,'#ac9975',6)+l(1730,640,1765,646,'#ac9975',6)
 bg+=r(175,699,316,101,'#896142',5)+l(195,798,195,851,I,9)+l(469,798,469,851,I,9)
 bg+=trunk(178,865,289,128)+alna(1799,970,.61)+r(175,674,316,25,'#987349',3)+quilt(175,699,316,75,'#ad626b')+mat(177,999,325,69)
 bg+=shelf(1066,413,317)
 for j in range(5):bg+=r(1084+j*42,346,30,63,['#9b5a4d','#608a83','#bc9a50'][j%3],3)
 bg+=switch(930,464)+calendar(1443,342)
 bg=nightify(bg)
 # Locked sleeping Piu fixture from V1. Only her blanket is newly designed around it.
 source=E.mitu_sleeping_area()['fixed-character-fixture'];root=ET.fromstring(E.svg({'fixture':source}));sl=next(x for x in root.iter() if x.get('id')=='sleeping-piu-fixture');fixed=ET.tostring(sl,encoding='unicode')
 blanket=quilt(1092,704,483,108,'#665e79')
 bg+=blanket
 return {'background':bg,'midground':'','foreground':'','fixed-character-fixture':fixed+blanket}

BUILD={
 'E01':lambda:kitchen(), 'E02':lambda:kitchen(True),'E03':lambda:house(),'E04':lambda:veranda(),'E05':childhood,'E06':lambda:grocery(),'E07':lambda:grocery(True),'E08':lambda:house(gate=True),'E09':hospital,'E10':lambda:living(),'E11':lambda:living(True),'E12':dhaka,'E13':lambda:house(True,True),'E14':lambda:veranda(True),'E15':lane,'E16':sewing,'E17':lambda:veranda(wedding=True),'E18':lambda:living(ownphoto=True),'E19':lambda:photo_room('return'),'E20':lambda:photo_room('anniversary'),'E21':market,'E22':frameshop,'E23':lambda:veranda(True,post=True),'E24':lambda:photo_room('final'),'E25':lambda:house(night=True),'E26':sleeping,'E27':lambda:veranda(post=True)}
DETAILS={
'kitchen':'Steel dish rack, open working shelves, labelled spices, aluminium cookware, tiled backsplash, sink and stove zones; urban window view.',
'homestead':'Raised tin-and-timber home, deep veranda, corrugated infill, separate service wing, banana/mango/palm silhouettes, handpump, clothesline and vegetable trellis.',
'veranda':'Exposed roof framing, tin upper liner, ventilators, wood storage bench, kantha, steel trunk, alna, shitalpati and household wiring; fixed photo/cup anchors.',
'childhood-room':'Family-home memory: low quilted cot, steel trunk, hanging mat, crockery shelf, alna and a toy cart; no generic empty room.',
'grocery':'Folded painted shutters, mixed oil/jar/carton stock, vertical sachet chains, grain sacks, credit board, balance scale and ledger; same shop after closure.',
'gate':'Same redesigned homestead; full decorated cycle-rickshaw canopy, spokes and painted panel, alongside the household water corner.',
'hospital':'District-hospital corridor with Bengali room/direction/quiet signs, noticeboard, high ventilation, wall fan, painted dado and repeated receding doors.',
'living':'Modest urban household: wood-frame covered sofa, patterned cushions, showcase with dishes, radio, homework books, bag, local calendar and neighbouring buildings.',
'dhaka-room':'Compact rented room with multipurpose rack, hanging laundry, file box, work laptop/cables, narrow cot, packed bag and clothes stand; dense city view.',
'village-lane':'Receding corrugated compounds, bamboo fences, painted gates, palms and banana, electric pole/wires, washing line and water corner; a walkable earth lane.',
'sewing-room':'Manual treadle machine with wheel/needle/ornament, scissors, thread shelf, folded cloth, alna, trunk and cutting/sewing work surfaces.',
'photo-room':'Amena household materials and storage language; kantha-covered bench, steel trunk, woven wall mat and alna; portrait and hero shelf remain the story focus.',
'bazaar':'Stationery left / framing right retained; deep lane of smaller stalls, awnings/wiring, stocked shelves, backpacks, crates and hand-lettered service signs.',
'frame-shop':'Nested frame stock, corner-moulding sample rack, frame strips, cutting tools, stored glass, order calendar and a new-frame sample on workbench.',
'mitu-sleeping-area':'Wood cot, patterned kantha, tied-back mosquito net, trunk, book shelf, clothes stand and fan; Piu face and original sleeper artwork unchanged.'}
