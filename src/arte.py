"""PinGRUB - monta a arte 4K: corpo/cabeca da ref-base, luz e pes da ref-luz."""
from common import *
Y,X=np.mgrid[0:CH,0:CW].astype(np.float32)
def cached(n):
    p=W+n+'.up.npy'
    if os.path.exists(p): return np.load(p)
    a=up(load(n)).astype(np.float32); np.save(p,a); return a
A=cached('ref-base.png'); B=cached('ref-luz.png')
fa,bgA,_=segment(A,int(950*1.92)); fb,bgB,_=segment(B,1080*2)
# cabeca: elipse com o contorno da cabeca (coords da imagem 2000px)
def ell(cx,cy,rx,ry): return np.sqrt(((X/1.92-cx)/rx)**2+((Y/1.92-cy)/ry)**2)
head=1-ss(ell(1361,135,100,83),.985,1.03)
head*=((Y/1.92<222)).astype(np.float32)
fa|=(ell(1361,135,90,74)<1)
# --- regioes branca / preta
LA=lum(A); LB=lum(B)
neck=(G(LA,1.2)>80)&(Y/1.92>172)&(ell(1345,165,52,33)>1)
head*=1-G(neck.astype(np.float32),1.2)
def white(L,fg,thr=105,s=9):
    m=(G(L,s)>thr)&fg; m=ni.binary_closing(m,iterations=14)
    lab,n=ni.label(m); c=np.bincount(lab.ravel()); c[0]=0
    return ni.binary_fill_holes(lab==c.argmax())
wa=white(LA*(1-head),fa,88,6); wa|=ni.binary_dilation(wa,iterations=50)&(G(LA,2.5)>92)&fa&(Y/1.92>172)&(Y/1.92<760)&(head<.5); wb=white(LB,fb)
satB=B.max(2)-B.min(2)
pinkB=(G(satB,5)>55)&fb
da=fa&~wa&(head<.02); db=fb&~ni.binary_dilation(wb,iterations=10)&~pinkB&(Y>440)&(Y<1900)
save(W+'masks.png',cv2.resize(np.stack([wa*255.,da*255.,head*255.],2).astype(np.float32),(1920,1080)))
def nblur(v,m,s):
    m=m.astype(np.float32); return G(v*m,s)/(G(m,s)+1e-3)
def match(v,m,ref,refm):
    """transfere a distribuicao tonal de ref -> v"""
    q=np.linspace(0,100,256); a=np.percentile(v[m],q); b=np.percentile(ref[refm],q)
    a=np.maximum.accumulate(a+np.arange(256)*1e-4); return np.interp(v,a,b).astype(np.float32)
# --- PRETO: relevo + luz vinda do alto/esquerda + tons neutros da ref-luz
base=nblur(LA,da,14); det=LA-nblur(LA,da,7)
big=nblur(LA,da,90); form=(base-big)                       # volume de cada musculo
gx=cv2.Sobel(nblur(LA,da,20),5,1,0)/8; gy=cv2.Sobel(nblur(LA,da,20),5,0,1)/8
relief=(gx*.6+gy*.8)                                      # >0: face virada p/ luz
sd=lambda v:v/(v[da].std()+1e-6)
score=sd(form)*1.0+sd(relief)*.55+sd(det)*.85+sd(big)*.25
dark=match(score,da,LB,db)
dark=.82*dark+.18*np.clip((LA-12)*1.5,0,160)
ink=ss(LA,10,34); dark*=.25+.75*ink                       # traco original preservado
# brilho especular hachurado, so no topo dos musculos
sp=sd(form)+sd(relief)*.8; t1,t2=np.percentile(sp[da],[86,99.3])
spec=ss(sp,t1,t2)*np.clip(.55+.5*sd(det),0,1.3)
dark+=spec*70; dark=215*np.tanh(dark/215)
# --- BRANCO: mesma luz, sombras em sepia claro em vez de azul/roxo
detw=LA-nblur(LA,wa,8)
wv=match(LA+detw*.5,wa,LB,wb&~ni.binary_dilation(~wb,iterations=3)); wv=.45*wv+.55*LA
t=ss(G(LA,2),216,240)*ss(LA,205,232); wv=wv*(1-t)+(246+(LA-244)*.25)*t
ramp=[]; bins=np.arange(0,261,20); wbe=ni.binary_erosion(wb,iterations=8)
for i in range(13):
    m=wbe&(LB>=bins[i])&(LB<bins[i+1]); c=np.median(B[m],0) if m.sum()>200 else None
    ramp.append((bins[i]+10,c))
xs=[r[0] for r in ramp if r[1] is not None]; cs=np.array([r[1] for r in ramp if r[1] is not None])
whitec=np.stack([np.interp(wv,xs,cs[:,k]) for k in range(3)],2)
whitec*= (wv/np.maximum(lum(whitec),1))[...,None]**.8
darkc=np.stack([dark*1.0,dark*.985,dark*.965],2)
w=G(wa.astype(np.float32),2.2)[...,None]
body=darkc*(1-w)+whitec*w
# --- luz de contorno (filete claro por dentro do traco externo)
d=cv2.distanceTransform(fa.astype(np.uint8),cv2.DIST_L2,5); ds=G(d,3)
nx=-cv2.Sobel(ds,5,1,0);ny=-cv2.Sobel(ds,5,0,1); nm=np.hypot(nx,ny)+1e-3; nx/=nm;ny/=nm
face=ss(-(nx*.75+ny*.66),-.25,.75)                        # virado para cima/esquerda
rng=np.random.default_rng(7); nz=G(rng.standard_normal((CH,CW)).astype(np.float32),11); nz/=nz.std()
wid=2.2+1.1*np.clip(nz,-1,1.5)
rim=np.exp(-((d-11)/wid)**2)*face*ss(nz,-1.1,.2)*da*(1-ss(Y,1880,1960))
body=body*(1-rim[...,None]*.8)+np.array([214,208,200],np.float32)*rim[...,None]*.8
body*=ss(d,1.,7.)[...,None]*.9+.1                         # traco externo preto firme
H=head[...,None]; body=body*(1-H)+A*H                      # cabeca: pixels originais
# --- fundo original limpo + grao fino (evita faixas)
bg=bgA+rng.standard_normal((CH,CW,1)).astype(np.float32)*1.1
# --- PES da ref-luz, recoloridos em laranja
sat=G(satB,2.5); skin=np.maximum(ss(sat,14,32),ss(Y/2,986,996))
claw=np.zeros((CH,CW),np.uint8)
for (ox,oy),ps in [((1150,985),[[(85,430),(150,310),(230,240),(320,215),(355,270),(330,360),(250,400)],
    [(270,510),(330,370),(420,290),(500,305),(550,380),(555,455),(400,480)],
    [(800,555),(860,400),(980,305),(1040,330),(1075,420),(1060,485),(900,530)]]),
   ((1500,1015),[[(110,405),(110,220),(170,130),(240,125),(285,200),(280,270),(180,345)],
    [(1005,490),(900,360),(895,240),(960,150),(1010,160),(1060,250),(1065,370)],
    [(1820,420),(1720,330),(1680,250),(1700,160),(1760,170),(1830,290),(1850,380)]])]:
    for p in ps: cv2.fillPoly(claw,[np.array([((x/12+ox)*2,(y/12+oy)*2) for x,y in p]).round().astype(np.int32)],1)
claw=G(claw.astype(np.float32),1.5)
horn=np.clip((LB-18)*.98,0,215)[...,None]*np.array([1.03,.97,.89],np.float32)
Lf=LB/255.; stops=[0,.12,.3,.5,.62,.78,1]
cols=np.array([[10,6,4],[48,16,4],[140,54,8],[228,106,12],[252,138,26],[255,174,78],[255,228,190]],np.float32)
orange=np.stack([np.interp(Lf,stops,cols[:,k]) for k in range(3)],2).astype(np.float32)
Bf=B*(1-skin[...,None])+orange*skin[...,None]
Bf=Bf*(1-claw[...,None])+horn*claw[...,None]
fbs=ni.binary_opening(fb&~((satB>120)&(LB<115)&(B[...,2]<35)&(B[...,0]>95)),iterations=3)
lab,n=ni.label(fbs); c=np.bincount(lab.ravel()); c[0]=0; fbs=ni.binary_fill_holes(lab==c.argmax())
aB=G(fbs.astype(np.float32),1.3)
db_=cv2.distanceTransform(fbs.astype(np.uint8),cv2.DIST_L2,5)
Bf*=(.12+.88*ss(db_,1.,6.))[...,None]
ratio=np.clip(lum(B)/np.maximum(lum(bgB),1),0,1); out=ni.binary_dilation(fbs,iterations=4)
sh=np.where(out,np.nan,ratio); 
shf=np.where(out,.62,ratio).astype(np.float32); shf=np.where(shf>.975,1,shf)
qa=lambda x,y:((x/2.4+1040)*1.92,(y/2.4+840)*1.92); qb=lambda x,y:((x/2.5+1100)*2,(y/2.5+820)*2)
feet=[dict(a=[qa(95,571),qa(645,551)],b=[qb(140,500),qb(585,480)],cuff=qa(0,409)[1],x=(1060,1320)),
      dict(a=[qa(975,620),qa(1437,620)],b=[qb(1018,570),qb(1388,570)],cuff=qa(0,408)[1],x=(1425,1660))]
res=bg.copy(); shad=np.ones((CH,CW),np.float32); sw=ss(X,1340*1.92,1440*1.92)
comp=np.zeros_like(bg); calpha=np.zeros((CH,CW),np.float32); legcut=np.ones((CH,CW),np.float32)
for i,f in enumerate(feet):
    (ax0,ay0),(ax1,ay1)=f['a']; (bx0,by0),(bx1,by1)=f['b']
    k=(ax1-ax0)/(bx1-bx0); mx=bx0+(X-ax0)/k; my=by0+(Y-(ay0+ay1)/2)/k+((by1-by0)/2)
    xs0,xs1=int(f['x'][0]*1.92),int(f['x'][1]*1.92); seam=int(f['cuff']-26)
    wr=lambda im,mx,my:cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LANCZOS4)
    # casa a silhueta do tornozelo na emenda
    fw=wr(fbs.astype(np.float32),mx,my)>.5
    ra=np.nonzero(fa[seam,xs0:xs1])[0]+xs0; rb=np.nonzero(fw[seam,xs0:xs1])[0]+xs0
    la,ha,lb_,hb=ra.min(),ra.max(),rb.min(),rb.max(); print('pe',i,'escala',round(k,3),la,ha,lb_,hb)
    fall=1-ss(Y,seam+6,seam+95); u=(X-la)/(ha-la)
    X2=X+fall*((lb_-la)*(1-u)+(hb-ha)*u)
    mx2=bx0+(X2-ax0)/k
    C=np.clip(wr(Bf,mx2,my),0,255); al=np.clip(wr(aB,mx2,my),0,1)
    zone=((X>xs0)&(X<xs1)).astype(np.float32); up_=ss(Y+10*nz,seam-12,seam+12)
    comp=comp*(1-(zone*up_)[...,None])+C*(zone*up_)[...,None]; calpha=np.maximum(calpha,al*zone*up_)
    legcut*=1-zone*up_
    s=np.clip(wr(shf,mx,my),0,1); s=np.where(Y>f['cuff']+40,s,1)
    shad=shad*(1-(sw if i else 1-sw))+s*(sw if i else 1-sw)
shad=np.clip(shad,.3,1); shad=1-(1-shad)*ss(X,1850,2050)*(1-ss(X,3560,3760))
res*=(shad[...,None]**np.array([.8,1.1,1.0],np.float32))
aA=G(ni.binary_erosion(fa,iterations=1).astype(np.float32),1.3)
aA=aA*legcut
tot=np.clip(aA+calpha,0,1)
col=(body*aA[...,None]+comp*calpha[...,None])/np.maximum(aA+calpha,1e-3)[...,None]
res=res*(1-tot[...,None])+col*tot[...,None]
np.savez(W+'pinguim4k.npz',col=np.clip(col+.5,0,255).astype(np.uint8),tot=(tot*255+.5).astype(np.uint8),head=(head*255).astype(np.uint8),white=(wa*255).astype(np.uint8))
save(W+'arte4k.png',res); np.save(W+'bg4k.npy',bg)
f=cv2.resize(res,(1920,1080),interpolation=cv2.INTER_AREA); save(W+'arte1080.png',f)
save(W+'z_top.png',res[40:1440,1840:3600]); save(W+'z_feet.png',res[1600:2160,1990:3260])
