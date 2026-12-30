# The recorded strokes for the plugin: res/tones/strokes.ogg and bank.bin
# Source: a guitar with three single coils, recorded for this plugin (not in the repository): DIR/Open (middle pickup), DIR/NECK, DIR/PALM MUTES, one file a string,
#         frets 0 3 7 12, each softly and hard; DIR/NOISE.wav = only its hiss and hum;
#         DIR/scratch.wav = the pick over strings that are held but not pressed down, down and up, and the pick's edge along a wound string;
#         DIR/SLIDES = a finger sliding up from the 5th fret to the 6th, 7th, 9th, 12th on four strings
# python3 tools/sound/bank.py DIR
import soundfile as sf,numpy as np,os,struct,subprocess,sys
from scipy.signal import butter,sosfiltfilt,stft,istft
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
SR=48000; R=sys.argv[1]; ST={'tiefes E':(0,40),'A':(1,45),'D':(2,50),'G':(3,55),'B':(4,59),'hohes E':(5,64)}; KIND={'Open':0,'NECK':1,'PALM MUTES':2}
def load(f): x,s=sf.read(R+'/'+f); assert s==SR; return x.mean(1) if x.ndim>1 else x
db=lambda v:20*np.log10(v+1e-12); rms=lambda y:np.sqrt((y**2).mean()+1e-20)
def pitch(y,lo,hi):
    y=y-y.mean(); n=len(y); N=1<<int(np.ceil(np.log2(2*n))); w=np.hanning(n); A=np.fft.irfft(abs(np.fft.rfft(y*w,N))**2)[:n//2]; W=np.fft.irfft(abs(np.fft.rfft(w,N))**2)[:n//2]; A=A/np.maximum(W,1e-9); A/=A[0]+1e-20; a,b=int(SR/hi),min(int(SR/lo),len(A)-2); k=a+int(np.argmax(A[a:b])); d=.5*(A[k-1]-A[k+1])/(A[k-1]-2*A[k]+A[k+1]+1e-12); return 69+12*np.log2(SR/(k+d)/440),A[k]
hz=lambda n:440*2**((n-69)/12)
# ---- the strokes in a file
def strokes(d,name):
    m=load(f'{d}/{name}.wav'); s,o=ST[name]; h=sosfiltfilt(butter(2,300,'hp',fs=SR,output='sos'),m); b=192; e=db(np.sqrt((h[:len(h)//b*b].reshape(-1,b)**2).mean(1)+1e-12)); on=[]
    for i in range(6,len(e)-8):
        if e[i]>-62 and e[i:i+3].max()-np.median(e[max(0,i-8):i-1])>8 and (not on or i-on[-1]>45): on.append(i)
    q=[]
    for j,i in enumerate(on):
        a=i*b; z=(on[j+1]*b if j+1<len(on) else len(m)); y=m[a+int(.05*SR):a+int(.05*SR)+(14000 if d!='PALM MUTES' else 8000)]
        t=[(f,)+pitch(y,hz(o+f)*.95,hz(o+f)*1.05) for f in (0,3,7,12)]; t=[v for v in t if v[2]>.88 and abs(v[1]-o-v[0])<.6]
        if t: g=max(t,key=lambda v:v[2]); g=next((v for v in t if v[0]==12 and v[2]>.955*g[2]),g) if g[0]==0 else g; q.append([a,z,o+g[0],rms(m[a:a+int(.15*SR)]),g[2]])      # (an octave up fits an octave down as well)
    # what was struck twice by the detector: a finger first, then the pick
    k=[]
    for i,v in enumerate(q):
        if i+1<len(q) and q[i+1][2]==v[2] and q[i+1][0]-v[0]<.32*SR: q[i+1][0]=v[0] if q[i+1][3]<v[3]*1.25 else q[i+1][0]; continue
        k.append(v)
    need=1.4 if d!='PALM MUTES' else .9; k=[v for v in k if v[1]-v[0]>need*SR]; out=[]
    for f in (0,3,7,12):
        t=sorted([v for v in k if v[2]==o+f],key=lambda v:-v[3])
        if not t: print('   nothing:',d,name,f); continue
        cut=t[0][3]*10**(-4.0/20); hard=[v for v in t if v[3]>=cut]; soft=[v for v in t if v[3]<cut and v[3]>t[0][3]*10**(-19/20)]; per=2 if d=='PALM MUTES' or not soft else 1
        out+=[(v,0,r) for r,v in enumerate(hard[:per])]+[(v,1,r) for r,v in enumerate(sorted(soft,key=lambda v:-(v[1]-v[0]))[:per])]
        if not soft: print('   no soft one:',d,name,f)
    return m,s,out
# ---- its own hiss taken out
NF,HOP=4096,512; _,_,NZ=stft(load('NOISE.wav'),SR,nperseg=NF,noverlap=NF-HOP); NP=gaussian_filter1d((abs(NZ)**2).mean(1),2)
def clean(y,note,on,short):
    f,t,Y=stft(y,SR,nperseg=NF,noverlap=NF-HOP); P=abs(Y)**2; fr=f/hz(note); away=(abs(fr-np.round(fr))>.28)&(f>2200)&(f<6000); late=(t*SR>on+SR*(.25 if short else .6)); lev=np.ones(P.shape[1])
    if hz(note)*.25>14: q=np.median(P[away]/NP[away][:,None],0)/.69; q=gaussian_filter1d(q,3); lo=np.median(q[late]) if late.sum()>5 else 1.; lev=np.where(late,np.clip(q,0,3),min(lo,3)); lev=gaussian_filter1d(lev,2)
    post=P/np.maximum(NP[:,None]*lev[None],1e-22); G=np.zeros_like(P); fl=10**(-38/20)
    for rev in (0,1):
        prev=np.ones(len(f)); idx=range(P.shape[1]-1,-1,-1) if rev else range(P.shape[1])
        for i in idx: pri=.965*prev+.035*np.maximum(post[:,i]-1,0); g=np.maximum(pri/(2.2+pri),fl); G[:,i]=np.maximum(G[:,i],g); prev=np.minimum(g**2*post[:,i],1e6)
    # late in a note only its partials sound: what lies between them goes
    tooth=np.exp(-(np.maximum(abs(fr-np.round(fr))*hz(note)-(9+.0022*f),0)/9)**2); w=np.clip((t*SR-on-SR*(.12 if short else .30))/(SR*.35),0,1)[None]; G*=1-(1-np.maximum(tooth,.03)[:,None])*w*(hz(note)>70)
    _,o=istft(Y*G,SR,nperseg=NF,noverlap=NF-HOP); o=np.pad(o,(0,max(0,len(y)-len(o))))[:len(y)]; k=np.zeros(len(y)); a,b=max(0,on-120),on+int(.014*SR); k[a:b]=1; k[b:b+600]=np.linspace(1,0,len(k[b:b+600])); k[max(0,a-60):a]=np.linspace(0,1,a-max(0,a-60)); return o*(1-k)+y*k
# ---- the way back through the plugin's own clean amp (dsp/board.h, Amp): what comes out at INIT is the guitar as it was recorded
def bq(t,f,q,g=0):
    A=10**(g/40); w=2*np.pi*f/SR; c,s=np.cos(w),np.sin(w); al=s/(2*q)
    if t=='l': b,a=[(1-c)/2,1-c,(1-c)/2],[1+al,-2*c,1-al]
    elif t=='h': b,a=[(1+c)/2,-(1+c),(1+c)/2],[1+al,-2*c,1-al]
    elif t=='b': b,a=[1+al*A,-2*c,1-al*A],[1+al/A,-2*c,1-al/A]
    else: r=2*np.sqrt(A)*al; b,a=[A*((A+1)+(A-1)*c+r),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-r)],[(A+1)-(A-1)*c+r,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-r]
    return b,a
AMP=[('h',75,.7),('h',72,.8),('b',117.2,.8,-7.57),('b',448.2,.7,-7.38),('b',1307,.8,-8.6),('l',5000,.61),('l',6250,.6),('hs',7500,.7,-5)]
def undo(x):
    n=1<<int(np.ceil(np.log2(len(x)+16384))); z=np.exp(-2j*np.pi*np.fft.rfftfreq(n)); f=np.fft.rfftfreq(n,1/SR); H=np.ones(len(z),complex)
    for q in AMP: b,a=bq(*q); H*=(b[0]+b[1]*z+b[2]*z*z)/(a[0]+a[1]*z+a[2]*z*z)
    m=np.abs(H); want=np.clip(1/np.maximum(m,1e-6),10**(-14/20),10**(17/20)); want=np.where(f<72,want[np.searchsorted(f,72)]*(f/72)**1.5,want); want*=1/np.sqrt(1+(f/9000)**10)      # and as a filter that rings nothing forward: minimum phase
    full=np.concatenate([want,want[-2:0:-1]]); c=np.fft.ifft(np.log(np.maximum(full,1e-7))).real; w=np.zeros(n); w[0]=1; w[1:n//2]=2; w[n//2]=1; M=np.exp(np.fft.fft(c*w))[:len(z)]; return np.fft.irfft(np.fft.rfft(x,n)*M,n)[:len(x)]
rows=[]
def lift(y,t0=.25):      # where the finger leaves the string (samples), or None: from there it drops far more quickly than a string dies, and it does not come back as a beat does
    e=np.array([db(rms(y[i:i+2400])) for i in range(0,len(y)-2400,1200)])
    for j in range(int(t0/.025),len(e)-4):
        if e[j+4]<e[j]-5 and e[j+4:j+12].max()<e[j]-4.5: return max(0,j*1200-480)
    return None
for d,kind in KIND.items():
    for name in ST:
        m,s,o=strokes(d,name)
        for (a,z,note,lv,_),soft,rr in o:
            short=kind==2; L=int((1.7 if short else 3.02)*SR); pre=int(.12*SR); y=m[max(0,a-pre):min(z-int(.012*SR),a+L+2400)]; p=min(a,pre); h=np.abs(sosfiltfilt(butter(2,200,'hp',fs=SR,output='sos'),y)); en=np.array([h[i:i+240].max() for i in range(0,p+int(.55*SR),240)]); i0=max(0,(p-1200)//240); j=i0+int(np.argmax(en[i0:]>.42*en[i0:].max())); q=max(0,j*240-int(.012*SR)); on=q+int(np.argmax(h[q:]>.14*en[i0:].max())); y=clean(y,note,on,short); y=sosfiltfilt(butter(2,48,'hp',fs=SR,output='sos'),y); y=undo(y); y=y[max(0,on-int(.0035*SR)):][:L]
            if short:      # to where the gate shut, or the hand
                e=np.array([rms(y[i:i+480]) for i in range(0,len(y)-480,480)]); top=e[:12].max(); q=np.where(e<top*10**(-58/20))[0]; q=q[q>12]; L2=(q[0]*480 if len(q) else len(y)); y=y[:L2]; k=int(min(.09*SR,len(y)//3))
            else: k=int(.05*SR)
            y=y if short or (c:=lift(y,.6)) is None else y[:c]      # (1.5: two of them were shortened in the finished bank)
            n,c=pitch(y[int((.06 if short else .3)*SR):int((.30 if short else 1.4)*SR)],hz(note)*.94,hz(note)*1.06); y[:96]*=np.linspace(0,1,96)**2; y[-k:]*=np.linspace(1,0,k)**2; rows.append(dict(kind=kind,str=s,note=note,soft=soft,rr=rr,y=y,cent=(n-note)*100 if c>.9 else 0.,lv=rms(y[:int(.15*SR)])))
# ---- dead strings: whole strokes over all six, down (kind 3) and up (4), and the pick along a string (5); where they lie in the file, in seconds
SCR={3:(.311,1.524,9.706,10.080,11.570,11.923,12.300,13.632,15.506,39.145,39.670,46.659),4:(1.132,9.886,10.987,11.362,12.110,12.840,34.647,36.872,39.341,47.200),5:((24.19,.50),(25.17,.52),(26.07,.54),(27.40,.88),(33.02,.36),(39.88,.55),(30.38,.80))}
def scrape(y):      # its hiss out, nothing else
    f,t,Y=stft(y,SR,nperseg=1024,noverlap=768); n=np.interp(f,np.arange(len(NP))*SR/NF,NP)*NF/1024; P=abs(Y)**2; G=np.maximum(1-1.6*n[:,None]/np.maximum(gaussian_filter1d(gaussian_filter1d(P,1.2,axis=0),1.2,axis=1),1e-22),.02); _,o=istft(Y*G,SR,nperseg=1024,noverlap=768); return np.pad(o,(0,max(0,len(y)-len(o))))[:len(y)]
scr=load('scratch.wav'); shots=[]
for kind,q in SCR.items():
    for rr,v in enumerate(q):
        if kind<5:
            a=int((v-.02)*SR); e=np.abs(scr[a:a+int(.12*SR)]); on=a+int(np.argmax(e>.05*e.max())); L=int(.34*SR); h=np.array([rms(scr[i:i+480]) for i in range(on+int(.12*SR),on+L,480)]); up=[i for i in range(1,len(h)) if h[i]>2.5*h[:i].min() and h[i]>.012]; L=min(L,int(.12*SR)+(up[0]-1)*480) if up else L; pre=int(.004*SR); y=scr[on-pre:on+L]; k=int(min(.11*SR,L*.5)); y=y.copy(); y[-k:]*=np.linspace(1,0,k)**1.5
        else: a=int(v[0]*SR); y=scrape(scr[a:a+int(v[1]*SR)]); k=int(.05*SR); y[:k//2]*=np.linspace(0,1,k//2)**2
        y=np.pad(y,(2000,0)); y=sosfiltfilt(butter(2,55,'hp',fs=SR,output='sos'),y); y=undo(y)[2000:]; y[:96]*=np.linspace(0,1,96)**2; y[-k:]*=np.linspace(1,0,k) if kind==5 else 1.; y[-48:]*=np.linspace(1,0,48); shots.append(dict(kind=kind,str=0,note=0,soft=0,rr=rr,y=y,cent=0.,lv=rms(y[:int(.09*SR)]) if kind<5 else rms(y)))
# ---- slides: the finger as it was recorded, from the note before to the note after (kind 6 up, 7 down). (file, string, open note): (fret it arrives at, search from .. to, last moment), in seconds
SL={('tiefe E SLides',0,40):((6,2.0,2.8,5.05),(7,8.7,9.6,12.0),(9,14.8,15.6,16.85),(12,20.3,20.95,21.75),(12,24.8,25.4,26.4)),('A',1,45):((6,2.0,2.5,3.4),(7,5.7,6.3,7.42),(9,9.5,10.1,11.32),(12,13.05,13.75,15.1)),
    ('G',3,55):((6,1.7,2.2,3.4),(7,5.8,6.4,7.3),(9,10.0,10.6,12.05),(12,14.4,15.1,16.35)),('hohes E',5,64):((6,1.8,2.3,3.55),(7,6.0,6.5,7.6),(9,8.9,9.4,10.65),(12,13.1,13.7,15.05))}
def frets(m,o,z,t0,t1):      # when the finger passes each fret: the path through "which fret's period fits best" that only goes up
    T=np.arange(int(t0*SR),int(t1*SR),48); S=[]
    for k in range(5,z+1):
        best=None
        for dc in (-.05,.05,.15,.25,.35):
            P=SR/hz(o+k+dc); L=int(round(P)); w=int(1.5*P); r=[]
            for t in T: i=t-(w+L)//2; a,b=m[i:i+w],m[i+L:i+L+w]; r.append((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-15))
            best=np.array(r) if best is None else np.maximum(best,r)
        S.append(best)
    S=np.array(S); D=S[:,0].copy(); D[1:]=-1e9; B=[]
    for j in range(1,len(T)): up=np.r_[-1e9,D[:-1]]; b=up>D; D=np.where(b,up,D)+S[:,j]; B.append(b)
    i=len(S)-1; st=[]
    for j in range(len(T)-1,0,-1):
        if B[j-1][i]: st.append(int(T[j])); i-=1
    return st[::-1]
def join(a,b,P,x):      # a, then b, over x samples, b moved by up to a period to where the waves meet; also: how much of b was left out
    x=min(x,len(a)//2,len(b)//2); q=a[-x:]; L=[(q*b[i:i+x]).sum()/np.sqrt((b[i:i+x]**2).sum()+1e-12) for i in range(0,max(1,min(int(P)+1,len(b)-x)))]; i=int(np.argmax(L)); f=np.linspace(0,1,x); f=f*f*(3-2*f); return np.concatenate([a[:-x],q*(1-f)+b[i:i+x]*f,b[i+x:]]),i
LEAD=int(.026*SR); seen=0
def bent(y,by): n=int(len(y)/2**(by/12)); return CubicSpline(np.arange(len(y)),y)(np.arange(n)*2**(by/12)) if abs(by)>.01 else y      # so many semitones higher
def after(a,b,P,step):      # b begins with the finger landing: that stays whole; a ends where the waves meet, and the step in loudness is the one that was played
    x=int(.0025*SR); q=[(a[len(a)-i-x:len(a)-i]*b[:x]).sum()/np.sqrt((a[len(a)-i-x:len(a)-i]**2).sum()+1e-12) for i in range(min(int(P)+1,len(a)-x-1))]; i=int(np.argmax(q)); a=a[:len(a)-i]; b=b*step*rms(a[-480:])/rms(b[96:576]); f=np.linspace(0,1,x); f=f*f*(3-2*f); return np.concatenate([a[:-x],a[-x:]*(1-f)+b[:x]*f,b[x:]]),len(a)-x
for (name,s,o),q in SL.items():
    m=load('SLIDES/'+name+'.wav'); m=sosfiltfilt(butter(2,55,'hp',fs=SR,output='sos'),scrape(m)); m=undo(m)
    raw=load('SLIDES/'+name+'.wav'); steps_=[frets(raw,o,z,t0,t1) for z,t0,t1,_ in q]; land,ring=[],[]      # every fret he landed on (which, the sound, how much louder than before), and the string ringing on some
    for (z,_,_,end),st in zip(q,steps_):
        for i in range(len(st)-1): a=st[i]-int(.0012*SR); land.append((6+i,m[a:st[i+1]-int(.002*SR)],rms(m[a+96:a+576])/rms(m[a-480:a])))
        ring+=[(5,m[st[0]-int(.090*SR):st[0]-int(.004*SR)]),(z,m[int(end*SR)-int(.30*SR):int(end*SR)-int(.20*SR)])]
    for (z,t0,t1,end),st in zip(q,steps_):
        n=len(st); e=int(end*SR); per=[SR/hz(o+5+i) for i in range(n+1)]
        for speed,most in ((0,1e9),(1,.040),(2,.015)) if n>1 else ((0,1e9),):
            for down in (0,1):
                last=m[st[-1]-int(.0012*SR)*down:min(e,st[-1]+int(1.5*SR))]; marks=[]
                if not down:      # as it was played; the time on each fret as long as this speed lets it
                    y=m[st[0]-int(.075*SR):st[0]]
                    for i in range(n):
                        marks.append(len(y)); p=m[st[i]:st[i+1]] if i<n-1 else last
                        if i<n-1:
                            want=max(int(most*SR) if most<1e8 else 10**9,int(2.1*per[i+1]))
                            if len(p)>want*1.15 and len(p)>3*per[i+1]: h=want//2; p,_=join(p[:h+int(.35*per[i+1])],p[len(p)-(want-h)-int(1.0*per[i+1]):],per[i+1],int(.8*per[i+1]))
                        y=np.concatenate([y,p])
                else:      # down was not recorded: the frets he landed on, in the other order, each tuned to where it is needed
                    f,p=min(ring,key=lambda v:abs(v[0]-(z+n))); y=bent(p,z+n-f)[-int(.070*SR):]
                    for i in range(n):
                        if i<n-1:
                            want=min(st[i+1]-st[i],int(most*SR) if most<1e8 else 10**9); to=z+n-1-i; P=SR/hz(o+to); want=max(want,int(2.1*P)); pool=[(abs(f-to)+9*max(0,1-len(v)*2**(-(to-f)/12)/want)+(1.5 if i and j==used else 0),j) for j,(f,v,_) in enumerate(land)]
                            used=min(pool)[1]; f,v,up=land[used]; p=bent(v,to-f)[:want]
                        else: p=last; up=rms(last[96:576])/rms(m[st[-1]-480:st[-1]]); to=z
                        y,at_=after(y,p,SR/hz(o+to+1),min(1.3,max(.6,up))); marks.append(at_)
                y=y.copy(); k=int(.05*SR); y[-k:]*=np.linspace(1,0,k)**2; note=o+z; t,c=pitch(y[marks[-1]+int(.45*SR):][:int(.6*SR)],hz(note)*.95,hz(note)*1.05)
                rows.append(dict(kind=6+down,str=s,note=note,soft=0,rr=speed,y=y,cent=(t-note)*100 if c>.9 else 0.,lv=1.,g=1.,marks=marks,take=seen)); seen+=1
# loudness: as it was played, single strokes pulled together; soft ones brought up to the hard ones (how hard is the key's business)
ref=np.exp(np.mean([np.log(r['lv']) for r in rows if r['kind']<2 and not r['soft']])); sf_=np.exp(np.mean([np.log(r['lv']) for r in rows if r['kind']<2 and r['soft']]))
for r in rows:
    if r['kind']>5: continue
    c=(sf_ if r['soft'] else ref); mean=np.exp(np.mean([np.log(q['lv']) for q in rows if q['kind']==r['kind'] and q['soft']==r['soft']])); r['g']=.25/c*(mean/r['lv'])**.92
for r in shots: r['g']=(.36 if r['kind']<5 else .10)/r['lv']      # one hand, one force: how hard is the key's business
rows+=shots
pcm=[np.zeros(64,'f4')]; at=64; out=[]
for r in rows:
    y=r['y']*r['g']; p=abs(y).max()
    if r['kind']<6: out.append((r['note'],r['str'],r['soft']|r['kind']<<1,r['rr'],at,len(y),0,0,r['cent'],p/.92))
    else:      # one recording serves for every way that ends where it ends: it is entered shortly before the fret where that way begins
        M=r['marks']; D=[LEAD if i==0 else min(LEAD,M[i]-M[i-1]-48) for i in range(len(M))]; [out.append((r['note'],r['str'],r['kind']<<1,r['rr'],at+M[i]-D[i],len(y)-M[i]+D[i],M[-1]-M[i]+D[i],len(M)-i,r['cent'],p/.92)) for i in range(len(M))]
    pcm+=[(y/p*.92).astype('f4'),np.zeros(128,'f4')]; at+=len(y)+128
os.makedirs('res/tones',exist_ok=True); a=np.concatenate(pcm+[np.zeros(4096,'f4')]); a.tofile('/tmp/s.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','/tmp/s.f32','-c:a','libvorbis','-q:a','7','-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact','res/tones/strokes.ogg'],check=True)
with open('res/tones/bank.bin','wb') as h:
    h.write(struct.pack('<4sii',b'LUF3',len(out),len(a))); [h.write(struct.pack('<iiiiiiiiff',*o)) for o in out]
print('   dead strings, ms:',[round(len(r['y'])/48) for r in shots])
[print('   loud:',r['kind'],r['str'],r['note'],r['soft'],round(o[9],2)) for r,o in zip([q for q in rows if q['kind']<6],out) if o[9]>1.6]
print(len(out),'strokes',{k:sum(r['kind']==k for r in rows) for k in range(8)},round(len(a)/SR),'s',os.path.getsize('res/tones/strokes.ogg')//1000,'kB; cents',np.percentile([o[8] for o in out],[0,50,100]).round(1),'peaks',np.percentile([o[9] for o in out],[0,50,100]).round(2),'mutes ms',np.percentile([len(r['y'])/48 for r in rows if r['kind']==2],[0,50,100]).round())
