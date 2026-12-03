"""Portable palette and typography helpers; no project dependency."""
import sys,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
FONT=str(ROOT/'assets/fonts/NotoSansBengali.ttf')
INK='#332f30';BAND='#2b1f22';CREAM='#f4efe6';CREAM2='#fbf7ee'
RED='#8e3b2f';GREY='#7d7568';META='#d9cfc4';GOLD='#c9a65d';SHOE='#4a3a30'
SS=3  # supersample: drawn at 3x, downscaled -> smooth, never 'pixelated'

def B(sz,bold=False):
 f=ImageFont.truetype(FONT,sz)
 if bold:
  try:f.set_variation_by_name('Bold')
  except Exception:
   try:f.set_variation_by_axes([100,700])
   except Exception:pass
 return f
def L(sz):return ImageFont.truetype(str(ROOT/'assets/fonts/DejaVuSans.ttf'),sz)
_bn={'0':'০','1':'১','2':'২','3':'৩','4':'৪','5':'৫','6':'৬','7':'৭','8':'৮','9':'৯'}
def bn(s):return ''.join(_bn.get(c,c) for c in str(s))
def wrap(d,txt,font,maxw):
 lines=[];cur=''
 for w in txt.split():
  t=(cur+' '+w).strip()
  if d.textlength(t,font=font)<=maxw:cur=t
  else:lines.append(cur);cur=w
 if cur:lines.append(cur)
 return lines
def dashed(d,x0,x1,y,col,w=2):
 x=x0
 while x<x1:
  d.line((x,y,min(x+11,x1),y),fill=col,width=w);x+=18
def chrome(d,title,meta,foot):
 d.rectangle((0,0,1920,64),fill=BAND)
 d.text((40,16),title,font=B(28,True),fill='#f4efe6')
 w=d.textlength(meta,font=L(15));d.text((1880-w,22),meta,font=L(15),fill=META)
 d.line((0,1044,1920,1044),fill=BAND,width=2)
 d.text((40,1052),foot,font=B(14),fill=GREY)
FOOT='মা আরেকটি চেয়ার — Character design pack · code-built shapes, flat colour, no generative or photo assets'

# ---------------- palette: Bangladesh vibe ----------------
