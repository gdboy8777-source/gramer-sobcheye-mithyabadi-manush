"""Connected hair masses: cap, temples, occiput, nape, tie and tail.
Shapes stay flat, rounded and uniformly outlined; no texture or pressure.
"""
INK='#332f30'
def hair(c,view,ell,rect,line):
 h=c['hair'];st=c.get('style','sidepart');back=view=='back';side=view=='profile';tr=c['trim'];p=[]
 if st in ('sidepart','middlepart'):
  x=146 if not back else 220
  p += [ell(x,227 if st=='sidepart' else 233,25 if st=='sidepart' else 22,25,h)]
 elif st=='braid':
  x=150 if not back else 239
  p += [rect(x-13,210,26,110,12,h)]
  for j in range(6):p += [ell(x+(-2 if j%2 else 2),236+j*14,11-j*.65,11,h)]
  p += [ell(x,322,5,4,tr)]
 elif st=='pigtails':
  for x in ([140] if side else [140,300]):p += [ell(x,199,18,31,h),ell(x,170,8,5,'#b65d4a')]
 elif st=='pony':
  x=141 if not back else 263
  p += [ell(x,194,19,43,h),ell(x,161,8,5,tr)]
 return ''.join(p)
def cap(c,view,ell,rect,line):
 h=c['hair'];tr=c['trim'];st=c.get('style','sidepart');female=c['lashes'];side=view=='profile';back=view=='back';p=[]
 # Match cap width to head identity, rather than using a single oversized cap.
 rx=69 if c['head']=='tall' else (83 if c['head']=='wide' else 78)
 l=220-rx;r=220+rx;top=94 if c['head']=='tall' else 103
 def path(d,fill=h,stroke=INK):return f'<path d="{d}" fill="{fill}" stroke="{stroke}"/>'
 if back:
  if c['head']=='square':p += [rect(145,107,150,157,34,h)]
  else:p += [ell(220,184 if c['head']!='wide' else 190,rx,88 if c['head']=='tall' else 79,h)]
  if c.get('veil'):
   p += [ell(220,178,rx+3,78,c['cloth']),f'<path d="M{l+8} 181 Q{l+6} {top+4} 220 {top} Q{r-6} {top+4} {r-8} 181" fill="none" stroke="{tr}"/>']
  p += [hair(c,view,ell,rect,line)]
  return ''.join(p)
 # Continuous rounded crown, with a single lower fringe boundary.
 if st in ('sidepart','pony'):
  lower=f'Q{r-12} 159 247 146 Q211 175 {l+9} 159'
 elif st in ('middlepart','braid'):
  lower=f'Q263 169 220 144 Q181 170 {l+8} 157'
 elif st in ('crop','pigtails'):
  lower=f'Q{r-9} 150 {r-23} 151 Q259 162 245 151 Q229 164 214 152 Q196 163 182 152 Q164 161 {l+6} 151'
 elif st=='waves':lower=f'Q{r-5} 157 274 149 Q253 161 239 144 Q211 157 199 145 Q168 163 {l+5} 154'
 elif st=='sweep':lower=f'Q265 148 234 140 Q201 163 {l+5} 157'
 elif st=='receding':lower=f'Q{r-10} 146 270 141 Q239 156 213 143 Q176 155 {l+7} 166'
 else:lower=f'Q220 157 {l+5} 153'
 p += [path(f'M{l} 161 Q{l-4} {top-6} 220 {top-8} Q{r+5} {top-6} {r} 154 {lower} Z')]
 # Connected temporal-to-nape panel, not just a floating bun below a cap.
 if side:
  edge=176 if female else 164
  bottom=237 if female else 206
  p += [path(f'M{l+2} 145 Q{l-7} 185 {l+8} {bottom} Q{l+21} {bottom+5} {edge} {bottom-2} Q{edge-10} 201 {edge+3} 161 Z')]
  # Fill joins without a black seam between cap and side panel.
  p += [path(f'M{l+4} 141 Q{l+17} 140 {edge+5} 153 L{edge} 173 Q{l+14} 164 {l+3} 173 Z',h,'none')]
 else:
  # Both temples run down to the ears; no bare-skin stripe under the cap edges.
  for flip in (False,True):
   transform=' transform="translate(440 0) scale(-1 1)"' if flip else ''
   p += [f'<g{transform}>'+path(f'M{l+2} 144 Q{l-3} 175 {l+8} 195 Q{l+13} 199 {l+18} 188 L{l+19} 157 Z')+'</g>']
  # Remove interior cap/panel seams using same-colour rounded connector.
  p += [rect(l+5,146,12,21,5,h).replace('/>',' stroke="none"/>'),rect(r-17,146,12,21,5,h).replace('/>',' stroke="none"/>')]
 # Sparse part/comb line, not outlines around every hair primitive.
 if st in ('sidepart','pony'):
  p += [f'<path d="M234 {top+2} Q224 128 219 150" stroke="#574e47" fill="none" stroke-width="1.5"/>']
 elif st in ('middlepart','braid'):
  p += [line(220,top,220,141,'#574e47',1.5)]
 elif st=='receding':p += [f'<path d="M183 128 Q225 106 266 118" stroke="#aaa8a2" fill="none" stroke-width="1.5"/>']
 elif st=='waves':p += [f'<path d="M170 136 Q187 115 204 132 Q224 111 244 129" stroke="#514941" fill="none" stroke-width="1.5"/>']
 if st=='pigtails':p += [rect(264,146,16,5,2,'#b65d4a')]
 if st=='pony':p += [rect(158,149,14,5,2,tr)]
 if c.get('veil'):
  p += [path(f'M{l-5} 180 Q{l-8} {top-15} 220 {top-17} Q{r+9} {top-15} {r+5} 180 L{r-5} 170 Q{r-5} {top-4} 220 {top-5} Q{l+5} {top-4} {l+5} 170 Z',c['cloth']),f'<path d="M{l} 173 Q{l-2} {top-10} 220 {top-11} Q{r+2} {top-10} {r} 173" stroke="{tr}" fill="none"/>']
 return ''.join(p)
