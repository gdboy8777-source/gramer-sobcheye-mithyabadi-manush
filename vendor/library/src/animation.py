"""Reusable V4 spline rig, expression timing, prop-contact helpers and six acting examples.
Import from scripts or add src to PYTHONPATH. No film input files required.
"""
from models import *
import re
# Add blink and live gaze to the concrete audited expression code, retaining its other geometry.
import audited_face_v4
face_src=inspect.getsource(audited_face_v4.face)
face_src=face_src.replace("closed=e in ('joy','laugh','relief','sobbing')", "closed=e in ('joy','laugh','relief','sobbing') or c.get('blink',False)")
face_src=face_src.replace("# Skin-colour eyelid surround", "dx+=c.get('look',0);dy+=c.get('look_y',0)\n  # Skin-colour eyelid surround")
exec(face_src,globals())
import models as _models
_models.face=face
# Extract ONLY audited torso/garment contours, removing the original static limbs and footwear.
TORSOS={}
for n in ORDER:
 root=ET.fromstring('<g>'+BODIES[n,'front']+'</g>')
 if C[n].get('child'):root=root[0]
 fem=C[n]['lashes'];rolled=n=='mahbub'
 tail=2*(3+int(bool(fem))+int(rolled))
 if n in ('mitu','karim'):prefix=11
 elif n=='rakib':prefix=5
 elif n=='mahbub':prefix=9
 elif n in ('amena','shiuli','anwar'):prefix=10
 else:prefix=6
 TORSOS[n]=''.join(ET.tostring(e,encoding='unicode') for e in list(root)[prefix:-tail])
 assert TORSOS[n]

def clamp(a,lo=0,hi=1):return max(lo,min(hi,a))
def ease(a):a=clamp(a);return a*a*(3-2*a)
def ramp(t,a,b):return ease((t-a)/(b-a))
def mix(a,b,q):return a+(b-a)*q
def ptmix(a,b,q):return tuple(mix(x,y,q) for x,y in zip(a,b))
def pulse(t,a,b,c):return ramp(t,a,b)*(1-ramp(t,b,c))
def rot(p,ang,pivot):
 r=math.radians(ang);dx=p[0]-pivot[0];dy=p[1]-pivot[1]
 return pivot[0]+dx*math.cos(r)-dy*math.sin(r),pivot[1]+dx*math.sin(r)+dy*math.cos(r)
def quad(a,k,b,t):return ((1-t)**2*a[0]+2*(1-t)*t*k[0]+t*t*b[0],(1-t)**2*a[1]+2*(1-t)*t*k[1]+t*t*b[1])
def curvestroke(d,col,width):
 return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width+5}"/><path d="{d}" fill="none" stroke="{col}" stroke-width="{width}"/>'
REST=[((155,353),(166,437),'rest',0),((287,353),(276,437),'rest',0)]
POSES={
 'rest':REST,
 'open':[((137,365),(110,347),'open',-60),((306,363),(335,343),'open',60)],
 'wave':[((154,355),(166,437),'rest',0),((315,344),(333,245),'open',10)],
 'welcome':[((119,329),(105,259),'open',-25),((324,329),(338,259),'open',25)],
 'shrug':[((137,349),(126,316),'open',-65),((307,349),(316,316),'open',65)],
 'point':[((153,355),(166,431),'rest',0),((309,349),(330,285),'point',10)],
 'startle':[((144,352),(139,294),'open',-10),((302,352),(303,294),'open',10)],
 'cross':[((147,371),(249,352),'rest',10),((295,371),(193,354),'rest',-10)],
 'heart':[((150,358),(208,333),'open',-15),((291,362),(254,402),'rest',10)],
 'think':[((151,353),(166,433),'rest',0),((315,345),(309,247),'hold',-10)],
 'apology':[((153,361),(209,346),'open',-10),((288,361),(231,346),'open',10)],
}
def blendpose(a,b,q):
 return [(ptmix(x[0],y[0],q),ptmix(x[1],y[1],q),y[2] if q>.5 else x[2],mix(x[3],y[3],q)) for x,y in zip(a,b)]
def posekeys(t,keys):
 if t<=keys[0][0]:return deepcopy(POSES[keys[0][1]])
 for (ta,pa),(tb,pb) in zip(keys,keys[1:]):
  if t<=tb:return blendpose(POSES[pa],POSES[pb],ramp(t,ta,tb))
 return deepcopy(POSES[keys[-1][1]])
def expression(t,keys):
 return next((e for at,e in reversed(keys) if t>=at),keys[0][1])
def blink(t,offset=0,changes=()):
 times=[1.15+offset,3.9+offset,7.15+offset]
 times += [max(.05,x-.06) for x in changes if x>.4]
 return any(abs(t-x)<.066 for x in times)

def arm_svg(c,side,pose,child=False):
 k,w,kind,ang=pose;a=(166 if side==0 else 276,280)
 if child:
  # Match the audited child's shorter neutral reach before applying the body-space transform.
  if w[1]>400:w=(w[0],w[1]-17)
 ctrl=(2*k[0]-(a[0]+w[0])/2,2*k[1]-(a[1]+w[1])/2)
 cut=.84 if c['nm'] in ('মিতু','করিম','রাকিব') else (.52 if c['nm']=='মাহবুব' else .27)
 p=curvestroke(f'M{a[0]} {a[1]} Q{ctrl[0]} {ctrl[1]} {w[0]} {w[1]}',c['skin'],12)
 s1=quad(a,ctrl,w,cut);k1=ptmix(a,ctrl,cut)
 cl=('#48563e' if c['nm']=='আমেনা' else '#7f3f37') if c['nm'] in ('আমেনা','শিউলি') else c['cloth']
 p+=curvestroke(f'M{a[0]} {a[1]} Q{k1[0]} {k1[1]} {s1[0]} {s1[1]}',cl,17)
 tangent=(2*(1-cut)*(ctrl[0]-a[0])+2*cut*(w[0]-ctrl[0]),2*(1-cut)*(ctrl[1]-a[1])+2*cut*(w[1]-ctrl[1]))
 if c['nm']=='মাহবুব':
  angle=math.degrees(math.atan2(tangent[1],tangent[0]))
  p+=f'<g transform="translate({s1[0]} {s1[1]}) rotate({angle})">'+rr(-5,-11,11,22,3,'#c39d6e')+'</g>'
 if c['lashes']:
  bp=quad(a,ctrl,w,.95);p+=el(bp[0],bp[1],8,2,'#c9a65d')
 p+=hand(w[0],w[1],c,kind,ang)
 return p

def footcycle(n,t,rootfun,scale,walkrange):
 # Planted stance is computed in WORLD space, so root travel does not drag a planted foot.
 a,b=walkrange;period=.86;stance=.59
 if C[n].get("child"):scale*=.85
 feet=[]
 for j,base in enumerate((199,241)):
  tt=clamp(t,a,b);phase=(tt-a)/period+j*.5;k=math.floor(phase);q=phase-k
  start=a+(k-j*.5)*period
  def planted(st):return rootfun(st)+(base-220)*scale+22*scale
  if q<stance:
   wx=planted(start);lift=0
  else:
   u=(q-stance)/(1-stance);wx=mix(planted(start),planted(start+period),ease(u));lift=19*math.sin(math.pi*u)
  localx=(wx-rootfun(t))/scale+220
  feet.append((localx,561-lift))
 # Before/after locomotion, settle into the same grounded neutral stance.
 weight=ramp(t,a-.12,a+.18)*(1-ramp(t,b,b+.42))
 return [ptmix((base,561),f,weight) for base,f in zip((199,241),feet)]

def legs_svg(n,feet,bodydy=0,kneebend=0):
 global CURRENT
 c=C[n];CURRENT=c;_models.CURRENT=c;child=c.get('child');pants=n in ('mitu','karim','rakib','mahbub')
 col={'mitu':'#d9cfb9','karim':'#e5dcc5'}.get(n,c['leg']) if pants else c['skin']
 curves=[];p=''
 for j,(base,ft) in enumerate(zip((199,241),feet)):
  hip=(base,409+bodydy if pants else 414+bodydy)
  k=((hip[0]+ft[0])/2+(-1 if j==0 else 1)*(3+kneebend),489+bodydy*.45)
  ctrl=(2*k[0]-(hip[0]+ft[0])/2,2*k[1]-(hip[1]+ft[1]-7)/2)
  curves.append((hip,ctrl,ft))
 if pants:
  (lh,lc,lf),(rh,rc,rf)=curves;h=17;top=377+bodydy
  # One waist/crotch/two-leg contour: no separate shorts-like pelvis border.
  d=f'M169 {top} Q220 {top-7} 271 {top} L{rh[0]+h} {rh[1]} Q{rc[0]+h} {rc[1]} {rf[0]+h} {rf[1]-8} Q{rf[0]} {rf[1]+1} {rf[0]-h} {rf[1]-8} Q{rc[0]-h} {rc[1]} {rh[0]-h} {rh[1]+20} Q220 {rh[1]+7} {lh[0]+h} {lh[1]+20} Q{lc[0]+h} {lc[1]} {lf[0]+h} {lf[1]-8} Q{lf[0]} {lf[1]+1} {lf[0]-h} {lf[1]-8} Q{lc[0]-h} {lc[1]} {lh[0]-h} {lh[1]}Z'
  p+=path(d,col)
 else:
  for hip,ctrl,ft in curves:p+=curvestroke(f'M{hip[0]} {hip[1]} Q{ctrl[0]} {ctrl[1]} {ft[0]} {ft[1]-7}',col,11)
 for ft in feet:
  if n in ('mitu','karim'):p+=rr(ft[0]-16,ft[1]-18,32,12,4,col)
  p+=footwear(ft[0],ft[1],n in ('rakib','piu','mitu_child','rakib_child'),child)
 return p

def actor(n,t,x,ground=890,scale=1.32,poses=None,emotion='neutral',lean=0,nod=0,bodydy=0,feet=None,view='front',isblink=False,look=0,kneebend=0,rootlift=0,ident=''):
 c=dict(C[n],expression=emotion,blink=isblink,look=look);child=c.get('child');G=474.5 if child else 569
 if poses is None:poses=deepcopy(REST)
 # Dynamic limbs are drawn behind torso; palms/forearms then drawn on top so contacts remain visible.
 torso=TORSOS[n]
 body=torso+''.join(arm_svg(c,j,p,child) for j,p in enumerate(poses))
 leg=legs_svg(n,feet or [(199,561),(241,561)],bodydy,kneebend)
 if child:
  leg=f'<g transform="translate(33 76.2) scale(.85 .7)">{leg}</g>'
  body=f'<g transform="translate(33 76.2) scale(.85 .7)">{body}</g>'
 pivot=(220,390 if child else 430)
 hd=angle_head(c,view)
 hd=f'<g transform="rotate({nod} 220 254)">{hd}</g>'
 upper=f'<g transform="translate(0 {bodydy}) rotate({lean} {pivot[0]} {pivot[1]})">{body+hd}</g>'
 content=leg+upper
 # Every actor's eye clipping IDs must be isolated inside a multi-character scene.
 ns=n+ident
 content=re.sub(r'id="([^"]+)"',lambda m:'id="'+ns+'-'+m.group(1)+'"',content)
 content=re.sub(r'url\(#([^\)]+)\)',lambda m:'url(#'+ns+'-'+m.group(1)+')',content)
 return f'<g transform="translate({x-220*scale} {ground-G*scale-rootlift}) scale({scale})">{content}</g>'

def inv_hand(n,wx,wy,x,ground=890,scale=1.32,lean=0,bodydy=0):
 child=C[n].get('child');G=474.5 if child else 569
 p=((wx-x)/scale+220,(wy-ground)/scale+G-bodydy)
 p=rot(p,-lean,(220,390 if child else 430))
 if child:p=((p[0]-33)/.85,(p[1]-76.2)/.7)
 return p

def mug(x,y):
 return f'<g transform="translate({x} {y})">'+path('M-18-27 Q0-31 18-27 L17 7 Q0 14-17 7Z','#d9a55e')+el(0,-27,18,5,'#efd0a0')+el(0,-27,13,2.5,'#79513b','none')+'<path d="M18-21 Q36-22 32-8 Q29-2 18-2" fill="none" stroke-width="4"/></g>'
SCENES=[
 ('মিতু — হাঁটা থেকে প্রতিক্রিয়া','হাঁটা · থামা · কৌতূহল · চমক · স্বস্তি ও অভিবাদন',['মিতু']),
 ('মা ও মেয়ে — ছোট্ট যত্ন','আমেনা কাপ এগিয়ে দেন · মিতু গ্রহণ করে মাথা নাড়ে',['আমেনা','মিতু']),
 ('আনোয়ার ও করিম — বলা ও শোনা','ব্যাখ্যার gesture · মন দিয়ে শোনা · মাথা নেড়ে হাসি',['আনোয়ার','করিম']),
 ('রাকিব ও মাহবুব — মতের অমিল','ইশারা · আপত্তি · চমক · মিটমাট',['রাকিব','মাহবুব']),
 ('শিউলি ও পিউ — প্রশ্ন থেকে আনন্দ','মাথা কাত · shrug · সাড়া · ছোট্ট লাফ ও নরম landing',['শিউলি','পিউ']),
 ('ছোট মিতু ও ছোট রাকিব — খেলার ছন্দ','পায়ের বদল · দুষ্টু ইশারা · বিস্ময় · একসঙ্গে wave',['ছোট মিতু','ছোট রাকিব']),
]

def action_scene(index,t):
 f='';meta=[]
 if index==0:
  def root(u):return 610+350*clamp((u-.25)/2.8)
  poses=posekeys(t,[(0,'rest'),(3.1,'rest'),(3.8,'think'),(4.6,'think'),(5.1,'startle'),(5.6,'startle'),(6.5,'heart'),(7.2,'heart'),(8,'wave'),(10,'wave')])
  moving=ramp(t,.2,.45)*(1-ramp(t,2.9,3.2));sw=math.sin((t-.25)*2*math.pi/.86)
  walkpose=deepcopy(REST)
  for j in range(2):
   k,w,kind,ang=walkpose[j];dx=18*sw*(-1 if j else 1);walkpose[j]=(ptmix(k,(k[0]+dx*.5,k[1]),1),(w[0]+dx,w[1]-4*abs(sw)),kind,ang)
  poses=blendpose(poses,walkpose,moving)
  if t>7.4:
   k,w,kind,ang=poses[1];poses[1]=(k,(w[0]+8*math.sin(t*11),w[1]+3*math.sin(t*7)),kind,ang+18*math.sin(t*11))
  es=[(0,'neutral'),(3.3,'curious'),(4.9,'shocked'),(6.1,'relief'),(7.5,'smile')]
  f+=actor('mitu',t,root(t),poses=poses,emotion=expression(t,es),lean=-3*pulse(t,4.8,5.15,6.15),nod=3*math.sin(t*1.8)+7*pulse(t,3.2,4.1,4.9),bodydy=2.5*abs(sw)*moving,feet=footcycle('mitu',t,root,1.32,(.25,3.05)),isblink=blink(t,changes=[x for x,_ in es]),view='threequarter' if 3.2<t<4.7 else 'front',look=1.4)
  meta=[('মিতু',root(t))]
 elif index==1:
  xa,xb=750,1170
  reach=ramp(t,.5,2.6);handoff=ramp(t,4.6,5.4)
  cx=mix(xa+77,960,ramp(t,.7,3.3));cx=mix(cx,xb-73,ramp(t,5.4,7.6));cy=654-7*math.sin(math.pi*ramp(t,1,7))
  pa=posekeys(t,[(0,'heart'),(2,'open'),(4,'open'),(6,'rest'),(8,'heart'),(10,'heart')])
  pb=posekeys(t,[(0,'rest'),(2,'rest'),(4,'open'),(7,'heart'),(10,'heart')])
  a_w=inv_hand('amena',cx-21,cy-3,xa);b_w=inv_hand('mitu',cx+21,cy-3,xb)
  ownA=1-ramp(t,5,5.7);ownB=ramp(t,2.4,4.2)
  k,w,kind,ang=pa[1];pa[1]=(ptmix(k,((276+a_w[0])/2+25,(280+a_w[1])/2+43),ownA),ptmix(w,a_w,ownA),'hold',0)
  k,w,kind,ang=pb[0];pb[0]=(ptmix(k,((166+b_w[0])/2-25,(280+b_w[1])/2+43),ownB),ptmix(w,b_w,ownB),'hold',0)
  # Receiver's other hand supports the base only after transfer.
  support=ramp(t,6,7.7);bw2=inv_hand('mitu',cx+4,cy+13,xb)
  k,w,kind,ang=pb[1];pb[1]=(ptmix(k,(285,385),support),ptmix(w,bw2,support),'hold',0)
  f+=actor('amena',t,xa,poses=pa,emotion='affection' if t<7 else 'relief',nod=-3+2*math.sin(t*2),isblink=blink(t,.1),look=2)
  f+=actor('mitu',t,xb,poses=pb,emotion='surprise' if 2.7<t<3.6 else ('touched' if t>5 else 'smile'),nod=6*math.sin((t-6)*5)*pulse(t,6,7,8.5),isblink=blink(t,.55),look=-2)
  f+=mug(cx,cy)
  meta=[('আমেনা',xa),('মিতু',xb)]
 elif index==2:
  pa=posekeys(t,[(0,'rest'),(.8,'open'),(2.8,'point'),(4.2,'open'),(5.5,'rest'),(7.4,'heart'),(9,'open'),(10,'open')])
  pb=posekeys(t,[(0,'rest'),(2,'rest'),(3,'think'),(5,'think'),(6.3,'open'),(8,'heart'),(10,'heart')])
  aem=expression(t,[(0,'neutral'),(.7,'determined'),(3.2,'smile'),(6,'curious'),(7.6,'laugh')])
  bem=expression(t,[(0,'neutral'),(2.3,'thinking'),(4.8,'confused'),(6.3,'relief'),(8,'laugh')])
  f+=actor('anwar',t,740,poses=pa,emotion=aem,lean=2*math.sin(t*1.3),nod=-3+2*math.sin(t*2.4),look=2,isblink=blink(t,.2))
  f+=actor('karim',t,1180,poses=pb,emotion=bem,nod=(5*math.sin(t*5) if 5.8<t<7.7 else 2*math.sin(t*1.7)),lean=-1.5,look=-2,isblink=blink(t,.5))
  meta=[('আনোয়ার',740),('করিম',1180)]
 elif index==3:
  pa=posekeys(t,[(0,'rest'),(1,'point'),(2.8,'point'),(3.6,'cross'),(4.8,'cross'),(5.4,'startle'),(6.3,'apology'),(7.3,'apology'),(8.3,'open'),(10,'open')])
  pb=posekeys(t,[(0,'rest'),(1.5,'shrug'),(3,'cross'),(4.7,'cross'),(5.5,'open'),(7,'heart'),(8.2,'open'),(10,'open')])
  f+=actor('rakib',t,740,poses=pa,emotion=expression(t,[(0,'neutral'),(.8,'determined'),(3,'annoyed'),(5,'shocked'),(6,'guilty'),(7.7,'relief'),(8.5,'laugh')]),nod=-6*pulse(t,3,3.8,5)+5*pulse(t,6,6.8,7.7),lean=-4*pulse(t,4.9,5.2,6.1),look=2,isblink=blink(t,.1))
  f+=actor('mahbub',t,1180,poses=pb,emotion=expression(t,[(0,'neutral'),(1.2,'confused'),(3.1,'hurt'),(5.2,'smile'),(7.4,'relief'),(8.5,'laugh')]),nod=4*math.sin(t*2),lean=2*pulse(t,3,3.8,5),look=-2,isblink=blink(t,.45))
  meta=[('রাকিব',740),('মাহবুব',1180)]
 elif index==4:
  pa=posekeys(t,[(0,'rest'),(2,'heart'),(3.3,'open'),(5.5,'point'),(7,'open'),(8.5,'heart'),(10,'heart')])
  pb=posekeys(t,[(0,'rest'),(.9,'think'),(2,'shrug'),(4,'shrug'),(5.2,'rest'),(6.3,'welcome'),(8,'wave'),(10,'wave')])
  hop=65*math.sin(math.pi*clamp((t-6)/.75)) if 6<t<6.75 else 0
  land=pulse(t,6.7,6.85,7.3)
  f+=actor('shiuli',t,740,poses=pa,emotion=expression(t,[(0,'neutral'),(1.2,'affection'),(3,'smile'),(5.5,'proud'),(7.1,'joy')]),lean=3.5*pulse(t,.7,2.5,4.2),nod=4*math.sin(t*1.5),look=2,isblink=blink(t,.2))
  f+=actor('piu',t,1180,poses=pb,emotion=expression(t,[(0,'curious'),(1.8,'confused'),(4.4,'surprise'),(5.8,'joy'),(8,'smile')]),nod=-11*pulse(t,.4,1.5,3.7),bodydy=10*land,kneebend=14*land,rootlift=hop,look=-2,isblink=blink(t,.5))
  meta=[('শিউলি',740),('পিউ',1180)]
 else:
  def r1(u):return 610+150*clamp((u-.2)/2.1)
  def r2(u):return 1250-90*clamp((u-.5)/2.1)
  pa=posekeys(t,[(0,'rest'),(2.2,'rest'),(3,'point'),(4.1,'point'),(4.7,'startle'),(5.7,'welcome'),(7,'wave'),(10,'wave')])
  pb=posekeys(t,[(0,'rest'),(2.6,'rest'),(3.4,'shrug'),(4.5,'startle'),(5.7,'welcome'),(7,'wave'),(10,'wave')])
  if t>6:
   for po in (pa,pb):
    k,w,kind,ang=po[1];po[1]=(k,(w[0]+7*math.sin(t*11),w[1]),kind,ang+15*math.sin(t*11))
  f+=actor('mitu_child',t,r1(t),poses=pa,emotion=expression(t,[(0,'smile'),(2.6,'grin'),(4.4,'shocked'),(5.3,'joy'),(7,'smile')]),nod=5*math.sin(t*2),feet=footcycle('mitu_child',t,r1,1.32,(.2,2.3)),look=2,isblink=blink(t,.1))
  f+=actor('rakib_child',t,r2(t),poses=pb,emotion=expression(t,[(0,'neutral'),(2.8,'confused'),(4.3,'surprise'),(5.4,'joy'),(7,'smile')]),nod=-5*math.sin(t*2),feet=footcycle('rakib_child',t,r2,1.32,(.5,2.6)),look=-2,isblink=blink(t,.4))
  meta=[('ছোট মিতু',r1(t)),('ছোট রাকিব',r2(t))]
 return f,meta

