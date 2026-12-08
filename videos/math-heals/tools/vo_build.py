import sys, json, numpy as np, subprocess, os
sys.path.insert(0, sys.argv[1]); K=sys.argv[1]; PROJ=sys.argv[2]
from timeline import P, ts
from vo_cuts import CUTS
SR=48000
def load(n):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{K}/vo_raw/{n}.m4a','-ac','1','-ar',str(SR),
        '-af','highpass=f=80,afftdn=nf=-25','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
SRC={n:load(n) for n in ['matt','louise','seb','uno','vosh']}
def regions(a,s,e):
    x=a[int(s*SR):int(e*SR)]; h=SR//100
    env=np.sqrt(np.convolve(x**2,np.ones(SR//20)/(SR//20),'same'))[::h]
    db=20*np.log10(env+1e-9); thr=max(db.max()-38, np.percentile(20*np.log10(np.sqrt(np.convolve(a**2,np.ones(SR//20)/(SR//20),'same'))[::h]+1e-9),10)+12)
    on=db>thr; R=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            R.append([i/100,j/100]); i=j
        else: i+=1
    M=[]
    for r in R:
        if M and r[0]-M[-1][1]<0.3: M[-1][1]=r[1]
        else: M.append(r)
    return [(s+a0,s+b0) for a0,b0 in M if b0-a0>0.06]
def clip(n,s,e):
    a=SRC[n]; R=regions(a,s,e)
    if not R: R=[(s,e)]
    pad=0.07; parts=[]
    for k,(a0,b0) in enumerate(R):
        seg=a[int(max(0,a0-pad)*SR):int((b0+pad)*SR)].copy()
        f=int(0.015*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        parts.append(seg)
        if k<len(R)-1:
            g=R[k+1][0]-b0; parts.append(np.zeros(int(min(g,0.30)*SR),np.float32))  # tighten long pauses
    x=np.concatenate(parts)
    rms=np.sqrt(np.mean(x[np.abs(x)>0.01]**2)) if np.any(np.abs(x)>0.01) else 1e-3
    x*=0.11/rms; pk=np.abs(x).max()
    if pk>0.5: x*=0.5/pk
    return x
def tempo(x,f):
    if abs(f-1)<0.005: return x
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={f:.4f}','-f','f32le','-'],input=x.tobytes(),capture_output=True)
    return np.frombuffer(p.stdout,np.float32).copy()
pan={p[0]:(ts(p[1]),ts(p[2])) for p in P}
clips=[(pn,i,n,clip(n,s,e)) for pn,i,n,s,e in CUTS]
# Re-time: each panel is cut to fit its voice plus breathing room (script editor's note 2),
# Voices play at their natural pace (no speed-up); the film runs as long as they need (~7:15).
LEAD,GAP,TAIL,MINP,TARGET=0.3,0.3,0.55,4.0,390.0
by={}
for c in clips: by.setdefault(c[0],[]).append(c)
def plan(f):
    D={}
    for p in P:
        n=p[0]; d=ts(p[2])-ts(p[1])
        if n in by:
            L=by[n]; vo=sum(len(c[3])/SR for c in L)/f
            D[n]=max(MINP if n!=50 else 3.0, LEAD+vo+GAP*(len(L)-1)+TAIL)
        else: D[n]=d
    return D
lo,hi=1.0,1.25
for _ in range(40):
    m=(lo+hi)/2
    if sum(plan(m).values())>TARGET: lo=m
    else: hi=m
F=round(hi,3)
if os.environ.get('NATURAL','1')=='1': F=1.0   # group's choice: voices at natural pace, film runs longer
D=plan(F)
print('uniform voice tempo',F,'total',round(sum(D.values()),2))
old=[];new=[];t=0.0
for p in P:
    old.append(ts(p[1])); new.append(round(t,3)); t+=D[p[0]]
old.append(390); new.append(round(t,3))
out=[];AUD=[]
for p in P:
    n=p[0]; ps=new[n-1]; pe=new[n]
    if n not in by: continue
    L=by[n]; t=ps+(0.6 if n==1 else LEAD)
    for pn_,i,nm,x in L:
        x=tempo(x,F); d=len(x)/SR
        out.append(dict(panel=n,line=i,spk=nm,start=round(t,3),dur=round(d,3)))
        AUD.append((t,nm,x)); t+=d+GAP
    print(f'P{n:02d} {ps:7.2f}-{pe:7.2f} ({pe-ps:5.2f}s, was {ts(p[2])-ts(p[1])}s)  voice ends {t-GAP:7.2f}')
json.dump(dict(old=old,new=new,tempo=F),open(f'{K}/retime.json','w'))
vd=f'{PROJ}/assets/vo'; os.makedirs(vd,exist_ok=True)
for f_ in os.listdir(vd): os.remove(os.path.join(vd,f_))
for t,n,x in AUD:
    st=np.stack([x,x],1)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',f'{vd}/{t:07.3f}_{n}.wav'],input=st.astype(np.float32).tobytes())
json.dump(out,open(f'{K}/vo_times.json','w'),indent=0)
