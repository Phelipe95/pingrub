import numpy as np, cv2, os
from scipy import ndimage as ni
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.expanduser('~/.cache/pingrub/w/')
CW,CH=3840,2160
def load(n): return cv2.imread(os.path.join(HERE,n))[:,:,::-1].astype(np.float32)
def save(n,a): cv2.imwrite(n,np.clip(a+.5,0,255).astype(np.uint8)[:,:,::-1] if a.ndim==3 else np.clip(a*255+.5,0,255).astype(np.uint8))
def G(a,s): return cv2.GaussianBlur(a,(0,0),s)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lum(a): return a@np.array([.299,.587,.114],np.float32)
def shock(a,n=3,s=1.6,k=.35):
    """Shock filter: aperta o traco depois de ampliar, sem inventar formas."""
    for _ in range(n):
        g=G(lum(a),s); gx=cv2.Sobel(g,5,1,0);gy=cv2.Sobel(g,5,0,1)
        m=np.sqrt(gx*gx+gy*gy)+1e-3; gx/=m; gy/=m
        gxx=cv2.Sobel(g,5,2,0);gyy=cv2.Sobel(g,5,0,2);gxy=cv2.Sobel(g,5,1,1)
        e=gx*gx*gxx+2*gx*gy*gxy+gy*gy*gyy
        c=-np.tanh(e/3)[...,None]
        di=cv2.dilate(a,np.ones((3,3)));er=cv2.erode(a,np.ones((3,3)))
        a=a+k*(np.where(c>0,(di-a)*c,(a-er)*c))
    return a
def up(a):
    b=cv2.resize(a,(CW,CH),interpolation=cv2.INTER_LANCZOS4)
    return np.clip(shock(np.clip(b,0,255)),0,255)
def polybg(img,bgmask,deg=3):
    """Ajusta o fundo laranja com um polinomio suave (remove texto e manchas)."""
    h,w=bgmask.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); x=x/w*2-1;y=y/h*2-1
    T=[x**i*y**j for i in range(deg+1) for j in range(deg+1-i)]
    ys,xs=np.nonzero(bgmask); sel=np.random.default_rng(0).choice(len(ys),60000,False)
    A=np.stack([t[ys[sel],xs[sel]] for t in T],1); B=img[ys[sel],xs[sel]]
    c=np.linalg.lstsq(A,B,rcond=None)[0]
    return sum(t[...,None]*c[i] for i,t in enumerate(T)).astype(np.float32)
def segment(img,x0):
    """x0: coluna a partir da qual existe o personagem. Retorna alpha 0..1 e o fundo."""
    R,Gc,B=img[...,0],img[...,1],img[...,2]
    bglike=(R>150)&(R-B>115)&(Gc<R*.62)
    lab,n=ni.label(bglike); cnt=np.bincount(lab.ravel()); cnt[0]=0
    bgm=np.isin(lab,np.nonzero(cnt>2500)[0])
    core=ni.binary_erosion(bgm,iterations=6); core[:, :x0]&=True
    bg=polybg(img,core)
    fg=~bgm; fg[:,:x0]=False
    lab,n=ni.label(fg); cnt=np.bincount(lab.ravel()); cnt[0]=0
    fg=lab==cnt.argmax(); 
    return fg,bg,bgm
