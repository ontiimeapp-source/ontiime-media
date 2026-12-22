import logging; logging.disable(logging.CRITICAL)
import numpy as np
from sf2utils.sf2parse import Sf2File
SR=44100
_sf=Sf2File(open('/usr/share/sounds/sf2/TimGM6mb.sf2','rb'))
_pre={(p.bank,p.preset):p for p in _sf.presets if hasattr(p,'bank')}
_cache={}
def _zones(bank,prog):
    k=(bank,prog)
    if k in _cache: return _cache[k]
    p=_pre[k]; z=[]
    for pb in p.bags:
        if pb.instrument is None: continue
        for ib in pb.instrument.bags:
            if ib.sample is None: continue
            kr=ib.key_range or pb.key_range or (0,127)
            z.append((kr,ib))
    _cache[k]=z; return z
def _data(sm):
    a=np.frombuffer(sm.raw_sample_data,dtype=np.int16).astype(np.float32)/32768.0
    return a
def note(bank,prog,midi,dur,vel=0.8,rel=0.35,fixed=False,sr=SR):
    z=[(kr,ib) for kr,ib in _zones(bank,prog) if kr[0]<=midi<=kr[1]]
    if not z: return None
    kr,ib=z[0]; sm=ib.sample
    a=_data(sm)
    root=ib.base_note if ib.base_note is not None and ib.base_note>=0 else sm.original_pitch
    if fixed: ratio=1.0
    else:
        cents=(ib.tuning or 0)*100+(ib.fine_tuning or 0)+(sm.pitch_correction or 0)
        ratio=2**(((midi-root)*100+cents)/1200)
    ratio*=sm.sample_rate/sr
    need=int((dur+rel)*sr)
    ls=sm.start_loop-sm.start; le=sm.end_loop-sm.start
    looped=bool(ib.sample_loop) and 0<=ls<le<=len(a) and (le-ls)>32
    if looped:
        seg=a[ls:le]; n=int(need*ratio)+8
        reps=int(np.ceil(max(n-ls,1)/len(seg)))+1
        a=np.concatenate([a[:ls]]+[seg]*reps)
    nsrc=int(need*ratio)+4
    if nsrc>len(a):
        a=np.pad(a,(0,nsrc-len(a)))
    idx=np.arange(need)*ratio
    i0=np.floor(idx).astype(int); fr=(idx-i0).astype(np.float32)
    i0=np.clip(i0,0,len(a)-2)
    y=a[i0]*(1-fr)+a[i0+1]*fr
    att=min(0.01,dur/4); t=np.arange(need)/sr
    env=np.minimum(1,t/att)
    if not fixed:
        off=dur; r=np.where(t>off,np.exp(-(t-off)/(rel/4)),1.0); env*=r
    return (y*env*vel).astype(np.float32)
class Mix:
    def __init__(s,total,sr=SR):
        s.sr=sr; s.L=np.zeros(int(total*sr)+sr*3,np.float32); s.R=s.L.copy()
    def add(s,bank,prog,midi,t,dur,vel=0.8,pan=0.0,rel=0.35,fixed=False,gain=1.0):
        y=note(bank,prog,midi,dur,vel,rel,fixed)
        if y is None: return
        i=int(t*s.sr); n=min(len(y),len(s.L)-i)
        if n<=0: return
        gl=np.cos((pan+1)*np.pi/4)*gain; gr=np.sin((pan+1)*np.pi/4)*gain
        s.L[i:i+n]+=y[:n]*gl; s.R[i:i+n]+=y[:n]*gr
def reverb(L,R,sr=SR,sec=1.8,wet=0.2,seed=1):
    from scipy.signal import fftconvolve,butter,lfilter
    rng=np.random.default_rng(seed); n=int(sec*sr); t=np.arange(n)/sr
    out=[]
    for x in (L,R):
        ir=rng.standard_normal(n)*np.exp(-t/(sec/4.5)); b,a=butter(2,5500/(sr/2)); ir=lfilter(b,a,ir)
        ir/=np.sqrt((ir**2).sum()); w=fftconvolve(x,ir)[:len(x)]
        out.append(x*(1-wet)+w.astype(np.float32)*wet*1.6)
    return out
def master(L,R,secs,sr=SR,target_rms=0.11):
    n=int(secs*sr); L=L[:n].copy(); R=R[:n].copy()
    fi=int(0.05*sr); fo=int(2.0*sr)
    for x in (L,R):
        x[:fi]*=np.linspace(0,1,fi); x[-fo:]*=np.linspace(1,0,fo)
    st=np.stack([L,R]); st-=st.mean(1,keepdims=True)
    rms=np.sqrt((st**2).mean()); st*=target_rms/max(rms,1e-6)
    st=np.tanh(st*1.2)/1.2     # soft limit
    pk=np.abs(st).max(); st*=0.89/max(pk,1e-6)
    return st
def save(st,path,sr=SR):
    import wave
    a=(st.T*32767).astype(np.int16)
    with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())
