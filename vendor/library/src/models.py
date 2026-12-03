"""Standalone audited V4 character models. Geometry is shared with the delivered baseline."""
import sys,math,json,inspect
from pathlib import Path
from copy import deepcopy
from io import BytesIO
import xml.etree.ElementTree as ET
from PIL import Image,ImageDraw
import cairosvg
import presentation as B
from hair_construction_v4 import hair,cap
from audited_face_v4 import face,EXPRESSIONS
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'assets/characters/baseline-v4/cast_manifest.json').read_text())
INK='#332f30'
def el(x,y,rx,ry,col,stroke=INK):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{col}" stroke="{stroke}"/>'
def rr(x,y,w,h,r,col):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}"/>'
def ln(x,y,xx,yy,col=INK,width=2.5):return f'<path d="M{x} {y} L{xx} {yy}" fill="none" stroke="{col}" stroke-width="{width}"/>'
def doc(frag,w=880,h=1280,vb='0 0 440 640'):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}"><g stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{frag}</g></svg>'
def head(c,angle):
 p=hair(c,'front',el,rr,ln)
 if c['head']=='square':p+=rr(146,110,148,154,34,c['skin'])
 elif c['head']=='tall':p+=el(220,184,67,88,c['skin'])
 elif c['head']=='wide':p+=el(220,190,82,72,c['skin'])
 else:p+=el(220,184,77,78,c['skin'])
 p+=cap(c,'front',el,rr,ln)
 for x in [149,291]:p+=el(x,199,10,16,c['skin'])+f'<path d="M{x-2} 193 Q{x+5} 197 {x-1} 204" fill="none" stroke-width="1.5"/>'
 p+=face(c,'front',el,rr,ln)
 return f'<g transform="rotate({angle} 220 254)">{p}</g>'
def hand(x,y,c,kind='rest',ang=0):
 s=c['skin']
 # Retain small V4 oval palm/wrist; modest thumb or single pointing digit only.
 if kind=='point':p=rr(-3,-24,6,20,3,s)+el(0,0,10,8,s)+el(9,-2,4,4,s)
 elif kind=='open':p=f'<path d="M-8 5 Q-12-1-10-9 Q-9-12-6-11 L-4-14 Q-1-17 2-14 L5-12 Q9-14 11-9 L10-2 Q18-8 19-3 Q18 2 10 6 Q1 11-8 5Z" fill="{s}"/>'
 elif kind=='hold':p=el(0,0,10,8,s)+f'<path d="M-5-3 Q0-7 7-2" fill="none" stroke-width="1.3"/>'
 else:p=el(0,0,10,8,s)
 return f'<g transform="translate({x} {y}) rotate({ang})">{p}</g>'

ORDER=['mitu','amena','anwar','karim','rakib','mahbub','shiuli','piu','mitu_child','rakib_child']
NAMES={'mitu':'সালোয়ার-কামিজ + ওড়না','amena':'ব্লাউজ + শাড়ি + মাথায় আঁচল','anwar':'ছোট হাতার শার্ট + লুঙ্গি','karim':'পাঞ্জাবি + ঢিলা পায়জামা','rakib':'কলার শার্ট + ট্রাউজার','mahbub':'হাতা গোটানো শার্ট + প্যান্ট','shiuli':'শাড়ি + কাঁধে ভাঁজ করা আঁচল','piu':'ছোট হাতার ঘেরওয়ালা ফ্রক','mitu_child':'টপ + আলাদা স্কার্ট','rakib_child':'টি-শার্ট + হাফপ্যান্ট'}
NOTES={'mitu':['কামিজ হাঁটুর ওপরে; সালোয়ার আলাদা।','ওড়না এক কাঁধ থেকে নিচে।'],'amena':['লম্বা শাড়ির silhouette; কুচি সামনের দিকে।','ব্লাউজের হাতা ও শাড়ির পাড় আলাদা।'],'anwar':['শার্ট কোমরে শেষ; নিচে চওড়া লুঙ্গি।','লুঙ্গির তলায় শুধু গোড়ালি ও স্যান্ডেল।'],'karim':['লম্বা পাঞ্জাবি; সামনে বোতামের ফালি।','ঢিলা পায়জামা, সাধারণ স্যান্ডেল।'],'rakib':['প্যান্টে গোঁজা শার্ট; বেল্ট স্পষ্ট।','সরল কলার, ট্রাউজারে দুই আলাদা পা।'],'mahbub':['শার্ট বাইরে; হাতা কনুই পর্যন্ত গোটানো।','ঢিলা প্যান্ট; ঘরোয়া সহজ পোশাক।'],'shiuli':['মাথা খোলা; আঁচল ভাঁজ করে কাঁধে।','আমেনার থেকে আলাদা পাড় ও drape।'],'piu':['ফ্রকের ঘের চওড়া; কোমরে সরু ফিতা।','হাঁটুর নিচে পা; ছোট জুতা।'],'mitu_child':['ছোট টপ ও আলাদা স্কার্ট।','স্কার্টের গোলাকার ঘের স্পষ্ট।'],'rakib_child':['গোল গলার টি-শার্ট; কলার নেই।','হাফপ্যান্টের নিচে হাঁটু দেখা যায়।']}

def path(d,col,sw=2.5):return f'<path d="{d}" fill="{col}" stroke-width="{sw}"/>'
def footwear(x,y,closed=False,small=False):
 w=14 if small else 17
 p=path(f'M{x-w} {y-3} Q{x-w-1} {y-10} {x-2} {y-9} Q{x+8} {y-10} {x+w} {y-2} L{x+w} {y+3} Q{x+1} {y+8} {x-w} {y+3}Z','#665044' if closed else '#b18352')
 p+=f'<path d="M{x-w+1} {y+1} Q{x} {y+5} {x+w-1} {y+1}" fill="none" stroke-width="1.5"/>'
 if not closed:p+=el(x,y-4,9,3,CURRENT['skin'],'none')+path(f'M{x-9} {y-5} Q{x} {y-9} {x+9} {y-5} L{x+9} {y-1} Q{x} {y-5} {x-9} {y-1}Z','#6c5038')
 return p
CURRENT={}
def trouser(top,col,width=103,cuff=False):
 l=220-width/2;r=220+width/2
 p=path(f'M{l} {top} Q220 {top-8} {r} {top} L{r-7} 551 Q{r-23} 559 {r-39} 552 L224 {top+64} Q220 {top+55} 216 {top+64} L{l+39} 552 Q{l+20} 559 {l+7} 551Z',col)
 if cuff:
  p+=rr(l+8,542,30,12,4,col)+rr(r-38,542,30,12,4,col)
 return p

def neckline(c):
 # A shirt-colour collar, not a contrasting bow-tie-shaped white patch.
 lighter='#8ea9ad' if c['nm']=='রাকিব' else ('#7393a1' if c['nm']=='আনোয়ার' else '#c29b6b')
 return path('M199 258 Q211 265 220 279 Q230 265 241 258 L240 273 Q231 283 223 282 L220 277 L217 282 Q207 282 199 273Z',lighter)
def shirt(c,bottom,pocket=True):
 p=path(f'M186 255 Q220 250 255 255 Q273 261 274 282 L273 {bottom-6} Q220 {bottom+2} 168 {bottom-6} L168 283 Q168 263 186 255Z',c['cloth'])+neckline(c)
 p+=ln(220,283,220,bottom-10,'#c9bca3',1.7)
 for y in range(296,bottom-12,27):p+=el(220,y,1.6,1.6,INK,'none')
 if pocket:p+=path('M239 292 L258 292 L258 312 Q248 321 239 312Z',c['cloth'])
 return p

def costume(n):
 global CURRENT
 c=C[n];CURRENT=c;s=c['skin'];cl=c['cloth'];tr=c['trim'];child=c.get('child');fem=c['lashes'];p=''
 # Connected pelvis and two trouser legs rather than two floating capsules.
 if n in ('mitu','karim','rakib','mahbub'):
  col={'mitu':'#d9cfb9','karim':'#e5dcc5'}.get(n,c['leg'])
  top=391 if n in ('mitu','karim') else 377
  p+=trouser(top,col,100 if n in ('mitu','karim') else 102,n in ('mitu','karim'))
 elif n in ('amena','shiuli','anwar'):
  for x in (199,241):p+=rr(x-6,519,12,39,5,s)
 else:
  # Knees exposed below the skirt/frock/short hem, but not drawn over it.
  for x in (200,240):p+=rr(x-6,412,12,146,5,s)
 for x in (199,241):p+=footwear(x,561,closed=n in ('rakib','piu','mitu_child','rakib_child'),small=child)
 # Grounded, connected silhouettes. Outlines remain 2.5 SVG units.
 blouse='#48563e' if n=='amena' else '#7f3f37'
 if n in ('amena','shiuli'):
  if n=='amena':
   # Fabric behind the head connects the hood border to shoulder pallu.
   p+=path('M147 151 Q126 204 141 287 Q148 315 175 331 L191 286 L171 164Z',cl)
   p+=path('M292 154 Q306 205 292 283 L270 300 L273 174Z',cl)
  p+=rr(165,254,111,100,16,blouse)
  p+=path('M171 320 Q222 306 271 320 L284 538 Q220 550 156 538Z',cl)
  p+=path('M158 526 Q220 536 282 526 L284 538 Q220 550 156 538Z',tr)
  # Spare pleat lines; not a decorative narrow stripe disconnected from waist.
  for off in (0,10,20):p+=f'<path d="M{207+off} 374 Q{209+off} 438 {212+off} 521" fill="none" stroke="#344633" stroke-width="1.4"/>' if n=='amena' else f'<path d="M{207+off} 374 Q{209+off} 438 {212+off} 521" fill="none" stroke="#8b483a" stroke-width="1.4"/>'
  if n=='amena':
   p+=path('M248 260 Q262 255 275 274 L270 324 Q234 382 191 413 L174 392 Q225 336 248 260Z',cl)
   p+=f'<path d="M254 263 Q233 344 179 394" stroke="{tr}" stroke-width="6" fill="none"/>'
  else:
   p+=path('M172 261 Q186 257 201 267 Q211 311 242 341 L270 388 L250 412 Q198 364 170 285Z',cl)
   p+=f'<path d="M179 264 Q186 324 256 402" stroke="{tr}" stroke-width="6" fill="none"/>'
 elif n=='anwar':
  p+=path('M167 378 Q220 367 276 380 L282 539 Q220 549 158 539Z',c['leg'])
  p+=path('M159 530 Q220 537 281 530 L282 539 Q220 549 158 539Z','#c2b795')
  p+=f'<path d="M229 390 Q220 451 232 524" fill="none" stroke="#859176" stroke-width="1.5"/>'
  p+=shirt(c,391)
 elif n=='mitu':
  p+=path('M183 254 Q220 249 255 257 Q272 262 273 281 L277 427 Q221 441 164 427 L168 281 Q168 260 183 254Z',cl)
  # Broad dupatta, rounded hem; overlaps the shoulder rather than floating as a strip.
  p+=path('M179 259 Q189 253 202 260 L211 414 Q203 426 186 424 Q180 338 179 259Z','#d5b98d')
  p+=f'<path d="M185 263 Q184 332 192 419" fill="none" stroke="{tr}" stroke-width="3"/>'
  p+=ln(173,411,173,425,INK,1.5)+ln(268,411,268,425,INK,1.5)
 elif n=='karim':
  p+=path('M183 254 Q220 251 257 257 Q274 262 275 284 L277 476 Q220 486 164 476 L166 283 Q167 263 183 254Z',cl)+rr(214,258,12,68,4,tr)
  for y in (273,290,307):p+=el(220,y,1.8,1.8,INK,'none')
  p+=ln(171,463,270,463,tr,1.7)
 elif n in ('rakib','mahbub'):
  p+=shirt(c,388 if n=='rakib' else 414)
  if n=='rakib':p+=rr(168,381,105,9,2,'#4c3f32')+rr(214,380,14,11,2,'#bda77e')
 elif n=='piu':
  # One continuous frock: no rectangular bodice sitting on a separate triangle.
  p+=path('M184 255 Q220 251 256 255 Q269 261 270 281 L267 317 Q276 376 296 446 Q220 463 146 446 Q166 378 173 317 L171 281 Q172 261 184 255Z',cl)
  p+=path('M173 314 Q220 320 268 314 L269 324 Q220 330 172 324Z',tr)
  p+=f'<path d="M151 436 Q220 450 291 436" fill="none" stroke="{tr}" stroke-width="5"/>'
  # Frock hem below the hands; wrists will be shortened for a child-sized reach.
 elif n=='mitu_child':
  p+=path('M173 352 Q220 342 270 353 Q278 412 291 458 Q220 475 150 458 Q164 408 173 352Z','#a15d48')
  p+=rr(168,254,107,110,15,cl)+rr(169,352,105,10,3,tr)
 elif n=='rakib_child':
  # Single shorts silhouette with a real crotch, not three outlined rectangles.
  p+=path('M169 365 Q220 359 274 365 L272 440 Q251 445 229 440 L226 411 Q220 403 215 411 L212 440 Q189 445 170 440Z','#68778a')
  p+=rr(168,254,108,126,15,cl)
  p+=f'<path d="M201 255 Q220 275 240 255" fill="none" stroke="{tr}" stroke-width="4"/>'
 # Sleeve joins, skin forearm, cuff and palm overlap deliberately, never float.
 long=n in ('mitu','karim','rakib');rolled=n=='mahbub';end=412 if long else (352 if rolled else 319)
 wrist=420 if child else 437
 armcol=blouse if n in ('amena','shiuli') else cl
 for side in (-1,1):
  x=166 if side<0 else 276
  # Arm behind sleeve prevents a skin line through the cloth.
  p+=rr(x-6,end-5,12,wrist-end+5,6,s)
  p+=rr(x-10,275,20,end-275,9,armcol)
  if rolled:p+=rr(x-11,end-10,22,12,4,'#c39d6e')
  if fem:p+=el(x,wrist-5,8,2,'#c9a65d')
  p+=el(x,wrist+2,10,8,s)
 if child:p=f'<g transform="translate(33 76.2) scale(.85 .7)">{p}</g>'
 # Avoid a visible bun on top of a fully covering rear veil.
 cc=dict(c,expression='smile')
 p+=head(cc,0)
 return p

old_head=head
def head(c,angle):
 f=old_head(c,angle)
 if c.get("veil"):
  f=f.replace(hair(c,"front",el,rr,ln),"",1)
 return f
VIEWS=[('front','সামনে'),('threequarter','তিন-চতুর্থাংশ'),('profile','পাশ'),('back','পেছন')]
# Keep an unmodified front head/body master; every expression uses the same body fragment.
FRONT={}
for n in ORDER:
 cc=dict(C[n],expression='smile');f=costume(n);hh=head(cc,0)
 assert f.endswith(hh)
 FRONT[n]=f[:-len(hh)]

def skull(c,fill):
 if c['head']=='square':return rr(146,110,148,154,34,fill)
 if c['head']=='tall':return el(220,184,67,88,fill)
 if c['head']=='wide':return el(220,190,82,72,fill)
 return el(220,184,77,78,fill)

def profile_skull(c):
 rx=67 if c['head']=='tall' else (82 if c['head']=='wide' else (74 if c['head']=='square' else 77))
 l=220-rx;r=220+rx
 top=96 if c['head']=='tall' else (118 if c['head']=='wide' else (110 if c['head']=='square' else 106))
 bottom=272 if c['head']=='tall' else (264 if c['head']=='square' else 262)
 # Forehead, bridge, nose, upper lip and jaw are one skin contour: no floating nose oval.
 return path(f'M220 {top} Q{r} {top} {r} 170 L{r-1} 195 Q{r+1} 202 {r+9} 207 Q{r+14} 215 {r+2} 219 L{r-4} 220 Q{r-6} 245 {r-28} {bottom-6} Q{r-43} {bottom+2} 220 {bottom} Q{l} {bottom} {l} 184 Q{l} {top} 220 {top}Z',c['skin'])

def angle_head(c,v):
 if v=='front':return head(c,0)
 back=v=='back';q=v=='threequarter';hv='front' if q else v
 # No bun peeking through a covered veil.
 p='' if c.get('veil') else hair(c,hv,el,rr,ln)
 p+=profile_skull(c) if v=='profile' else skull(c,c['hair'] if back else c['skin'])
 if back and not c.get('veil'):
  rx=69 if c['head']=='tall' else (83 if c['head']=='wide' else 78)
  top=86 if c['head']=='tall' else 95
  bottom=264 if c['head']=='square' else (272 if c['head']=='tall' else 262)
  ll=220-rx;rrr=220+rx
  if c['head']=='square':
   p+=path(f'M{ll} 163 Q{ll} {top} 220 {top} Q{rrr} {top} {rrr} 163 L{rrr} 226 Q{rrr} {bottom} {rrr-34} {bottom} L{ll+34} {bottom} Q{ll} {bottom} {ll} 226Z',c['hair'])
  else:p+=path(f'M{ll} 173 C{ll} {top+20} {ll+22} {top} 220 {top} C{rrr-22} {top} {rrr} {top+20} {rrr} 173 Q{rrr} {bottom} 220 {bottom} Q{ll} {bottom} {ll} 173Z',c['hair'])
  p+=hair(c,'back',el,rr,ln)
 else:p+=cap(c,hv,el,rr,ln)
 if back:
  if c.get('veil'):
   p+=path('M143 171 C145 120 178 94 220 94 C262 94 295 120 297 171 L290 278 Q220 294 148 278Z',c['cloth'])
   p+=f'<path d="M149 173 Q148 111 220 101 Q292 112 291 173" fill="none" stroke="{c["trim"]}" stroke-width="3"/>'
  else:
   # Ears visible only at silhouette edges, never two face-like ears on the rear hair mass.
   for x in (149,291):
    p+=el(x,199,7,12,c['skin'])
    if c['lashes']:p+=el(x,216,4,5,'#c9a65d')
  return p
 ears=[165] if not q else [158]
 for x in ears:p+=el(x,199,10,16,c['skin'])+f'<path d="M{x-2} 193 Q{x+5} 197 {x-1} 204" fill="none" stroke-width="1.5"/>'
 p+=face(c,'threequarter' if q else 'profile',el,rr,ln)
 return p

def view_foot(x,y,closed,child,v):
 if v=='threequarter':return footwear(x,y,closed,child)
 if v=='back':
  p=path(f'M{x-13} {y-3} Q{x-12} {y-12} {x} {y-12} Q{x+12} {y-12} {x+13} {y-3} L{x+13} {y+3} Q{x} {y+6} {x-13} {y+3}Z','#665044' if closed else '#b18352')
  if not closed:p+=rr(x-7,y-13,14,9,4,CURRENT['skin'])+ln(x-11,y-4,x+11,y-4,'#6c5038',4)
  return p
 p=path(f'M{x-14} {y-10} Q{x-3} {y-15} {x+4} {y-6} Q{x+22} {y-7} {x+25} {y+1} Q{x+17} {y+7} {x-14} {y+3}Z','#665044' if closed else '#b18352')
 if not closed:p+=path(f'M{x-10} {y-11} Q{x} {y-12} {x+8} {y-5} L{x+15} {y-3} L{x+13} {y} L{x-9} {y-3}Z',CURRENT['skin'])+ln(x+5,y-7,x+9,y+1,'#6c5038',4)
 return p

def turned_body(n,v):
 global CURRENT
 c=C[n];CURRENT=c;s=c['skin'];cl=c['cloth'];tr=c['trim'];child=c.get('child');back=v=='back';side=v=='profile';q=v=='threequarter'
 # Model-space heights match audited front; only horizontal depth projection changes.
 l,r=(192,255) if side else ((174,270) if q else (167,275))
 mid=(l+r)/2;w=r-l
 p=''
 trousers=n in ('mitu','karim','rakib','mahbub')
 if trousers:
  col={'mitu':'#d9cfb9','karim':'#e5dcc5'}.get(n,c['leg']);top=391 if n in ('mitu','karim') else 377
  if side:
   p+=path(f'M198 {top} Q221 {top-5} 249 {top} L245 552 Q233 559 219 552 L217 {top+66} L213 552 Q202 557 195 550Z',col)
  else:
   p+=path(f'M{l+4} {top} Q{mid} {top-8} {r-4} {top} L{r-10} 551 Q{r-22} 557 {r-34} 552 L{mid+4} {top+65} Q{mid} {top+56} {mid-4} {top+65} L{l+34} 552 Q{l+19} 558 {l+10} 551Z',col)
  # Cuffs survive angle changes; same pajama/salwar construction as front.
  if n in ('mitu','karim'):
   for x in ([207,234] if side else [l+22,r-22]):p+=rr(x-12,542,24,12,4,col)
 elif n in ('amena','shiuli','anwar'):
  for x in ([211,234] if side else [mid-20,mid+20]):p+=rr(x-6,519,12,39,5,s)
 else:
  for x in ([212,234] if side else [mid-20,mid+20]):p+=rr(x-6,412,12,146,5,s)
 for x in ([211,234] if side else [mid-20,mid+20]):
  p+=view_foot(x,561,n in ('rakib','piu','mitu_child','rakib_child'),child,v)
 if n in ('amena','shiuli'):
  blouse='#48563e' if n=='amena' else '#7f3f37'
  p+=rr(l,254,w,100,15,blouse)
  p+=path(f'M{l+4} 320 Q{mid} 310 {r-4} 320 L{r+8} 538 Q{mid} 549 {l-9} 538Z',cl)
  p+=path(f'M{l-8} 526 Q{mid} 536 {r+7} 526 L{r+8} 538 Q{mid} 549 {l-9} 538Z',tr)
  if back:
   # Back drape switches shoulders in screen coordinates (wearer's side is fixed).
   if n=='shiuli':p+=path(f'M{r-28} 258 Q{r-5} 257 {r+1} 275 L{mid+12} 448 L{mid-13} 442Z',cl)+ln(r-24,267,mid-8,435,tr,5)
  elif side:
   p+=path(f'M{l+5} 260 Q{mid} 255 {r-6} 273 L{mid+8} 413 L{mid-14} 406Z',cl)+ln(l+13,266,mid-10,399,tr,5)
  else:
   start=r-25 if n=='amena' else l+7;end=l+17 if n=='amena' else r-10
   p+=path(f'M{start} 260 Q{start+14} 255 {start+25} 275 Q{mid+14} 347 {end+13} 412 L{end-8} 394 Q{mid-6} 337 {start} 260Z',cl)
   p+=f'<path d="M{start+6} 265 Q{mid} 341 {end} 399" fill="none" stroke="{tr}" stroke-width="5"/>'
  if not back:
   for x in [mid-9,mid+2]:p+=f'<path d="M{x} 385 Q{x+3} 453 {x+6} 519" fill="none" stroke-width="1.4"/>'
 elif n=='anwar':
  p+=path(f'M{l} 378 Q{mid} 370 {r} 380 L{r+5} 539 Q{mid} 549 {l-5} 539Z',c['leg'])
  p+=path(f'M{l-4} 530 Q{mid} 537 {r+4} 530 L{r+5} 539 Q{mid} 549 {l-5} 539Z','#c2b795')
 elif n=='mitu_child':
  p+=path(f'M{l+3} 352 Q{mid} 344 {r-3} 352 L{r+15} 458 Q{mid} 474 {l-15} 458Z','#a15d48')
 elif n=='rakib_child':
  p+=path(f'M{l} 365 Q{mid} 358 {r} 365 L{r-2} 440 Q{r-15} 445 {mid+9} 440 L{mid+5} 412 Q{mid} 405 {mid-5} 412 L{mid-9} 440 Q{l+15} 446 {l+1} 440Z','#68778a')
 # Upper garment or single continuous frock.
 if n not in ('amena','shiuli'):
  end={'mitu':427,'karim':476,'rakib':388,'mahbub':414,'anwar':391,'piu':446,'mitu_child':364,'rakib_child':380}[n]
  flare=23 if n=='piu' else 2
  p+=path(f'M{l+15} 254 Q{mid} 250 {r-15} 257 Q{r} 261 {r} 281 L{r+flare} {end} Q{mid} {end+14} {l-flare} {end} L{l} 281 Q{l} 260 {l+15} 254Z',cl)
  if n in ('anwar','rakib','mahbub'):
   if back:p+=f'<path d="M{l+5} 277 Q{mid} 284 {r-5} 277" fill="none" stroke-width="1.5"/>'
   else:
    bx=mid+14 if q else mid+20
    p+=path(f'M{bx-15} 258 Q{bx} 274 {bx+11} 260 L{bx+9} 275 Q{bx} 283 {bx-13} 272Z', '#8ea9ad' if n=='rakib' else ('#7393a1' if n=='anwar' else '#c29b6b'))
    if not side:
     p+=ln(bx,280,bx,end-10,'#c9bca3',1.7)
     for yy in range(297,end-12,27):p+=el(bx,yy,1.6,1.6,INK,'none')
  if n in ('anwar','rakib','mahbub') and not back:
   px=r-25 if q else r-15
   if q:p+=path(f'M{px} 293 L{px+17} 293 L{px+17} 311 Q{px+8} 318 {px} 311Z',cl)
   elif side:p+=ln(r-11,295,r-4,295,INK,1.5)
  if n=='rakib':
   p+=rr(l,end-7,w,9,2,'#4c3f32')
   if not back:p+=rr(mid+8,end-8,12,11,2,'#bda77e')
  if n=='karim':p+=ln(l+7,463,r-7,463,tr,1.7)
  if n=='karim' and not back:
   bx=mid+14;p+=rr(bx-5,259,10,65,4,tr)
   for yy in (273,290,307):p+=el(bx,yy,1.6,1.6,INK,'none')
  if n=='mitu':
   # Dupatta front left becomes screen-right on the rear view.
   bx=r-20 if back else l+12
   p+=path(f'M{bx} 258 Q{bx+8} 253 {bx+18} 260 L{bx+23} 419 Q{bx+12} 427 {bx+3} 422Z','#d5b98d')+ln(bx+7,263,bx+11,418,tr,3)
  if n=='piu':p+=path(f'M{l} 314 Q{mid} 321 {r} 314 L{r+2} 324 Q{mid} 331 {l-2} 324Z',tr)+f'<path d="M{l-19} 436 Q{mid} 449 {r+19} 436" fill="none" stroke="{tr}" stroke-width="5"/>'
  if n=='mitu_child':p+=rr(l,352,w,10,3,tr)
  if n=='rakib_child' and not back:p+=f'<path d="M{mid-13} 255 Q{mid} 270 {mid+16} 255" fill="none" stroke="{tr}" stroke-width="4"/>'
 long=n in ('mitu','karim','rakib');rolled=n=='mahbub';end=412 if long else (352 if rolled else 319);wrist=420 if child else 437
 armcol=('#48563e' if n=='amena' else '#7f3f37') if n in ('amena','shiuli') else cl
 for x in ([mid-1] if side else [l,r]):
  p+=rr(x-6,end-5,12,wrist-end+5,6,s)+rr(x-10,275,20,end-275,9,armcol)
  if rolled:p+=rr(x-11,end-10,22,12,4,'#c39d6e')
  if c['lashes']:p+=el(x,wrist-5,8,2,'#c9a65d')
  p+=el(x,wrist+2,10,8,s)
 if n=='amena':
  if back:p+=path(f'M147 167 Q220 143 293 168 L287 343 Q220 365 151 343Z',cl)+f'<path d="M152 334 Q220 354 286 334" fill="none" stroke="{tr}" stroke-width="5"/>'
  elif side:p+=path('M148 165 Q160 153 178 169 L205 338 Q177 345 161 320Z',cl)+ln(166,180,178,326,tr,4)
  else:p+=path('M145 164 Q154 151 172 166 L185 329 Q157 332 148 303Z',cl)
 if child:p=f'<g transform="translate(33 76.2) scale(.85 .7)">{p}</g>'
 return p
BODIES={(n,v):FRONT[n] if v=='front' else turned_body(n,v) for n in ORDER for v,_ in VIEWS}
def fragment(n,v,e='neutral'):
 return BODIES[n,v]+angle_head(dict(C[n],expression=e),v)
def renderfrag(f,vb='0 0 440 640',w=440,h=640):
 return Image.open(BytesIO(cairosvg.svg2png(bytestring=doc(f,w,h,vb).encode()))).convert('RGBA')
