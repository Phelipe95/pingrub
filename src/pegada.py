"""Pegada preta pisada na terra -> seletor do menu. Gera em 8x e reduz."""
from common import *
import sys
from PIL import Image
H,WD=1472,1600                         # 8x de 184x200 (4K) / 16x de 92x100 (1080p)
def desenha(K):
  # K: escala da textura (maior = relevo mais grosso, legivel em tela 1080p)
  rng=np.random.default_rng(23)
  y,x=np.mgrid[0:H,0:WD].astype(np.float32); S=H/2*.985
  x=(x-WD*.47)/S; y=(y-H*.512)/S
  def noise(s,tex=True): s=s*(K if tex else 1); n=G(rng.standard_normal((H,WD)).astype(np.float32),s); return n/n.std()
  def warp(v,a): return v+a
  wx=noise(26)*.010+noise(9)*.005; wy=noise(26)*.010+noise(9)*.005
  px,py=x+wx,y+wy
  def cap(ax,ay,bx,by,r0,r1,k=0,n=0):
      dx,dy=bx-ax,by-ay; t=np.clip(((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy),0,1)
      r=r0+(r1-r0)*t+k*np.cos(t*np.pi*2*n)
      return np.hypot(px-ax-t*dx,py-ay-t*dy)-r,t
  def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
  heel,_=cap(0,.68,0,.46,.235,.27)
  c,tc=cap(0,.38,.0,-.44,.185,.160,-.022,3)
  l,tl=cap(-.09,.46,-.60,-.12,.165,.140,-.02,3)
  r,tr=cap(.09,.46,.60,-.12,.165,.140,-.02,3)
  flesh=smin(smin(smin(heel,c,.10),l,.07),r,.07)
  claws=np.minimum.reduce([cap(0,-.685,.005,-.93,.085,.012)[0],cap(-.765,-.31,-.885,-.475,.075,.012)[0],cap(.765,-.31,.885,-.475,.075,.012)[0]])
  sdf=np.minimum(flesh,claws)
  # borda irregular de terra
  edge=sdf+noise(14)*.008+noise(5)*.007+noise(2.4)*.005
  inside=1-ss(edge,-.006,.006)
  # relevo: fundo afundado, almofadas, dobras dos dedos, rachaduras, graos
  depth=-np.clip(-sdf,0,.12)/.12*1.5
  folds=sum(np.exp(-(((t*3+.5)%1-.5)/.07)**2)*np.exp(-(np.maximum(d+.1,0)/.05)**2)*(t>.12)*(t<.96) for d,t in((c,tc),(l,tl),(r,tr)))
  ridge=lambda s:1-np.clip(np.abs(noise(s))/.16,0,1)
  crack=np.maximum(ridge(30)*ss(noise(40),-.3,.8),ridge(16)*ss(noise(30),.3,1.2)*.8)
  grain=noise(3)*.5+noise(6)*.6+noise(12)*.6
  clod=ss(noise(8)+.5*noise(16),1.0,1.9)
  hgt=depth*1.0+folds*.55+grain*.085-crack*.6+clod*.40
  # beirada de terra empurrada para fora + torroes soltos
  rim=np.exp(-((edge-.028)/.022)**2)
  lump=noise(7)*.7+noise(13)*.7+noise(3.2)*.3
  rima=ss(rim*1.75+lump*.42-.95,0,.22)*(edge>-.01)
  crumb=ss(noise(6.5)+.4*noise(3)-1.75-np.clip(sdf-.03,0,1)*13,0,.25)*(sdf>.02)
  out=np.maximum(rima,crumb)*(1-inside)
  hgt=np.where(inside>.5,hgt,.25+lump*.22+rim*.3)
  hs=G(hgt.astype(np.float32),1.6)*34*K
  gx=cv2.Sobel(hs,5,1,0)/8; gy=cv2.Sobel(hs,5,0,1)/8
  nz=1/np.sqrt(gx*gx+gy*gy+1); dif=np.clip((-gx*-.62+-gy*-.62)*nz*1.0+nz*.48,0,1.6)
  v=5+dif**1.7*88; v*=1-.45*crack*inside
  v=np.where(inside>.5,v*(.72+.28*ss(-sdf,.0,.05)),v*.80+4)
  v+=ss(dif,.95,1.35)*42                                    # lampejo na crista dos torroes
  rgb=np.clip(v,0,150)[...,None]*np.array([1.06,.93,.82],np.float32)
  al=np.clip(inside+out*.97,0,1)
  # poeira fina ao redor
  dust=ss(noise(2.6)-2.1-np.clip(sdf,0,1)*11,0,.4)*(sdf>.0)*.55; al=np.maximum(al,dust)
  bx=np.minimum.reduce([np.mgrid[0:H,0:WD][1],WD-1-np.mgrid[0:H,0:WD][1],np.mgrid[0:H,0:WD][0],H-1-np.mgrid[0:H,0:WD][0]])
  al=np.where((bx<46)&(sdf>.06),0,al)                       # nada cortado na borda
  return rgb,al
def emit(h,w,rgb,al):
    a=cv2.resize(al.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    p=cv2.resize((rgb*al[...,None]).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)[...,None]
    s=p+(p-G(p,.8))*.5                                    # nitidez no tamanho final
    return np.dstack([np.clip(s,0,255),a*255]).round().clip(0,255).astype(np.uint8)
R={}
for n,K in(('4k',1.25),('1080',2.1)):
    rng=np.random.default_rng(23); R[n]=desenha(K)
for n,h,w in(('1080',92,100),('4k',184,200)): Image.fromarray(emit(h,w,*R[n]),'RGBA').save(W+f'pegada-{n}.png')
big=Image.fromarray(emit(690,750,*R['4k']),'RGBA'); bg=Image.new('RGBA',(1100,700),(216,100,24,255)); bg.alpha_composite(big,(0,5))
for n,xy in(('4k',(780,60)),('1080',(800,300))): bg.alpha_composite(Image.open(W+f'pegada-{n}.png'),xy)
p=Image.open(W+'pegada-1080.png').resize((300,276),0); bg.alpha_composite(p,(760,420)); bg.save(W+'pegada-prev.png')
