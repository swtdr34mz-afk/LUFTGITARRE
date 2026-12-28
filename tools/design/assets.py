"""The plugin's pictures from the renders of scene.py: assets.py DIR ../../res/gui [SCALE]      (DIR: dark.exr lit.exr sel0..4.exr smoke.npy)
panel.jpg: at rest, with everything that is written on it; lit.jpg: the same with everything alight; ground.png: where the ground is open (there the smoke drifts); smoke.jpg: its 96 pictures, 12 x 8;
smokelight.png: the light it stands in; sel0..4.png: the pickup switch. What turns or changes (figures, names of the patterns, display) is drawn by the plugin."""
import sys,os,math,re,numpy as np,cv2,OpenEXR
from PIL import Image,ImageDraw,ImageFont
D,OUT=sys.argv[1],sys.argv[2]; K=float(sys.argv[3]) if len(sys.argv)>3 else 2.; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); import maps as Q; F=H_+'/fonts/'; W,H=round(1500*K),round(960*K); S=3 if K<1.5 else 2; k=S*K; os.makedirs(OUT,exist_ok=True)
load=lambda n:OpenEXR.File(f'{D}/{n}.exr').channels()['RGBA'].pixels.astype('f4')
src=open(H_+'/scene.py').read(); g_=lambda n:eval(re.search(r'\b'+n+r'=(\([^)]*\)|\[[^\]]*\]|[\d.]+)',src)[1]); KX=[112+172*i for i in range(7)]; KY=g_('KY'); STRIP=g_('STRIP'); GKN=g_('GKN'); FIELD,FX0,SZ,PZ,SKIRT=[g_(n) for n in('FIELD','FX0','SZ','PZ','SKIRT')]; LAMPY=(744,773,802,831,860)
T,DIST=math.radians(13),34.; ct,s_=math.cos(T),math.sin(T)
def U(px,py,h=0.): a,b=(px-750)/(100*DIST),(480-py)/(100*DIST); d=(a,s_+b*ct,-ct+b*s_); t=(h-ct*DIST)/d[2]; return a*t,-s_*DIST+d[1]*t
def P(x,y,h): v=(x,y+s_*DIST,h-ct*DIST); dep=v[1]*s_-v[2]*ct; return 750+100*DIST*x/dep,480-100*DIST*(v[1]*ct+v[2]*s_)/dep
g0=U(750,(496-130)*.8,0.); G_=lambda x,y,z=0.:P(g0[0]-.8*((750/.8+100)/100)+.008*x,g0[1]+.8*4.96-.008*y,.8*z)      # the guitar's own points -> the panel
SANS='Barlow-SemiBold'; font=lambda s,n=SANS:ImageFont.truetype(F+n+'.ttf',max(4,int(round(s*k)))); new=lambda:Image.new('L',(W*S,H*S),0); down=lambda im:cv2.resize(np.asarray(im),(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
def put(im,x,y,t,s,sp=0,anchor='m',w=None):
    if not t: return 0
    d=ImageDraw.Draw(im); f=font(s); a=[d.textlength(q,font=f)+sp*k for q in t]; a[-1]-=sp*k; tot=sum(a)
    if w and tot>w*k: return put(im,x,y,t,s*w*k/tot,sp*w*k/tot,anchor)
    X=x*k-(tot/2 if anchor=='m' else 0); b=f.getbbox('H'); oy=(b[1]+b[3])/2
    for q,v in zip(t,a): d.text((X,y*k-oy),q,font=f,fill=255); X+=v
    return tot/k
Gs=lambda a,s:cv2.GaussianBlur(a,(0,0),s) if s<12 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,(max(1,a.shape[1]//4),max(1,a.shape[0]//4)),interpolation=cv2.INTER_AREA),(0,0),s/4),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
sh=lambda m,dy,dx:cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(m.shape[1],m.shape[0]))
fib=Q.field((H,W),5*K,5*K,3,3).astype('f4'); wear=Q.field((H,W),2.2*K*3,2.2*K*3,8,3).astype('f4'); yy,xx=np.mgrid[0:H,0:W].astype('f4'); grain=np.random.default_rng(2).normal(size=(H,W,1)).astype('f4')*.0032
aces=lambda z:np.clip((z*(2.51*z+.03))/(z*(2.43*z+.59)+.14),0,1)**(1/2.2); ux,uy=(xx+.5)/W-.5,(yy+.5)/H-.5; vig=1-.34*Q.st(.42,.95,np.sqrt(ux**2*1.1+uy**2*1.05)*1.35)[...,None]
def bloom(z): m=cv2.resize(np.minimum(np.maximum(z-.75,0),5.),(max(1,int(W/(4*K))),max(1,int(H/(4*K)))),interpolation=cv2.INTER_AREA); b=sum(w*cv2.GaussianBlur(m,(0,0),q) for q,w in ((1.4,.16),(5,.13),(16,.10),(42,.06))); return cv2.resize(b.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
show=lambda z,bl,v:aces(1.10*np.maximum((z+bl)*v,0)**1.06)
save=lambda im,n,q=91:Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1')).save(OUT+'/'+n,**(dict(quality=q,subsampling=0) if n.endswith('jpg') else {}))
FOIL=np.array([.92,.66,.30],'f4')
# ---------------------------------------------------------------- what is written
foil,pearl,cap=new(),new(),new(); GROUPS=(('HAND',0,2,0),('GROOVE',3,4,0),('PEDALS',5,6,0),('AMP',0,3,1),('SPACE',4,6,1)); NAMES=('FRET','NOISE','VIBRATO','HUMAN','SWING','SQUEEZE','DRIVE','GAIN','BASS','MIDDLE','TREBLE','CHORUS','DELAY','HALL'); TIT=(655,802)
for t,a,b,row in GROUPS:
    x0,x1=KX[a]-60,KX[b]+60; m=(x0+x1)/2; w=put(foil,m,TIT[row],t,12.5,3.2)/2+12; d=ImageDraw.Draw(foil); [d.rectangle([p*k,(TIT[row]-.45)*k,q*k,(TIT[row]+.45)*k],fill=150) for p,q in ((x0,m-w),(m+w,x1))]
for i,t in enumerate(NAMES): x,y=U(KX[i%7],KY[i//7],PZ); a,b=P(x,y,PZ+.010+.80*.42); put(cap,a,b,t,13.2,.35,'m',52)
for (x,y),t in zip(GKN,('VOLUME','TONE','MUTE')): a,b=G_(x,y,.096+.386); put(cap,a,b,t,10.2,.2,'m',32)
LOW=('OPEN','MUTE','','','DEAD','SLIDE','RING','STOP','DOWN','UP','KNOCK','SCRATCH'); KEYS=('C0','C#0','','','E0','F0','F#0','G0','G#0','A0','A#0','B0')
for i in range(12): x,_=U(FX0+FIELD*(i+.5),614,SZ); y=U(0,614,SZ)[1]; a,b=P(x,y,SZ+.007); put(pearl,a,b-5.6,LOW[i],16,.9,'m',84); put(pearl,a,b+10.4,KEYS[i],11.5,.6)
for y,t in zip(LAMPY,('DOUBLE','SOLO','MPE','SPREAD','LOW KEYS')): put(foil,1281,y,t,16.5,1.4,'l')
HOLD=(1389,860); put(foil,HOLD[0]+19,HOLD[1],'HOLD',16.5,1.4,'l')
tag=Image.open(H_+'/../../res/swtdr34mz-tag.png').convert('RGBA').split()[3]; w=int(196*k); tag=tag.resize((w,int(tag.height*w/tag.width)),Image.LANCZOS); foil.paste(tag,(int(1350*k-w/2),int(908*k-tag.height/2)))
foil,pearl,cap=down(foil),down(pearl),down(cap)
def write(z,lit):
    for i in (2,3): x,_=U(FX0+FIELD*(i+.5),614,SZ); a,b=P(x,U(0,614,SZ)[1],SZ); z=z*(1-.80*((1-Q.st(53,57,np.abs(xx/K-a)))*(1-Q.st(19,23,np.abs(yy/K-b))))[...,None])      # harmonic and tremolo: not yet, two dark inlays without a name
    lum=Gs(z.max(-1),14*K); L=(.42+.9*lum/(lum+.22))[...,None]; e=np.clip(sh(foil,-1.0*K,-.8*K)-foil,0,1)[...,None]; z=z*(1-.6*e); m=(foil*np.clip(1-.5*np.clip(wear-1.2,0,1)+.05*fib,0,1))[...,None]; z=z*(1-m)+m*FOIL*(1+.10*fib[...,None])*L*1.45
    m=cap[...,None]; z=z*(1-.90*m)+m*z*np.array([.34,.17,.07],'f4')*.8; e=np.clip(sh(cap,.9*K,.7*K)-cap,0,1)[...,None]; z=z*(1+.22*e); e=np.clip(sh(cap,-.6*K,-.5*K)-cap,0,1)[...,None]; z=z*(1-.20*e)      # engraved and rubbed with brown
    m=pearl[...,None]; ink=np.array([.0050,.0044,.0040],'f4'); return z*(1-.95*m)+ink*.95*m*(1. if not lit else 1.6)
# ---------------------------------------------------------------- the smoke in its light
SX0,SY0,SW,SH=440,0,1060,582; smoke=np.load(D+'/smoke.npy') if os.path.exists(D+'/smoke.npy') else np.zeros((96,291,530),'f4')
def light(yy,xx):      # what falls on it: the sign, a little window light from the left
    n=np.exp(-(np.maximum(np.abs(xx-1205)-235,0)/170)**2-(np.maximum(np.abs(yy-105)-40,0)/150)**2); n2=np.exp(-((xx-1205)/520)**2-((yy-120)/420)**2); w=np.exp(-((xx-520)/520)**2-((yy+20)/420)**2); f=1-.75*Q.st(470,582,yy); return ((.62*n+.26*n2)[...,None]*np.array([.16,1.,.60])+(.070+.26*w)[...,None]*np.array([.80,.92,1.]))*f[...,None]
def behind(i=0):
    z=np.zeros((H,W,3),'f4'); a,b=slice(round(SY0*K),round((SY0+SH)*K)),slice(round(SX0*K),W); d=cv2.resize(smoke[i],(b.stop-b.start,a.stop-a.start),interpolation=cv2.INTER_CUBIC); z[a,b]=np.clip(d,0,1.2)[...,None]*light(yy[a,b]/K,xx[a,b]/K); return z*.62
def calm(z,x0=841,y0=100,x1=892,y1=112):      # a stray reflex on the horn: the lacquer above and below it goes on
    a,b,c,d=(round(v*K) for v in(y0,y1,x0,x1)); t=np.linspace(0,1,b-a,dtype='f4')[:,None,None]; up,lo=z[a-int(2*K):a,c:d].mean(0)[None],z[b:b+int(2*K),c:d].mean(0)[None]; z=z.copy(); z[a:b,c:d]=up*(1-t)+lo*t; return z
def onemore(z):      # HOLD came later than the scene: its lamp is the one of LOW KEYS once more
    r=13; a=[slice(round((v-r)*K),round((v-r)*K)+round(2*r*K)) for v in (860,1262,HOLD[1],HOLD[0])]; y,x=np.mgrid[-1:1:(a[0].stop-a[0].start)*1j,-1:1:(a[1].stop-a[1].start)*1j]; m=(1-Q.st(.62,.98,np.hypot(x,y)))[...,None].astype('f4'); z=z.copy(); z[a[2],a[3]]=z[a[2],a[3]]*(1-m)+z[a[0],a[1]]*m; return z
def picture(n,lit):
    q=load(n); z,a=onemore(calm(q[...,:3])),np.clip(q[...,3:],0,1); z=write(z,lit); return z,a
z,a=picture('dark',False); bl=bloom(z); full=show(z+behind(0)*(1-a),bl,vig)+grain; bare=show(z,bl,vig)+grain; save(full,'whole.jpg'); save(bare,'panel.jpg'); g=1-a[...,0]; g[round(SH*K):]=0; save(g[:round(SH*K)],'ground.png')
l,_=picture('lit',True); save(show(l,bloom(l),vig)+grain,'lit.jpg')
n=len(smoke); at=np.zeros((8*291,12*530),'f4')
for i in range(n): at[(i//12)*291:(i//12)*291+291,(i%12)*530:(i%12)*530+530]=smoke[i]
save(np.clip(at/1.1,0,1)**.75,'smoke.jpg',80); yy_,xx_=np.mgrid[0:73,0:133].astype('f4'); c=light(yy_*8+4,xx_*8+4+SX0); save(np.clip(c,0,1)**.5,'smokelight.png')
SEL=(302,442,92,84)
for i in range(5):
    if os.path.exists(f'{D}/sel{i}.exr'): q=load('sel%d'%i)[...,:3]; b=tuple(slice(round(u*K),round((u+v)*K)) for u,v in ((SEL[1],SEL[3]),(SEL[0],SEL[2]))); q=q[:b[0].stop-b[0].start,:b[1].stop-b[1].start]; c=show(q,bl[b],vig[b]); h,w=c.shape[:2]; y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))/(7*K); save(np.dstack([c,np.clip(e,0,1)]),'sel%d.png'%i)
# ---------------------------------------------------------------- where things are, for the plugin
f2=lambda v:'%.1ff'%v; row=lambda L:'{ '+', '.join('{ %s, %s }'%(f2(a),f2(b)) for a,b in L)+' }'
caps=[P(*U(KX[i%7],KY[i//7],PZ),PZ+.010+.80*.42) for i in range(14)]; open(H_+'/../../src/Places.h','w').write('''/* Where things are on the panel: written by tools/design/assets.py from the scene, do not edit */
#pragma once
namespace places {
struct At { float x, y; };
constexpr At KNOB[14] = %s;      /* the middle of the ring */
constexpr At CAP[14] = %s;       /* the middle of the cap's top */
constexpr At GKNOB[3] = %s, GCAP[3] = %s;      /* on the guitar: the skirt, the cap */
constexpr At BLOCK[12] = %s; constexpr At PICK[5] = %s; constexpr float STEP0 = %s, STEPX = 21, STEPY = %s;
}
'''%(row([(KX[i%7],KY[i//7]) for i in range(14)]),row(caps),row([G_(x,y,.105) for x,y in GKN]),row([G_(x,y,.096+.386) for x,y in GKN]),row([P(U(FX0+FIELD*(i+.5),614,SZ)[0],U(0,614,SZ)[1],SZ) for i in range(12)]),row(g_('PICKS')),f2(806),f2(446)))
print({n:os.path.getsize(OUT+'/'+n)//1000 for n in sorted(os.listdir(OUT))})
