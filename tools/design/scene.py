"""The panel: a black guitar in the dark, a neon sign, plectrums (the ground stays open: black with smoke, see assets.py and smoke.py); below it a strip of fingerboard and a top of flamed maple with the knobs.
   python3 scene.py OUTDIR PERCENT SAMPLES WHAT [x y w h [suffix]]      WHAT: dark (nothing lit), lit (everything alight), sel0..sel4 (dark, the pickup switch neck .. bridge)
   1 unit = 100 panel units, camera high above, tilted a little. The guitar has a drawing of its own: model points, 100 = 1 unit of its own, 1 point = .8 panel units (G)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from scipy.interpolate import splprep,splev
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
out,pct,spp,what=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; os.makedirs(out,exist_ok=True); EM=1. if 'lit' in what else 0.; SEL=int(what[3:]) if what.startswith('sel') else 1; fine=pct>70; rnd=random.Random(4); R_=np.random.default_rng(4)
lin=lambda h:tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4))
# ---------------------------------------------------------------- places, also read by assets.py and the plugin (src/Places.h)
KX=[112+172*i for i in range(7)]; KY=(726,878); RING=(.505,.610); SKIRT=.405; CAP=.315; GEMS=19
STRIP=(588,640); FIELD=121.6; FX0=20.4; TOP=(14,646,1486,952); PZ=.36; SZ=.52
PICKS=[(792,516),(912,518),(1031,515),(1150,519),(1269,516)]; PKZ=-.62; PW,PH=1.10,1.07
STEPS=[806+21*i for i in range(32)]; STY=446; STZ=-.70; WIN=((1408,494,142,27),(1408,534,142,27)); DISP=(1350,692,222,42); LAMPS=[(1262,y) for y in (744,773,802,831,860)]
GKN=[(473,627),(410,729),(337,804)]
MINT=(.075,1.,.50); MINTD=(.004,.034,.021); CZ=-1.02
# ---------------------------------------------------------------- materials
def gold(name,ro=(.12,.30),worn=.55,scr=.10,h=None,k=.5,d=.02):      # plated, handled for years: paler where hands go, brown in the corners
    m=M(name); n=m.noise(2.6,det=9,ro=.7); w=m.rng(n,.44,.74,0,worn); sc=m.noise(30,(1,7,1),det=5,ro=.7); s2=m.noise(21,(8,1,1),det=5,ro=.7); nr=m.bump(m.op('ADD',sc,s2),scr,.004); c=m.mix(w,(.93,.60,.19),(.70,.53,.30)); c=m.mix(m.rng(m.noise(11,det=7,ro=.7),.60,.78,0,.45),c,(.34,.17,.050)); m.set(Base_Color=c,Metallic=1.,Roughness=m.rng(m.noise(6,det=8,ro=.68),.3,.72,*ro),Normal=m.bump(h,k,d,nr) if h else nr); return m
GOLD=gold('gold',(.10,.24),.35,.06); GOLDW=gold('goldworn',(.16,.36),.9,.16); GOLDM=gold('goldmatt',(.36,.52),.6,.30); DGOLD=M('goldtief'); DGOLD.set(Base_Color=(.12,.052,.010),Metallic=1.,Roughness=.45)
STEEL=M('steel'); STEEL.set(Base_Color=(.56,.555,.54),Metallic=1.,Roughness=STEEL.rng(STEEL.noise(9,det=6),.3,.7,.14,.34)); BLK=M('black'); BLK.set(Base_Color=(.0045,.0045,.0050),Roughness=.45); VOID=M('void'); VOID.set(Base_Color=(.0012,.0012,.0013),Roughness=.8)
POLE=M('pole'); POLE.set(Base_Color=POLE.mix(POLE.rng(POLE.noise(40,(1,8,1),det=4),.35,.7),(.16,.16,.168),(.40,.40,.41)),Metallic=1.,Roughness=POLE.rng(POLE.noise(30,(9,1,1),det=4),.3,.7,.26,.50),Normal=POLE.bump(POLE.noise(60,(1,14,1),det=3),.20,.004))
def plastic(name,c,c2,ro=(.20,.36),coat=.35,sss=.10,k=.5,sc=3.):
    m=M(name); n=m.noise(sc,det=7,ro=.62); m.set(Base_Color=m.mix(m.rng(n,.38,.72,0,k),c,c2),Roughness=m.rng(m.noise(8,det=7),.3,.7,*ro),Subsurface_Weight=sss,Subsurface_Radius=(.05,.035,.02),Coat_Weight=coat,Coat_Roughness=.10,Normal=m.bump(m.noise(90,det=3),.035,.003)); return m
WHITE=plastic('white',lin('cbcabd'),lin('bdbbac'),(.10,.20),.7,.04); COVER=plastic('cover',lin('dfd0b6'),lin('d0bd9c'),(.16,.30),.5,.14); COVERD=plastic('coverrim',lin('c2a87e'),lin('ad9064'),(.22,.36),.4,.12); TIP=plastic('tip',lin('dac6b0'),lin('cbb299'),(.12,.22),.6,.14)
def knobcream(name,x,y,q,used=0.):      # no knob like the other: its own yellow, grime where the fingers don't reach
    m=M(name); a,b=np.array(lin('e2d7b2')),np.array(lin('cdbd8b')); c=tuple(float(v) for v in a+(b-a)*q); g=m.n('NewGeometry').outputs['Position'] if False else m.n('TexCoord').outputs['Object']; f=m.n('VectorMath',operation='MULTIPLY'); f.inputs[1].default_value=(1,1,0); m.L(g,f.inputs[0]); r=m.n('VectorMath',operation='LENGTH'); m.L(f.outputs[0],r.inputs[0]); d=m.rng(r.outputs['Value'],0,1.02); e=m.ramp(d,[(0,(.05,)*3),(.62,(.10,)*3),(.70,(.55,)*3),(.755,(1,)*3),(.80,(.5,)*3),(.88,(.12,)*3),(1,(.5,)*3)]); mv=m.n('VectorMath',operation='ADD'); mv.inputs[1].default_value=(x*7.1,y*3.3,q*9); m.L(g,mv.inputs[0]); n=m.noise(3.4,det=8,ro=.66,vec=mv.outputs[0]); w=m.op('MULTIPLY',e,m.rng(n,.40+.08*q,.68,0,.82))
    if used:      # years of thumbs: the cream has yellowed in patches, fine scratches run one way, a nick or two at the rim, never at the name
        c=m.mix(m.rng(m.noise(1.7,det=5,ro=.6,vec=mv.outputs[0]),.46,.66,0,used),c,lin('b4975a')); c=m.mix(m.rng(m.noise(13,(1,24,1),det=3,ro=.6,vec=mv.outputs[0]),.615,.665,0,.62*used),c,lin('5f4c28')); c=m.mix(m.op('MULTIPLY',m.rng(d,.66,.72),m.rng(m.noise(7.5,det=3,ro=.5,vec=mv.outputs[0]),.70,.725,0,.75*used)),c,lin('4a3a1e'))
    m.set(Base_Color=m.mix(w,c,lin('6b5a33')),Roughness=m.rng(n,.3,.7,.20,.42),Subsurface_Weight=.12,Subsurface_Radius=(.05,.035,.02),Coat_Weight=.22,Coat_Roughness=.16,Normal=m.bump(m.noise(26,(1,8,1),det=5,vec=mv.outputs[0]),.05,.004)); return m
LACK=M('lack'); LACK.set(Base_Color=(.0030,.0030,.0034),Roughness=.5,Coat_Weight=1.,Coat_Roughness=LACK.rng(LACK.noise(1.6,det=9,ro=.68),.36,.74,.012,.070),Specular_IOR_Level=.1); LACK.L(LACK.bump(LACK.noise(55,(1,1,1),det=2),.012,.004),LACK.b.inputs['Coat Normal'])
STRG=M('string'); STRG.set(Base_Color=(.60,.59,.56),Metallic=1.,Roughness=.20)
def winding(name,col,pitch,ro=.22):      # wire round wire
    m=M(name); w=m.op('SINE',m.op('ADD',m.op('MULTIPLY',m.at('gx'),2*pi/pitch),m.at('gy'))); m.set(Base_Color=m.mix(m.rng(w,-1.,-.1),tuple(v*.30 for v in col),m.mix(m.rng(m.noise(5,det=6),.45,.75,0,.6),col,tuple(v*.55 for v in col))),Metallic=1.,Roughness=ro,Normal=m.bump(w,.9,.012)); return m
WOUND=winding('wound',(.60,.575,.53),.020); BRONZE=winding('bronze',(.90,.53,.20),.036,.24)
GEM=M('gem'); gi=GEM.noise(9,det=4,ro=.6); GEM.set(Base_Color=GEM.mix(GEM.rng(gi,.35,.7),MINTD,(.012,.090,.055)),Roughness=.05,Coat_Weight=1.,Coat_Roughness=.02,Emission_Color=GEM.mix(GEM.rng(gi,.3,.7),(.045,1.,.44),(.16,1.,.62)),Emission_Strength=GEM.op('MULTIPLY',EM,GEM.op('MULTIPLY',GEM.at('co'),GEM.rng(gi,.3,.7,1.2,2.6))))
# ---------------------------------------------------------------- shapes
def spl(P,n=700,closed=True): P=np.array(P,float); P=np.vstack([P,P[:1]]) if closed else P; t,_=splprep(P.T,s=0,per=closed,k=min(3,len(P)-1)); return np.array(splev(np.linspace(0,1,n,endpoint=not closed),t)).T
def tube(P,r,m,name='tube',closed=False,n=12,par=None):
    P=np.asarray(P,'f8'); D=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]+1e-9; N=np.zeros_like(P); v=np.array([.01,.02,1.])
    for i in range(len(P)): v=v-D[i]*v.dot(D[i]); v/=np.linalg.norm(v)+1e-9; N[i]=v
    B=np.cross(D,N); a=np.linspace(0,2*pi,n,endpoint=False); r=np.broadcast_to(np.asarray(r,'f8'),len(P)); V=P[:,None]+r[:,None,None]*(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None]); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    if closed: V=np.concatenate([V,V[:1]]); l=np.append(l,l[-1]+np.linalg.norm(P[0]-P[-1]))
    return grid(V,m,name,True,par=par,gx=np.repeat(l[:,None],n,1),gy=np.repeat(a[None],len(l),0))
def turn(prof,m,x=0,y=0,z=0,n=64,par=None,rot=(0,0,0),flute=None,name='turned',sharp=35): return link(lathe([(max(a,.0004),b) for a,b in prof],m.m if isinstance(m,M) else m,n,None,sharp,flute),name,None,(x,y,z),rot,par=par)
def bar(x,y,z,w,d,h,m,bev=.01,rot=(0,0,0),par=None): return box(x,y,z,w,d,h,m.m if isinstance(m,M) else m,bev,rot,par)
def phillips(x,y,z,r,m,par=None,rot=None,h=.42):      # a pan head with a cross in it
    a=np.linspace(.12,1.42,10); turn([(r,0),(r,.12*r)]+[(r*math.cos(q)**.8,.12*r+h*r*math.sin(q)) for q in a],m,x,y,z,40,par); q=rnd.uniform(0,pi/2) if rot is None else rot
    for k in (0,1): bar(x,y,z+(.10+h)*r*.98,r*1.06,r*.21,r*.10,DGOLD,.0,(0,0,q+k*pi/2),par)
    turn([(r*.19,0),(r*.10,.004)],VOID,x,y,z+(.10+h)*r*1.04,16,par)
def stone(x,y,z,r,par=None,seat=GOLD,co=1.):
    if seat: turn([(r*1.42,-.02),(r*1.42,.010),(r*1.30,.024),(r*1.10,.026),(r*1.02,.006)],seat,x,y,z,28,par)
    a=np.linspace(0,pi/2*.98,7); t=np.linspace(0,2*pi,20,endpoint=False); V=np.stack([np.stack([r*math.cos(q)*np.cos(t),r*math.cos(q)*np.sin(t),np.full(20,r*.62*math.sin(q))],-1) for q in a]); o=grid(V,GEM,'gem',True,par=par,co=np.repeat((.45+.75*np.sin(a))[:,None]*co,20,1)); o.location=(x,y,z+.006); return o
# ---------------------------------------------------------------- the guitar, in its own drawing
g0=U(750,(496-130)*.8,0.); GU=bpy.data.objects.new('G',None); s.collection.objects.link(GU); GU.scale=(.8,)*3; GU.location=(g0[0]-.8*((750/.8+100)/100),g0[1]+.8*4.96,0)      # model point x,y,z: world = GU.location + .8 * (x/100, -y/100, z)
p2=lambda x,y,z=0.:(x/100,-y/100,z)
def height(poly,fn,m,step=2.,name='h',**k):      # a field of heights over a smooth outline; the outer row is pulled onto the outline
    x0,y0=poly.min(0)-8; x1,y1=poly.max(0)+8; q=3 if fine else 2; w,h=int((x1-x0)*q),int((y1-y0)*q); im=np.zeros((h,w),'u1'); cv2.fillPoly(im,[np.round((poly-(x0,y0))*q*16).astype('i4')],1,cv2.LINE_8,4); d=(distance_transform_edt(im)-distance_transform_edt(1-im))/q; d=gaussian_filter(d.astype('f4'),1.2*q); gy,gx=np.gradient(d*q)
    X,Y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step)); at=lambda a:map_coordinates(a,[(Y-y0)*q-.5,(X-x0)*q-.5],order=1,mode='nearest'); D,GX,GY=at(d),at(gx),at(gy); n=np.hypot(GX,GY)+1e-6; e=np.where(D<step*.55,-D,0)[...]; keep=D>-step*1.0; X=X+GX/n*e; Y=Y+GY/n*e; D=np.where(D<step*.55,0,D); Z=fn(D,X,Y); return grid(np.stack([X/100,-Y/100,Z],-1)[::-1],m,name,keep=keep[::-1],par=GU,**k)
def sheet(poly,z0,z1,m,bev=.02,off=0.,name='sheet',seg=4):
    P=np.array([p2(*q)[:2] for q in poly]); a=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if a>0 else P[::-1]
    if off: D=np.roll(P,-1,0)-np.roll(P,1,0); D/=np.linalg.norm(D,axis=1)[:,None]+1e-9; P=P+np.stack([D[:,1],-D[:,0]],1)*off/100
    o=flat([P],z1-z0,bev,m,name,GU,seg); o.location=(0,0,(z0+z1)/2); return o
def mixed(segs,n=80):
    o=[]
    for q in segs: a=np.array(q,float) if len(q)==2 else spl(q,n,False); o.append(a if not o else a[1:])
    return np.vstack(o)[:-1]
body=spl([(27,560),(30,430),(50,305),(95,195),(165,105),(238,54),(310,39),(390,56),(470,96),(560,142),(650,182),(740,207),(820,211),(900,196),(980,167),(1060,149),(1130,151),(1192,168),(1240,196),(1256,226),(1236,248),(1170,256),(1105,282),(1050,330),(1016,392),(1002,470),(985,560),(930,622),(912,690),(935,745),(980,781),(1030,804),(1060,836),(1040,868),(980,884),(900,874),(800,852),(700,845),(600,857),(500,880),(400,896),(300,892),(200,864),(110,803),(56,725),(33,645)],1600)
la,lb=np.array((410.,66.)),np.array((46.,500.)); dv=(lb-la)/np.linalg.norm(lb-la); nv=np.array((dv[1],-dv[0])); nv=nv if nv@(-la)>0 else -nv; JA=math.atan2(640-778,292-163); JC,JS=math.cos(JA),math.sin(JA); JX,JY=231.,706.
def fbody(D,X,Y): r=36.; t=np.clip(D,0,r); z=np.sqrt(np.maximum(0,r*r-(r-t)**2))-r; sd=(X-la[0])*nv[0]+(Y-la[1])*nv[1]; w=9.; sp=w*np.logaddexp(0,(sd-4)/w); u=(X-JX)*JC+(Y-JY)*JS; v=-(X-JX)*JS+(Y-JY)*JC; return np.where(((u+2)/84)**2+(v/33)**2<1,-1.15,(z-.34*sp)/100)
height(body,fbody,LACK,1.6 if fine else 2.6,'body')
b2=np.vstack([body,body[:1]])/100; zz=np.linspace(-1.25,-.36,6); grid(np.stack([np.stack([b2[:,0],-b2[:,1],np.full(len(b2),z)],-1) for z in zz])[:,::-1],LACK,'side',par=GU)
# ---- the pickguard: white, black, white
gp=mixed([[(403,374),(404,335),(430,302),(470,282),(520,277),(570,285),(630,313),(690,346),(750,366),(820,375),(900,373),(962,366)],[(966,366),(985,369),(997,381),(997,397),(990,412)],[(990,412),(975,437),(960,470)],[(960,470),(930,560),(905,588)],[(905,588),(882,622),(874,665),(881,710),(906,755),(950,790),(1000,816),(1019,825)],[(1019,825),(1027,835),(1021,848),(1004,853)],[(1004,853),(965,853),(920,843),(860,829),(780,793),(700,772),(620,773),(540,791),(460,821),(380,850),(320,862)],[(320,862),(285,859),(264,841),(260,820),(270,800)],[(270,800),(300,772),(335,740),(366,698),(383,650),(388,600),(388,574)],[(388,574),(431,574)],[(431,574),(440,374)]])
sheet(gp,-.01,.026,WHITE,.006,5.2); sheet(gp,.026,.052,BLK,.003,3.0); sheet(gp,.052,.092,WHITE,.017,0.,seg=6); GZ=.092
SCREWS=((425,338),(568,302),(701,357),(975,390),(873,602),(829,803),(989,833),(575,766),(437,815),(285,832),(403,590))
for x,y in SCREWS: turn([(.098,.0004),(.082,.0008)],BLK,*p2(x,y,GZ)[:2],GZ,40,GU); phillips(*p2(x,y,GZ-.012),.078,GOLD,GU)
# ---- pickups
def stadium(x0,y0,x1,y1,r,n=40):
    a=math.atan2(y1-y0,x1-x0); return np.array([(px+r*math.cos(c+t),py+r*math.sin(c+t)) for c,(px,py) in ((a-pi/2,(x1,y1)),(a+pi/2,(x0,y0))) for t in np.linspace(0,pi,n)])
PK=[((528,411),(490,551)),((668,421),(657,563)),((831,432),(820,575))]
for (tx,ty),(bx,by) in PK:
    q=stadium(tx,ty,bx,by,24); sheet(q,GZ-.004,GZ+.003,VOID,.001,1.8); sheet(q,GZ-.03,GZ+.135,COVERD,.03,.2,seg=6); sheet(q,GZ+.0,GZ+.185,COVER,.050,-.7,seg=8)
    for k in range(6):
        f=k/5; x=tx+(bx-tx)*f; y=ty+(by-ty)*f; h=GZ+.185+(.022,.030,.062,.068,.030,.024)[k]; a,b,_=p2(x,y); turn([(.090,0),(.083,.0006)],VOID,a,b,GZ+.1853,36,GU); turn([(.078,GZ+.1),(.078,h-.014),(.068,h)],POLE,a,b,0,44,GU,(0,0,rnd.uniform(0,6)))
    ux,uy=tx-bx,ty-by; l=math.hypot(ux,uy); ux/=l; uy/=l
    for x,y in ((tx+ux*34,ty+uy*34),(bx-ux*34,by-uy*34)): phillips(*p2(x,y,GZ-.006),.074,GOLDW,GU)
# ---- knobs and the switch
def gknob(x,y,z,R,m,par,flutes=66,cap=.735,hh=1.,sk=.80):      # R = the skirt
    f=lambda u,h:(.020*R*(.5+.5*math.cos(2*pi*u*flutes))**.7 if .17*hh<h-z0<.40*hh else 0); z0=0.; pr=[(R*1.0,0),(R*1.02,.030*hh),(R*.99,.048*hh),(R*sk,.132*hh),(R*(sk-.035),.150*hh),(R*(sk-.045),.172*hh),(R*(cap-.015),.385*hh),(R*(cap-.045),.412*hh),(R*(cap-.11),.424*hh),(R*.40,.420*hh),(R*.02,.419*hh)]
    k=[]; [k.extend([(a[0]+(b[0]-a[0])*t/q,a[1]+(b[1]-a[1])*t/q) for t in range(q)]) for a,b in zip(pr,pr[1:]) for q in ((6 if .16*hh<a[1]<.38*hh else 1),)]; k.append(pr[-1]); return turn(k,m,x,y,z,flutes*(8 if fine else 4),par,(0,0,rnd.uniform(0,3)),f,'knob',30)
ONG=[]
for i,(x,y) in enumerate(GKN): a,b,_=p2(x,y); turn([(.425,.0004),(.395,.001)],VOID,a,b,GZ,64,GU); ONG.append(gknob(a,b,GZ+.004,.390,knobcream('kg%d'%i,x/100.,y/100.,(.25,.55,.4)[i]),GU,60,.615,.92,.665))
sheet(stadium(506,764,544,732,2.3),GZ-.004,GZ+.0014,VOID,.0004)
for x,y in ((573,708),(481,781)): phillips(*p2(x,y,GZ-.006),.074,GOLDW,GU)
q=SEL/4; tl=math.radians(16-32*q); a,b,_=p2(543-37*q,733+31*q); d=Vector((math.cos(math.radians(40)),math.sin(math.radians(40)),0))*math.sin(tl)+Vector((0,0,math.cos(tl))); e=d.to_track_quat('Z','Y').to_euler(); turn([(.030,-.05),(.030,.13)],STEEL,a,b,GZ,8,GU,e); turn([(.05,.115),(.098,.135),(.108,.19),(.108,.235),(.104,.245),(.105,.255),(.086,.50),(.072,.585),(.045,.620),(.01,.63)],TIP,a,b,GZ,56,GU,e)
# ---- the bridge: plate, six screws, bent saddles, springs, the bent-up end
bp=np.array([(322,368),(427,368),(435,371),(438,380),(430,564),(427,571),(420,574),(389,574),(386,577),(385,590),(380,594),(322,592),(317,587),(318,373)]); sheet(bp,0,.115,GOLDW,.016,0,'plate',6); BR=.115; a,b,_=p2(350,565); turn([(.118,.0004),(.106,.003),(.092,-.004),(.090,-.10),(.01,-.10)],DGOLD,a,b,BR+.0008,40,GU); turn([(.090,0),(.01,.0005)],VOID,a,b,BR+.0012,40,GU)
sy=[400,428,456,485,513,541]
for i in range(6): phillips(*p2(427.5-.02*i,387+33.6*i,BR+.012),.088,GOLD,GU,h=.62)
for k,y in enumerate(sy):
    dx=-(y-400)*.040+(1.5,.5,2.5,-.5,1,2)[k]; tw=math.radians(rnd.uniform(-1.6,1.6)); S_=bpy.data.objects.new('saddle',None); s.collection.objects.link(S_); S_.parent=GU; S_.location=p2(378+dx,y,BR); S_.rotation_euler=(0,0,tw); W=.131
    # the bent sheet, seen along the string: down at the back, flat, up into the lip in front
    prof=[(-.245,.015),(-.262,.060),(-.262,.105),(-.245,.140),(-.215,.158),(-.175,.160),(-.15,.150),(.10,.150),(.150,.152),(.172,.166),(.186,.200),(.205,.228),(.235,.238),(.262,.226),(.276,.195),(.278,.08)]; P=spl(prof,46,False); ys=np.concatenate([[-W],np.linspace(-W+.012,W-.012,24),[W]]); V=np.stack([np.stack([P[:,0],np.full(len(P),v),P[:,1]-(.012 if abs(v)==W else 0)],-1) for v in ys]); hole=((np.abs(V[...,1])<.046)&(V[...,0]>-.055)&(V[...,0]<.120)&(V[...,2]>.1)); o=grid(V,GOLDM if False else GOLDW,'saddle',keep=~hole,par=S_)
    for sg in (-1,1): grid(np.stack([np.stack([P[:,0],np.full(len(P),sg*(W-.002)),z],-1) for z in (P[:,1]-.012,np.zeros(len(P)))])[::sg],GOLDW,'cheek',par=S_)
    bar(.03,0,.012,.30,.20,.02,DGOLD,.002,par=S_); bar(-.02,0,.020,.20,.085,.012,VOID,.002,par=S_)
    for sg in (-1,1): turn([(.052,-.05),(.052,.022),(.043,.034),(.030,.035),(.027,.012),(.004,.010)],GOLD,.232,sg*.078,.222,6 if False else 28,S_); turn([(.0275,0),(.002,.0006)],VOID,.232,sg*.078,.2355,6,S_)
    x0,x1=-.565-(dx/100),-.255; n=7.5; t=np.linspace(0,1,int(n*20)); rr=.064; tube(np.stack([x0+(x1-x0)*t,rr*np.cos(2*pi*n*t),.098+rr*np.sin(2*pi*n*t)],-1),.0115,GOLD,'spring',n=8,par=S_); tube(np.array([[x0-.03,0,.098],[x1+.42,0,.098]]),.026,winding('thread%d'%k,(.80,.52,.18),.020,.26),'screw',n=16,par=S_)
P=np.array([[-.055,-.02],[-.055,.150],[-.050,.172],[-.030,.182],[-.008,.176],[.004,.155],[.006,.0]]); ys=np.linspace(368.5,560,30); grid(np.stack([np.stack([3.24+P[:,0],np.full(len(P),-v/100),BR-.02+P[:,1]],-1) for v in ys]),GOLD,'end',par=GU)
for v in (368.5,560): grid(np.stack([np.stack([3.24+P[:,0]*k,np.full(len(P),-v/100),BR-.02+P[:,1]*k],-1) for k in (1.,.02)])[::(1 if v<400 else -1)],GOLD,'endcap',par=GU)
for k,y in enumerate(sy): turn([(.072,0),(.072,.02),(.055,.055),(.02,.070),(.004,.071)],GOLD,3.185,-y/100-.002,BR+.078,28,GU,(0,-pi/2,0))
# ---- jack plate: a boat with a deep bow
t_=np.linspace(0,2*pi,320,endpoint=False); el=np.array([(JX+u*JC-v*JS,JY+u*JS+v*JC) for u,v in zip(101*np.cos(t_),(40+8*np.cos(t_))*np.sin(t_))])
def fj(D,X,Y):
    u=(X-JX)*JC+(Y-JY)*JS; v=-(X-JX)*JS+(Y-JY)*JC; r=7.; t=np.clip(D,0,r); z=np.sqrt(np.maximum(0,r*r-(r-t)**2))/100+.02; w=np.where(u>4,27.,27.-14.*np.clip((4-u)/76,0,1)**1.5); wall=np.clip((55-u)/44,0,1); tr=np.clip((u+76)/80,0,1)**.75; dep=.56*np.minimum(st(0,1,wall)*.55+wall*.45,tr); cr=np.clip(1-(np.abs(v)/w)**np.where(u>10,6.,2.6),0,1)**.55; lip=.022*np.exp(-((np.abs(v)-w-2.5)/2.6)**2)*(u<56)*(u>-78); return z-dep*cr+lip
height(el,fj,GOLD,.8 if fine else 1.4,'jack'); uu=27.; jx,jy=JX+uu*JC,JY+uu*JS; nj=Vector((-JC*.62,JS*.62,.78)); e=nj.to_track_quat('Z','Y').to_euler(); a,b,_=p2(jx,jy); turn([(.165,-.02),(.165,.045),(.150,.058),(.118,.060)],GOLD,a,b,-.235,6,GU,e,None,'nut',20); turn([(.118,.02),(.118,.086),(.100,.100),(.082,.098),(.076,.06),(.074,-.10)],STEEL,a,b,-.235,40,GU,e); turn([(.075,0),(.002,.001)],VOID,a,b,-.225,30,GU,e)
for u in (84,-86): phillips(*p2(JX+u*JC,JY+u*JS,.082),.080,GOLD,GU)
# ---- the neck: ebony black, white dots, a corner that broke off long ago
XE=2140; ny=lambda x,f:(436+(x-896)*.0735)+((584+(x-896)*.0555)-(436+(x-896)*.0735))*f; NZ=.40; arch=lambda f:-.055*(2*f-1)**2; LS,XN=1797.,392.; fret=lambda n:XN+LS*2**(-n/12)
def neck():
    ppu=200 if fine else 100; x0,x1=876,XE; w,h=int((x1-x0)/100*ppu),int(1.9*ppu); X,F=np.meshgrid(np.linspace(x0,x1,w,dtype='f4')/100,np.linspace(0,1,h,dtype='f4')); c,hh,ro=Q.ebony(X,F*1.6,ppu); strg=np.zeros_like(X)      # paler where the fingers were, grime along the frets
    for k in range(6): strg+=np.exp(-((F-(.075+.17*k))/.045)**2)
    for n in range(1,23): d=(X*100-fret(n)); c=Q.lerp(c,(.0022,.0021,.0021),.75*np.exp(-(d/2.6)**2)); mid=np.exp(-(((d+(fret(n)-fret(n-1))*-.5+0)/((fret(n-1)-fret(n))*.33))**2)); c=c*(1+.40*mid*strg*(.6+.4*Q.field(X.shape,.4*ppu,.2*ppu,n,2)))[...,None]
    m=M('ebony'); col,_=m.picture(c[::-1],True); _,a=m.picture(np.stack([hh,ro,ro],-1)[::-1]); m.set(Base_Color=col,Roughness=m.rng(a[1],0,1,.34,.62),Normal=m.bump(a[0],.55,.022),Specular_IOR_Level=.42)
    wd=148.; ed=[0,.4,1.,1.7,2.4]; hl=spl([(897,436),(886,468),(880,510),(884,553),(893,584)],400,False); chip=.835; fs=sorted([q/wd for q in ed]+list(np.linspace(.03,.97,46))+[1-q/wd for q in ed]+[chip-.004,chip,chip+.004,chip+.012]); us=np.array(ed+[4,7,11,16,24]+list(np.linspace(32,1262,110))); V=[]
    for f in fs:
        yy=436+f*148; xl=float(np.interp(yy,hl[:,1],hl[:,0])); jag=(17+2.2*math.sin(f*190)+1.6*math.sin(f*410+1)) if f>=chip else (8.*max(0,(f-chip+.012)/.012) if f>chip-.012 else 0); xx=xl+jag+us; D=np.minimum(us,min(f,1-f)*wd); t=np.clip(D,0,2.4); e=(np.sqrt(np.maximum(0,2.4**2-(2.4-t)**2))-2.4)/100; V.append(np.stack([xx/100,-ny(xx,f)/100,NZ+e+arch(f)],-1))
    V=np.array(V); rim=[]; cu=(V[...,0]*100-x0)/(x1-x0); cv=np.array(fs)[:,None]*np.ones_like(cu); grid(V[::-1],m,'neck',par=GU,cu=cu[::-1],cv=1-cv[::-1]*0-(1-cv[::-1])*1.)
    for row in (V[0][::-1],V[:,0],V[-1]): W_=np.stack([row,row*(1,1,0)+(0,0,NZ-.23),row*(1,1,0)+(0,0,.0)]); grid(W_[:, ::1],m,'neckside',par=GU,cu=np.full(W_.shape[:2],.5),cv=np.full(W_.shape[:2],.5))
    raw=M('raw'); raw.set(Base_Color=raw.mix(raw.rng(raw.noise(16,(.2,2.4,1),det=8,ro=.7),.35,.7),(.004,.0036,.0034),(.040,.030,.022)),Roughness=.85,Normal=raw.bump(raw.noise(22,(.25,3,1),det=8,ro=.75),1.,.06)); q=[(xx,ny(xx,f)) for f,xx in ((.80,884),(.86,887),(.92,889.5),(.985,893),(.985,925),(.80,925))]; sheet(np.array(q),.1,NZ-.14,raw,.012,0,'broken')
neck()
for n in range(1,23): f=np.linspace(-.006,1.006,30); x=fret(n)+(f-.5)*-3.2; tube(np.stack([x/100,-ny(x,f)/100,NZ+.004+arch(np.clip(f,0,1))-.010*(np.abs(f-.5)>.497)],-1),.031,STEEL,'fret',n=10,par=GU)
PRL=M('dot'); PRL.set(Base_Color=PRL.mix(PRL.rng(PRL.noise(9,det=5),.35,.7),(.62,.61,.60),(.46,.455,.45)),Roughness=.28,Coat_Weight=.4)
for n in (21,19,17,15,12,9): x=(fret(n)+fret(n-1))/2; [turn([(.083,-.03),(.083,.004),(.080,.0052),(.002,.0054)],PRL,*p2(x,ny(x,f))[:2],NZ+arch(f),44,GU) for f in ((.5,) if n!=12 else (.27,.73))]
rs=(1.95,1.6,1.25,.92,.78,.66)
for k in range(6):
    y0=sy[k]; y1=472+(594-472)*k/5; yE=y1+(y1-y0)/(1300-384)*(XE-1300); dx=-(y0-400)*.040+(1.5,.5,2.5,-.5,1,2)[k]; P=spl([(3.80+dx/100,-y0/100,BR+.02),(3.91+dx/100,-y0/100,BR+.13),(3.985+dx/100,-y0/100,BR+.236),(4.03+dx/100,-y0/100,BR+.257)],14,False) if False else np.array([(3.80,0,.02),(3.88,0,.10),(3.95,0,.185),(3.99,0,.232),(4.02,0,.250),(4.06,0,.258)])+(dx/100,-y0/100,BR); E_=np.linspace(0,1,240 if k<3 else 30)[1:,None]; P=np.vstack([P,P[-1]+(np.array([XE/100,-yE/100,NZ+.115])-P[-1])*E_]); P[:,2]+=rs[k]/100*.6; tube(P,rs[k]/100,WOUND if k<3 else STRG,'string',n=10,par=GU)
# ---- traces of use: scratches, dust, a hair or two
from matplotlib.path import Path as MP
gin,bin_=MP(gp),MP(body); SCRW,SCRB,DUST=M('scrw'),M('scrb'),M('dust'); SCRW.set(Base_Color=lin('b9b6a4'),Roughness=.35); SCRB.set(Base_Color=(.055,.056,.060),Roughness=.35); DUST.set(Base_Color=(.40,.39,.36),Roughness=.95)
busy=[(473,627,42),(410,729,42),(327,812,42)]+[(x,y,12) for x,y in SCREWS]
free=lambda x,y:all(math.hypot(x-a,y-b)>r for a,b,r in busy) and not(312<x<444 and 362<y<600) and not any(abs(x-(tx+(bx-tx)*(y-ty)/(by-ty)))<34 and ty-50<y<by+50 for (tx,ty),(bx,by) in PK) and math.hypot((x-524)/40,(y-748)/34)>1 and not(x>870 and 425<y<600) and math.hypot(((x-JX)*JC+(y-JY)*JS)/108,(-(x-JX)*JS+(y-JY)*JC)/56)>1
arm=lambda x,y:-.34*9*math.log1p(math.exp(min(60,((x-la[0])*nv[0]+(y-la[1])*nv[1]-4)/9)))/100
c_=0
while c_<130:
    g_=c_<52; x,y=(rnd.gauss(690,95),rnd.choice((rnd.uniform(380,440),rnd.uniform(555,660)))) if g_ else (rnd.uniform(60,1100),rnd.uniform(120,870)); l=rnd.uniform(5,34 if g_ else 60); a=rnd.gauss(-1.15,.4) if g_ else rnd.uniform(0,pi); x2,y2=x+l*math.cos(a),y+l*math.sin(a)
    if (all(gin.contains_point(q,radius=-14) for q in((x,y),(x2,y2))) if g_ else all(bin_.contains_point(q,radius=-45) and not gin.contains_point(q,radius=9) for q in((x,y),(x2,y2)))) and free(x,y) and free(x2,y2): z=lambda u,v:GZ if g_ else arm(u,v); xm,ym=(x+x2)/2+rnd.uniform(-1,1),(y+y2)/2+rnd.uniform(-1,1); tube([p2(x,y,z(x,y)-.0006),p2(xm,ym,z(xm,ym)+.0004),p2(x2,y2,z(x2,y2)-.0006)],rnd.uniform(.0007,.0016),SCRW if g_ else SCRB,'scratch',n=6,par=GU); c_+=1
V=[];F=[]
def speck(x,y,z,r):
    n=len(V); a=rnd.uniform(0,6); V.extend([(x+r*(.6+.8*rnd.random())*math.cos(a+k*2*pi/6),y+r*(.6+.8*rnd.random())*math.sin(a+k*2*pi/6),z+.0006) for k in range(6)]+[(x,y,z+r*.7)]); F.extend([(n+k,n+(k+1)%6,n+6) for k in range(6)])
c_=0
while c_<620:
    x,y=rnd.uniform(40,1250),rnd.uniform(60,890); g_=gin.contains_point((x,y),radius=-8)
    if (g_ and rnd.random()<.25 or (not g_ and not gin.contains_point((x,y),radius=8) and bin_.contains_point((x,y),radius=-42))) and free(x,y): speck(*p2(x,y,GZ if g_ else arm(x,y)),rnd.uniform(.0016,.0050)); c_+=1
me=bpy.data.meshes.new('dust'); me.from_pydata(V,[],F); me.materials.append(DUST.m); put(me,'dust',GU)
# ---------------------------------------------------------------- the sign: one line of glass tube, traced from the letters
from PIL import Image,ImageDraw,ImageFont
from skimage.morphology import skeletonize
def trace(txt,font,px):
    f=ImageFont.truetype(font,px); x0,y0,x1,y1=f.getbbox(txt); im=Image.new('L',(x1-x0+40,y1-y0+40)); ImageDraw.Draw(im).text((20-x0,20-y0),txt,font=f,fill=255); k=skeletonize(np.asarray(im)>110); pt=set(map(tuple,np.argwhere(k))); nb=lambda p:[(p[0]+i,p[1]+j) for i in(-1,0,1) for j in(-1,0,1) if (i or j) and (p[0]+i,p[1]+j) in pt]; deg={p:len(nb(p)) for p in pt}; left=set(pt); o=[]
    while left:
        a=min(left,key=lambda p:(deg[p]!=1,p[1])); cur=[a]; left.discard(a); d=None
        while True:
            c=[q for q in nb(cur[-1]) if q in left]
            if not c: break
            if len(cur)>6: d=np.array(cur[-1])-np.array(cur[-7])
            n=max(c,key=lambda q:(np.dot(np.array(q)-np.array(cur[-1]),d)/np.linalg.norm(np.array(q)-np.array(cur[-1])) if d is not None else 0)); cur.append(n); left.discard(n)
        e0,e1=deg[cur[0]]==1,deg[cur[-1]]==1
        if len(cur)>px*.05 or (len(cur)>6 and not e0 and not e1):      # a short piece between two crossings belongs to the letter, a short spur doesn't
            inn=set(cur)
            for end,fr in ((0,e0),(-1,e1)):
                c=[q for q in nb(cur[end]) if q not in inn and q not in left]
                if not fr and c: cur.insert(0,c[0]) if end==0 else cur.append(c[0])
            o.append((np.array(cur,float)[:,::-1],e0,e1))
    return o,im.size
NEON=1.25 if EM else 1.; TUBE=M('tube'); TUBE.set(Base_Color=(.60,.74,.68),Roughness=.10,Coat_Weight=.8,Coat_Roughness=.04,Emission_Color=(.12,1.,.56),Emission_Strength=7.5*NEON); ls,(tw,th)=trace('Luftgitarre',os.path.dirname(os.path.abspath(__file__))+'/fonts/Sacramento-Regular.ttf',700); SX,SY,SW_=946.,22.,520.; NEZ=-.44
for l,e0,e1 in ls:
    m=l[::8]; m=np.vstack([m,l[-1:]]) if len(l)>8 else l
    for _ in range(5): m[1:-1]=(m[:-2]+2*m[1:-1]+m[2:])/4
    P=np.array([(*U(SX+a*SW_/tw,SY+b*SW_/tw,NEZ),NEZ+.03*math.sin(i*.09)) for i,(a,b) in enumerate(m)])
    if len(P)<3: continue
    tube(P,.029,TUBE,'neon',n=14)
    for q in [P[k] for k,t in ((0,e0),(-1,e1)) if t]: turn([(.040,-.10),(.040,.045),(.028,.052),(.002,.052)],BLK,*q,24)
if NEON:      # the guitar takes its light
    for x,y,p,sx in ((-.0,0,1,1),): L_=area((U(1205,110,-.2)[0],U(1205,110,-.2)[1],.5),(U(1205,150,CZ)[0],U(1205,150,CZ)[1],CZ),5.2,1.3,95*NEON,(.16,1.,.62),False)
# ---------------------------------------------------------------- five plectrums , 32 stones above them, two small windows
def plectrum(w,h,n=140): P=spl([(0,-h*.50),(w*.10,-h*.465),(w*.33,-h*.15),(w*.475,h*.20),(w*.485,h*.36),(w*.40,h*.465),(w*.20,h*.495),(0,h*.50),(-w*.20,h*.495),(-w*.40,h*.465),(-w*.485,h*.36),(-w*.475,h*.20),(-w*.33,-h*.15),(-w*.10,-h*.465)],n); return P
def pickup(i,px,py):
    P=plectrum(PW,PH); ppu=260 if fine else 130; n=int(1.3*ppu); X,Y=np.meshgrid(np.linspace(-.65,.65,n,dtype='f4'),np.linspace(.65,-.65,n,dtype='f4')); c,v=(Q.pearl(X+3,Y,ppu,7,.55) if i==0 else Q.tortoise(X,Y,ppu,10+i)); c=c*.80 if i==0 else c; m=M('pick%d'%i); col,_=m.picture(c,True); _,a=m.picture(np.stack([v,np.clip(1-((np.hypot(X,(Y-.06)*1.05))/.60)**2.2,0,1),v*0],-1)); glow=m.op('MULTIPLY',m.rng(a[1],0,1,.10,1.),m.rng(a[0],0,1,.42,1.)); m.set(Base_Color=m.mix(.86*EM,col,(.004,.030,.020)),Roughness=.16,Coat_Weight=1.,Coat_Roughness=.05,Normal=m.bump(m.noise(24,(1,6,1),det=5),.05,.004),Emission_Color=(.080,1.,.52),Emission_Strength=m.op('MULTIPLY',glow,1.05*EM))
    o=flat([P],.075,.030,m,'pick',seg=6); me=o.data; co=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); attr(me,'cu',(co[:,0]+.65)/1.3); attr(me,'cv',(co[:,1]+.65)/1.3); x,y=U(px,py,PKZ); o.location=(x,y,PKZ-.03); o.rotation_euler=(0,0,math.radians((1.2,-2.4,1.8,-1.4,2.2)[i])); return o
for i,(x,y) in enumerate(PICKS): pickup(i,x,y)
a,b=U(STEPS[0]-18,STY,STZ),U(STEPS[-1]+18,STY,STZ); PLT=M('ebonybar'); PLT.set(Base_Color=(.0060,.0060,.0068),Roughness=.30,Coat_Weight=.5,Coat_Roughness=.12); o=flat([rrect(a[0],a[1]-.095,b[0],a[1]+.095,.09)],.06,.016,PLT,'rail'); o.location=(0,0,STZ-.02); o=flat([rrect(a[0]-.025,a[1]-.12,b[0]+.025,a[1]+.12,.115)],.05,.014,GOLD,'railrim'); o.location=(0,0,STZ-.030)
for i,x in enumerate(STEPS): x_,y_=U(x,STY,STZ+.02); stone(x_,y_,STZ+.012,.052 if i%4==0 else .036,None,GOLD)
GLASS=M('glass'); GLASS.set(Base_Color=(.0018,.0026,.0024),Roughness=.05,Coat_Weight=1.,Coat_Roughness=.02)
def window(cx,cy,w,h,z,rim=.05): x,y=U(cx,cy,z); w,h=w/200,h/200; o=flat([rrect(-w-rim,-h-rim,w+rim,h+rim,.09),rrect(-w,-h,w,h,.05)],.07,.018,GOLD,'frame'); o.location=(x,y,z+.012); o=flat([rrect(-w-.02,-h-.02,w+.02,h+.02,.06)],.03,.004,GLASS,'pane'); o.location=(x,y,z)
for w in WIN: window(*w,STZ,.035)
# ---------------------------------------------------------------- the strip: a piece of fingerboard, twelve pearl blocks between its frets
def strip():
    a,b=U(-8,(STRIP[0]+STRIP[1])/2,SZ),U(1508,(STRIP[0]+STRIP[1])/2,SZ); h=(STRIP[1]-STRIP[0])/200+.03; L=b[0]-a[0]; ppu=200 if fine else 100; X,Y=np.meshgrid(np.linspace(a[0],b[0],int(L*ppu),dtype='f4'),np.linspace(h,-h,int(2*h*ppu),dtype='f4')); c,hh,ro=Q.ebony(X+40,Y,ppu,8)
    for i in range(13): x=U(FX0+FIELD*i,614,SZ)[0]; c=Q.lerp(c,(.0022,.0021,.0021),.7*np.exp(-((X-x)/.035)**2))
    m=M('strip'); col,_=m.picture(c,True); _,q=m.picture(np.stack([hh,ro,ro],-1)); m.set(Base_Color=col,Roughness=m.rng(q[1],0,1,.26,.50),Normal=m.bump(q[0],.45,.018),Coat_Weight=.15); t=np.linspace(-1,1,40); pr=np.sign(t)*(1-(1-np.abs(t))**1.6); y=pr*h; z=SZ-.10*(np.clip((np.abs(y)-h+.05)/.05,0,1)**2)-.012*(y/h)**2; V=np.stack([np.stack([np.linspace(a[0],b[0],90),np.full(90,a[1]+v),np.full(90,w)],-1) for v,w in zip(y,z)]); cu=np.repeat(np.linspace(0,1,90)[None],40,0); cv=np.repeat(((y+h)/(2*h))[:,None],90,1); grid(V,m,'strip',cu=cu,cv=cv)
    for i in range(13): x=U(FX0+FIELD*i,614,SZ)[0]; v=np.linspace(-h+.004,h-.004,14); tube(np.stack([np.full(14,x),a[1]+v,SZ+.004-.012*(v/h)**2],-1),.034,GOLD if i!=5 else GOLD,'fretwire',n=12)
    for i in range(12):
        x=U(FX0+FIELD*(i+.5),614,SZ)[0]; w,k=.985/2,.40/2; pp=240 if fine else 120; Xp,Yp=np.meshgrid(np.linspace(-w,w,int(2*w*pp),dtype='f4'),np.linspace(k,-k,int(2*k*pp),dtype='f4')); c,fo=Q.pearl(Xp+i*2.3,Yp+i,pp,20+i,.50); m=M('pearl%d'%i); col,_=m.picture(c*.80,True); edge=np.clip(np.minimum((w-np.abs(Xp))/.16,(k-np.abs(Yp))/.13),0,1); _,q=m.picture(np.stack([fo,edge,fo*0],-1)); m.set(Base_Color=m.mix(.80*EM,col,(.010,.060,.042)),Roughness=.14,Coat_Weight=.8,Coat_Roughness=.05,Normal=m.bump(m.noise(34,(1,6,1),det=4),.04,.003),Emission_Color=(.10,1.,.56),Emission_Strength=m.op('MULTIPLY',m.op('MULTIPLY',m.rng(q[1],0,1,.40,1.),m.rng(q[0],0,1,.62,1.)),1.15*EM)); o=flat([rrect(-w,-k,w,k,.035)],.05,.006,m,'block',seg=3); me=o.data; co=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); attr(me,'cu',(co[:,0]+w)/(2*w)); attr(me,'cv',(co[:,1]+k)/(2*k)); o.location=(x,a[1],SZ-.018)
strip()
# ---------------------------------------------------------------- the top of flamed maple, bound like a guitar, with the knobs
def top():
    a,b=U(TOP[0],TOP[1],PZ),U(TOP[2],TOP[3],PZ); x0,x1,y1,y0=a[0],b[0],a[1],b[1]; ppu=220 if fine else 110; X,Y=np.meshgrid(np.linspace(x0,x1,int((x1-x0)*ppu),dtype='f4'),np.linspace(y1,y0,int((y1-y0)*ppu),dtype='f4')); c,hh,fig=Q.flame(X,Y,ppu); d=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)); bu=Q.st(-.05,.95,d+.12*Q.field(X.shape,1.2*ppu,.8*ppu,5,2)); c=c*(.10+.90*bu)[...,None]; m=M('maple'); col,_=m.picture(c,True); _,q=m.picture(np.stack([hh,fig,bu],-1)); m.set(Base_Color=col,Roughness=m.rng(q[1],0,1,.55,.30),Normal=m.bump(q[0],.18,.010),Specular_IOR_Level=.35,Coat_Weight=1.,Coat_Roughness=m.rng(m.noise(1.3,det=9,ro=.66),.36,.74,.015,.075)); gx,gy=np.meshgrid(np.linspace(x0,x1,40),np.linspace(y1,y0,20)); grid(np.stack([gx,gy,np.full_like(gx,PZ)],-1)[::-1],m,'maple',cu=((gx-x0)/(x1-x0))[::-1],cv=((gy-y0)/(y1-y0))[::-1])
    IV=plastic('ivory',lin('e0d2ae'),lin('c9b483'),(.16,.28),.6,.14); f=lambda o:rrect(x0-o,y0-o,x1+o,y1+o,.16+o*.6,10)
    for o0,o1,mm,h in ((.0,.022,BLK,.004),(.022,.040,IV,.010),(.040,.058,BLK,.010),(.058,.150,IV,.022)): o=flat([f(o1),f(o0)[::-1]],.20,.004 if o1<.1 else .03,mm,'binding',seg=5); o.location=(0,0,PZ-.10+h)
    BK=M('leather'); n=BK.cells(17.,'SMOOTH_F1'); n2=BK.noise(60,det=5); BK.set(Base_Color=(.0080,.0080,.0085),Roughness=BK.rng(BK.noise(3,det=6),.3,.7,.38,.58),Normal=BK.bump(BK.op('ADD',n,BK.op('MULTIPLY',n2,.35)),.55,.028)); c0,c1=U(-60,577,PZ-.05),U(1560,1010,PZ-.05); grid(np.array([[[c0[0],c1[1],PZ-.06],[c1[0],c1[1],PZ-.06]],[[c0[0],c0[1],PZ-.06],[c1[0],c0[1],PZ-.06]]]),BK,'leather')
    y=U(0,581,PZ)[1]; P=np.array([(x,y+.03,PZ+.02) for x in np.linspace(-8.2,8.2,700)]); tube(P,.052,BRONZE,'piping',n=14)
top()
def dial(k,px,py):
    x,y=U(px,py,PZ); e=bpy.data.objects.new('dial%d'%k,None); s.collection.objects.link(e); e.location=(x,y,PZ); a=np.linspace(0,2*pi,220,endpoint=False); q=RING[1]-.030; TG=turned('spun%d'%k,(.92,.60,.20),.20,.80,90)
    turn([(q+.052,.0004),(q+.030,.001)],VOID,0,0,0,96,e); tube(np.stack([q*np.cos(a),q*np.sin(a),np.full(220,.030)],-1),.040,BRONZE,'ringstring',True,14,e); turn([(q-.030,-.01),(q-.030,.030),(q-.040,.040),(q-.052,.040),(q-.060,.030),(SKIRT+.030,.018),(SKIRT+.020,.004),(SKIRT-.02,-.01)],TG,0,0,0,128,e,(0,0,rnd.uniform(0,6)))
    for i in range(GEMS): t=math.radians(-135+270*i/(GEMS-1)); r=(SKIRT+q-.040)/2+.012; stone(r*math.sin(t),r*math.cos(t),.030,.0290,e,None)
    turn([(SKIRT+.012,.0004),(SKIRT-.03,.001)],VOID,0,0,.004,72,e); gknob(0,0,.010,SKIRT/1.02,knobcream('kp%d'%k,k*1.7,k*.9,rnd.random(),(.80,.62,.95,.70,.85,.60,.90,.72,1.,.62,.82,.66,.92,.74)[k]),e,72,.80,.80)
for k in range(14): dial(k,KX[k%7],KY[k//7])
window(*DISP,PZ+.01,.05)
for x,y in LAMPS: a,b=U(x,y,PZ); stone(a,b,PZ,.062)
# ---------------------------------------------------------------- light: a window behind on the left, the room in the lacquer
K_=area((-9.,12.,11.),(-.5,-.2,.2),3.4,3.4,2500,(1.,.955,.89)); K2=area((-9.,12.,11.),(-.5,-.2,.2),3.4,3.4,2500,(1.,.955,.89),False); LQ=bpy.data.collections.new('lacquer'); RE=bpy.data.collections.new('rest'); [(LQ if o.name.split('.')[0] in('body','side','maple') else RE).objects.link(o) for o in s.objects if o.type=='MESH']; K_.light_linking.receiver_collection=RE; K2.light_linking.receiver_collection=LQ; area((13.,3.,9.),(2.,-1.,.3),4.,4.,420,(.55,.74,1.)); area((1.,15.5,4.6),(0,2.5,.0),21.,.45,560,(.90,.96,1.)); area((-15.5,1.5,4.2),(-7.,1.,0),.45,9.,240,(1.,.95,.88));      # two thin lights behind: the edge of the lacquer
area((1.,-13.,8.),(0,-2.,.2),9.,2.,200,(1.,.86,.70)); KF=bpy.data.collections.new('knobs on the guitar'); [KF.objects.link(o) for o in ONG]; FL=area((-5.6,-9.,6.),(-5.3,-.3,.2),2.6,1.6,130,(1.,.93,.82)); FL.light_linking.receiver_collection=KF; FL.light_linking.blocker_collection=KF      # the figures are read where the cap's shadow falls: a little light from the front
def room():
    h,w=800,1100; im=bpy.data.images.new('room',w,h,float_buffer=True); z=np.ones((h,w,4),'f4'); z[...,:3]=Q.room(w,h); im.pixels.foreach_set(z[::-1].ravel()); im.pack(); k=bpy.data.materials.new('room'); k.use_nodes=True; nt=k.node_tree; nt.nodes.clear(); n=nt.nodes.new; e=n('ShaderNodeEmission'); t=n('ShaderNodeTexImage'); t.image=im; o_=n('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.5; nt.links.new(e.outputs[0],o_.inputs[0]); me=bpy.data.meshes.new('room'); me.from_pydata([(-15,-8,17),(15,-8,17),(15,14,17),(-15,14,17)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(k); q=put(me,'room'); q.visible_camera=q.visible_diffuse=q.visible_shadow=False
room(); world((.030,.040,.050),.5)
cam=bpy.data.cameras.new('c'); cam.sensor_width=36; cam.lens=36*DIST/15.; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; co.location=(0,-math.sin(TILT)*DIST,math.cos(TILT)*DIST); co.rotation_euler=(TILT,0,0); cam.dof.use_dof=True; cam.dof.focus_distance=DIST-.25; cam.dof.aperture_fstop=3.6
r=s.render; r.resolution_x=1500; r.resolution_y=960; r.resolution_percentage=pct; s.cycles.max_bounces=6; s.cycles.glossy_bounces=4; s.cycles.diffuse_bounces=3; s.cycles.transmission_bounces=2; s.cycles.blur_glossy=.4; s.cycles.sample_clamp_indirect=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.015; s.cycles.denoising_prefilter='ACCURATE'; s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'; suf=''
if len(sys.argv)>8: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960; suf=sys.argv[9] if len(sys.argv)>9 else ''
r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; go(out+'/%s%s.exr'%(what,suf),spp)
