"""Audit V4: distinct emotion geometry, native three-quarter features, connected profile nose in skull."""
INK='#332f30'
from hair_construction_v4 import hair,cap
EXPRESSIONS=[('neutral','স্বাভাবিক'),('smile','মৃদু হাসি'),('joy','আনন্দ'),('sad','দুঃখ'),('held_tears','কান্না চেপে রাখা'),('angry','রাগ'),('hurt','অভিমান'),('surprise','বিস্ময়'),('worried','চিন্তা'),('afraid','ভয়'),('shy','লজ্জা'),('affection','মমতা')]
EXPRESSIONS += [('laugh','প্রাণখোলা হাসি'),('grin','দুষ্টু হাসি'),('relief','স্বস্তি'),('proud','গর্ব'),('determined','দৃঢ় সংকল্প'),('annoyed','বিরক্তি'),('suspicious','সন্দেহ'),('confused','বিভ্রান্তি'),('disbelief','অবিশ্বাস'),('shocked','হতবাক'),('panic','আতঙ্ক'),('crying','কান্না'),('sobbing','ফুঁপিয়ে কান্না'),('pleading','অনুরোধ'),('guilty','অপরাধবোধ'),('embarrassed','অপ্রস্তুত'),('awkward','অস্বস্তি'),('sleepy','ঘুমঘুম'),('tired','ক্লান্তি'),('bored','একঘেয়েমি'),('disgust','বিতৃষ্ণা'),('curious','কৌতূহল'),('thinking','গভীর ভাবনা'),('touched','আবেগে আপ্লুত')]

def face(c,view,ell,rect,line):
 e=c.get('expression','neutral');side=view=='profile';q=view=='threequarter';female=c['lashes'];s=c['skin'];p=[]
 eyes=[252] if side else ([208,262] if q else [190,250])
 sad=e in ('sad','held_tears','worried','afraid','crying','sobbing','pleading','guilty','touched')
 angry=e in ('angry','annoyed','determined','disgust')
 wide=e in ('surprise','afraid','shocked','panic','disbelief')
 half=e in ('hurt','sleepy','tired','bored','annoyed','suspicious','disgust')
 closed=e in ('joy','laugh','relief','sobbing')
 for j,x in enumerate(eyes):
  left=(j==0 and not side);y=185;ry=20 if wide else 17
  rx=10 if q and j==1 else 14
  top=160 if wide else (180 if half else 166)
  bot=204 if wide else (194 if half else 201)
  if e=='affection':top=170;bot=199
  if e=='guilty':top=172;bot=199
  if e=='bored':top=183
  if e=='tired':top=180;bot=196
  dx=4 if side else (-4 if e in ('hurt','shy','guilty','awkward') else (4 if e in ('curious','thinking','suspicious') else 0))
  dy=4 if sad or e=='shy' else (-3 if e=='thinking' else 0)
  if e=='hurt':dx=-3;dy=1
  if e=='guilty':dx=-3;dy=5
  if e=='tired':dx=0;dy=5
  if e=='bored':dx=4;dy=0
  # Skin-colour eyelid surround is explicit, not a black line on white eyeball.
  p += [ell(x,185,rx+2,21,s,'none')]
  if closed:
   p += [f'<path d="M{x-13} 187 Q{x} {199 if e=="sobbing" else 172} {x+13} 187" fill="none"/>', f'<path d="M{x-11} 180 Q{x} 171 {x+11} 180" fill="none" stroke="{s}"/>']
  else:
   uid=f'eye-{x}'
   aperture_top=top+3
   # Curved opening: upper and lower skin contours meet at rounded eye corners.
   left_y=185
   aperture=f'M{x-rx} 185 C{x-rx} {aperture_top} {x+rx} {aperture_top} {x+rx} 185 C{x+rx} {bot+1} {x-rx} {bot+1} {x-rx} 185 Z'
   p += [f'<defs><clipPath id="{uid}"><path d="{aperture}"/></clipPath></defs>',f'<path d="{aperture}" fill="#fffaf0"/>','<g clip-path="url(#'+uid+')">',ell(x+dx,185+dy,(4 if e=='shocked' else 5) if q and j==1 else (5 if e=='shocked' else 6),7,'#171819','none'),'</g>']
   # Skin above and below remains visible; explicit fold only where useful.
   if half or c.get('old'):
    p += [f'<path d="M{x-11} {aperture_top-3} Q{x} {aperture_top-6} {x+11} {aperture_top-3}" fill="none" stroke-width="1.3"/>']
  if e=='worried':y1,y2=(154,158) if left else (158,154)
  elif e=='pleading':y1,y2=(159,151) if left else (151,159)
  elif e=='proud':y1,y2=(154,157) if left else (157,154)
  elif e=='affection':y1=y2=163
  elif sad:y1,y2=(162,155) if left else (155,162)
  elif angry:y1,y2=(155,166) if left else (166,155)
  elif wide or e in ('joy','laugh'):y1=y2=149
  elif e in ('suspicious','confused','curious','thinking','disbelief'):y1,y2=(150,151) if left else (163,160)
  elif half:y1=y2=163
  else:y1=y2=159
  p += [f'<path d="M{x-13} {y1} Q{x} {min(y1,y2)-4} {x+13} {y2}" fill="none"/>']
  if female:
   ly=187 if closed else top+2
   p += [line(x+11,ly,x+17,ly-5),line(x+12,ly+4,x+18,ly+1)]
  if e in ('held_tears','touched','crying','sobbing'):
   p += [f'<path d="M{x-10} 200 Q{x} 204 {x+10} 200" fill="none" stroke="#72999d" stroke-width="2"/>']
  if e in ('crying','sobbing'):p += [rect(x+6,200,5,22 if e=='crying' else 30,2,'#8fb6bc')]
 if not side:p += [ell(244 if q else 220,212,5,7,s)]
 mx=(252 if c['head']=='tall' else 260) if side else (244 if q else 220);lip=c.get('lips') or INK
 if e in ('surprise','afraid','shocked','panic','confused'):p += [ell(mx,239,{'shocked':10,'panic':15,'confused':5}.get(e,7),{'panic':16,'confused':7}.get(e,12),'#633a36')]
 elif e in ('joy','laugh'):p += [f'<path d="M{mx-18} 231 Q{mx} {270 if e=="laugh" else 258} {mx+18} 231 Z" fill="#633a36"/>']
 elif e in ('crying','sobbing'):p += [f'<path d="M{mx-15} 246 Q{mx} 216 {mx+15} 246 Z" fill="#633a36"/>']
 elif e=='worried':p += [f'<path d="M{mx-11} 244 Q{mx} 237 {mx+11} 244" fill="none" stroke="{lip}"/>']
 elif e=='pleading':p += [ell(mx,241,6,5,'#633a36')]
 elif e=='guilty':p += [f'<path d="M{mx-9} 245 Q{mx} 240 {mx+9} 242" fill="none" stroke="{lip}"/>']
 elif e in ('sad','held_tears'):p += [f'<path d="M{mx-12} 245 Q{mx} 233 {mx+12} 245" fill="none" stroke="{lip}"/>']
 elif e in ('angry','grin'):p += [rect(mx-15,232,30,12 if e=='grin' else 8,4,'#fffaf0')]
 elif e=='hurt':p += [f'<path d="M{mx-9} 244 Q{mx} 237 {mx+9} 244" fill="none" stroke="{lip}"/>']
 elif e=='tired':p += [f'<path d="M{mx-10} 244 Q{mx} 239 {mx+9} 245" fill="none" stroke="{lip}"/>']
 elif e in ('bored','annoyed'):p += [line(mx-12,242,mx+8,240,lip)]
 elif e=='proud':p += [f'<path d="M{mx-11} 237 Q{mx+1} 245 {mx+13} 233" fill="none" stroke="{lip}"/>']
 elif e in ('smile','affection','shy','relief','touched'):p += [f'<path d="M{mx-13} 235 Q{mx} {251 if e=="smile" else 245} {mx+13} 235" fill="none" stroke="{lip}"/>']
 elif e in ('awkward','embarrassed'):p += [f'<path d="M{mx-13} 239 Q{mx-5} 234 {mx} 240 T{mx+13} 239" fill="none" stroke="{lip}"/>']
 elif e in ('disgust','disbelief','suspicious'):p += [f'<path d="M{mx-12} 242 Q{mx} 242 {mx+12} 234" fill="none" stroke="{lip}"/>']
 elif e=='sleepy':p += [ell(mx,241,5,6,'#633a36')]
 elif e=='determined':p += [line(mx-12,239,mx+12,239,lip,3)]
 elif e in ('thinking','curious'):p += [ell(mx+5,240,4,3,s)]
 else:p += [line(mx-10,240,mx+10,240,lip)]
 if e in ('shy','embarrassed','touched'):
  for x in ([266] if side else [176,265]):p += [ell(x,220,9,4,'#c97b6e','none')]
 if c.get('mou'):p += [rect(mx-17,223,34,6,3,c['hair'])]
 if c.get('glass'):
  for x in eyes:p += [ell(x,185,17 if q and x==262 else 22,24,'none')]
  p += [line(161,181,230,181) if side else (line(230,181,245,181) if q else line(212,181,228,181))]
 if c.get('stud'):p += [ell((220+(67 if c['head']=='tall' else (82 if c['head']=='wide' else 77))+2) if side else (253 if q else 229),216,3,3,'#c9a65d','none')]
 if female:
  for x in ([165] if side else ([158] if q else [149,291])):p += [ell(x,220,4,5,'#c9a65d')]
 if c.get('old'):
  for x in ([245] if side else ([204,260] if q else [185,246])):p += [line(x-7,211,x+7,213,'#865c45',1.5)]
 return ''.join(p)
