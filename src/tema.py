"""Monta as pastas do tema (1080p e 4K) a partir da arte."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import shutil,json,sys
OUT=os.path.join(HERE,'..','tema'); U='/usr/share/fonts/truetype/ubuntu/'
ESTILOS=dict(
 laranja=dict(pasta='pingrub',arte='arte4k.png',pegada='pegada-',ttf='UbuntuSans[wdth,wght].ttf',fonte='UbuntuSans.ttf',cor=(255,247,238),titulo=(255,252,249),
   rodape=(255,243,232),fundo='#d86418',item='#fff7ee',barra=(255,225,200,90),tempo=(18,13,10,255),term=(16,12,10,238),brilho=None,corpo=45))
A=np.load(W+'ref-base.png.up.npy')
a=ss(G(A[...,2],1.0),95,165); y0,y1,x0,x1=[int(v*1.92) for v in(95,262,80,790)]   # titulo: recortado da imagem original
m=np.zeros((CH,CW),np.float32); m[y0:y1,x0:x1]=a[y0:y1,x0:x1]
def fonte(E,px,peso):
    f=ImageFont.truetype(U+E['ttf'],px); f.set_variation_by_axes([peso if b'eight' in e['name'] else 100 for e in f.get_variation_axes()]); return f
def cena(E):
    art=cv2.imread(W+E['arte'])[:,:,::-1].astype(np.float32)
    if E['brilho']:
        g=np.clip(G(m,10)*.55+G(m,42)*.75,0,1)[...,None]; art=art+g*np.array(E['brilho'],np.float32)*.62
    art=art*(1-m[...,None])+np.array(E['titulo'],np.float32)*m[...,None]
    im=Image.fromarray(np.clip(art+.5,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); c=E['rodape']
    f=fonte(E,50 if not E['brilho'] else 47,600); x=174
    for s_ in(1,-1):                                      # setas (a fonte nao tem os glifos)
        cx,mid=x+11,2012; d.line((cx,mid-17,cx,mid+17),fill=c,width=5)
        d.line((cx-10,mid-s_*7,cx,mid-s_*18,cx+10,mid-s_*7),fill=c,width=5,joint='curve'); x+=30
    x+=12; ts=('SELECT','ENTER BOOT','E EDIT','C CONSOLE')
    vao=78 if not E['brilho'] else (1390-x-sum(f.getlength(t) for t in ts))/3
    for t in ts: d.text((x,2030),t,font=f,fill=c,anchor='ls'); x+=f.getlength(t)+vao
    return im
def theme(k,hd,E):
    p=lambda v:str(int(round(v*k)))
    return f'''# PinGRUB - {"rotulos em imagem (Secure Boot)" if hd else "tema basico / reserva"}
title-text: ""
desktop-image: "background.png"
desktop-image-scale-method: "stretch"
desktop-color: "{E['fundo']}"
terminal-box: "terminal_box_*.png"
terminal-border: "0"
terminal-left: "4%"
terminal-top: "6%"
terminal-width: "92%"
terminal-height: "88%"

+ boot_menu {{
  left = 4%-{p(16)}
  top = 36%+{p(5)}
  width = 45%
  height = 52%
  item_font = "Unifont Regular 16"
  item_color = "{E['item']}"
  selected_item_color = "{E['item']}"
  item_height = {p(92)}
  item_padding = 0
  item_spacing = 0
  icon_width = {p(740) if hd else 0}
  icon_height = {p(92) if hd else 0}
  item_icon_space = {p(3000) if hd else p(8)}
  selected_item_pixmap_style = "select_*.png"
  scrollbar = false
}}

+ progress_bar {{
  id = "__timeout__"
  left = 4%+{p(10)}
  top = 88%+{p(8)}
  width = 32%-{p(4)}
  height = {p(28)}
  show_text = false
  text = ""
  font = "Unifont Regular 16"
  bar_style = "barra_*.png"
  highlight_style = "tempo_*.png"
}}
'''
def monta(E):
  im=cena(E)
  for suf,k,size,peg in(('1080p',1,(1920,1080),'1080'),('4k',2,(3840,2160),'4k')):
    o=os.path.join(OUT,E['pasta']+'-'+suf); shutil.rmtree(o,ignore_errors=True); os.makedirs(o+'/icons'); os.makedirs(o+'/fonte')
    (im if k==2 else im.resize(size,Image.LANCZOS)).save(o+'/background.png')
    pg=Image.open(W+E['pegada']+peg+'.png'); sw=Image.new('RGBA',(pg.width+8*k,pg.height),(0,0,0,0)); sw.paste(pg,(0,0)); sw.save(o+'/select_w.png')
    for nb in('barra','tempo'):                           # linha fina centrada numa faixa transparente
        b=np.zeros((28*k,4,4),np.uint8); b[12*k:16*k]=E[nb]; Image.fromarray(b,'RGBA').save(o+f'/{nb}_c.png')
    Image.new('RGBA',(4,92*k),(0,0,0,0)).save(o+'/select_c.png')
    Image.new('RGBA',(8,8),E['term']).save(o+'/terminal_box_c.png')
    shutil.copyfile(U+E['ttf'],o+'/fonte/'+E['fonte'])
    json.dump(dict(largura=740*k,altura=92*k,corpo=E['corpo']*k,fonte=E['fonte'],cor=E['cor'],brilho=E['brilho']),open(o+'/rotulos.json','w'))
    open(o+'/theme.txt','w').write(theme(k,0,E)); open(o+'/theme-hd.txt','w').write(theme(k,1,E))
for n in sys.argv[1:] or ESTILOS: monta(ESTILOS[n])
