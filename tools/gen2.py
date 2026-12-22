import numpy as np, sampler as S
from sampler import Mix
OUT="/mnt/user-data/outputs/musica2/"
import os; os.makedirs(OUT,exist_ok=True)
Q={'M':[0,4,7],'m':[0,3,7],'M7':[0,4,7,11],'m7':[0,3,7,10],'7':[0,4,7,10]}
MAJ=[0,2,4,5,7,9,11]; MIN=[0,2,3,5,7,8,10]
def scale_notes(root,minor,lo,hi):
    sc=MIN if minor else MAJ
    return [n for n in range(lo,hi+1) if (n-root)%12 in sc]
def build(name,bpm,prog,minor,rootkey,secs=30,seed=1,
          arp=None,arp_prog=0,mel=None,mel_prog=0,bass=None,pad=None,drums=None,chords=None,sparkle=None,swing=0.0):
    rng=np.random.default_rng(seed); beat=60/bpm; bar=4*beat
    nbars=int(secs/bar)+1; m=Mix(nbars*bar)
    for b in range(nbars):
        r,q=prog[b%len(prog)]; t0=b*bar; cn=[r+i for i in Q[q]]
        # bass
        if bass:
            bp,bg=bass
            pat=[0,1.5,2,3.5] if bass!='long' else [0]
            for p in [0,2] if bg<0.5 else [0,1.5,2,3]:
                m.add(0,bp,r-12 if r>=45 else r,t0+p*beat,beat*1.6,0.7,pan=-0.15,gain=abs(bg) if bg>0 else 0.6)
        # pad
        if pad:
            for n in cn: m.add(0,pad[0],n+(0 if n>=48 else 12),t0,bar,0.55,pan=rng.uniform(-.5,.5),rel=1.0,gain=pad[1])
        # chords comping (piano/epiano) on beats
        if chords:
            cp,cg,pat=chords
            for p in pat:
                for n in cn: m.add(0,cp,n+12 if n<55 else n,t0+p*beat,beat*0.9,0.5,pan=0.1,gain=cg)
        # arpeggio (8th notes)
        if arp:
            ap,ag=arp
            ups=cn+[cn[0]+12,cn[1]+12,cn[2]+12]
            seq=[0,1,2,3,2,1,4,2] if arp_prog==0 else [0,2,1,3,4,3,2,1]
            for i,k in enumerate(seq):
                n=ups[k%len(ups)]+12
                tt=t0+i*beat/2+(swing*beat/2 if i%2 else 0)
                m.add(0,ap,n,tt,beat*1.2,0.5+0.12*(i%2==0),pan=-0.25+0.05*i,gain=ag)
        # melody
        if mel:
            mp,mg,density=mel
            sc=scale_notes(rootkey,minor,72,88)
            ct=[n+12 for n in cn if True]
            pos=[0,1,2,3] if density<1 else [0,0.5,1.5,2,3,3.5]
            cur=rng.choice(ct)
            for p in pos:
                if rng.random()<density-0.2 or p==0:
                    near=[n for n in sc if abs(n-cur)<=4] or sc
                    cur=int(rng.choice(near)); 
                    if p in (0,2): 
                        cands=[n for n in sc if (n-r)%12 in (0,3,4,7,10,11)]
                        cur=int(min(cands,key=lambda x:abs(x-cur)))
                    m.add(0,mp,cur,t0+p*beat,beat*(0.9 if density>=1 else 1.6),0.6,pan=0.3,gain=mg)
        if sparkle:
            sp,sg=sparkle
            for p in (1.5,3.5):
                if rng.random()<0.6: m.add(0,sp,cn[2]+24,t0+p*beat,beat,0.4,pan=rng.uniform(-.6,.6),gain=sg)
        if drums:
            for p in range(4):
                if drums.get('kick') and p in (0,2): m.add(128,0,36,t0+p*beat,0.3,0.7,fixed=True,gain=drums['kick'])
                if drums.get('snare') and p in (1,3): m.add(128,0,38,t0+p*beat,0.3,0.5,fixed=True,gain=drums['snare'])
                if drums.get('hat'):
                    for h in (0,0.5): m.add(128,0,42,t0+(p+h)*beat,0.1,0.3+0.15*(h==0),fixed=True,gain=drums['hat'],pan=0.2)
                if drums.get('shaker'):
                    for h in (0.5,): m.add(128,0,70,t0+(p+h)*beat,0.1,0.35,fixed=True,gain=drums['shaker'],pan=-0.2)
    L,R=S.reverb(m.L,m.R,wet=0.22,seed=seed)
    st=S.master(L,R,secs); S.save(st,OUT+name+".wav")
    x=st; print(name,"rms",round(float(np.sqrt((x**2).mean())),3),"peak",round(float(abs(x).max()),2))
C,D,E,F,G,A,B=60,62,64,65,67,69,71
# 1 mañana cálida (nylon arp + piano melody)
build("01_manana-calida",96,[(C,'M'),(G,'M'),(A,'m'),(F,'M')],False,C,seed=11,arp=(24,0.9),mel=(0,0.7,1.0),bass=(32,0.7),pad=(89,0.25))
# 2 tarde bossa
build("02_tarde-ligera",88,[(F,'M7'),(E,'m7'),(D,'m7'),(C,'M7')],False,F,seed=22,chords=(4,0.35,[0,1.5,2.5]),mel=(11,0.8,1.0),bass=(32,0.8),drums={'hat':0.25,'kick':0.5},swing=0.2)
# 3 noche calma
build("03_noche-calma",68,[(A,'m'),(F,'M'),(C,'M'),(G,'M')],True,A,seed=33,arp=(0,0.8),arp_prog=1,pad=(48,0.45),sparkle=(46,0.5),bass=(32,-0.6))
# 4 camino alegre
build("04_camino-alegre",112,[(G,'M'),(D,'M'),(E,'m'),(C,'M')],False,G,seed=44,arp=(25,0.8),mel=(12,0.8,1.2),bass=(32,0.8),drums={'kick':0.6,'hat':0.3,'snare':0.4})
# 5 navidad suave
build("05_navidad-suave",84,[(C,'M'),(A,'m'),(F,'M'),(G,'7')],False,C,seed=55,arp=(0,0.7),mel=(9,0.6,0.8),pad=(48,0.35),bass=(32,0.5),sparkle=(9,0.4))
# 6 curiosa pizzicato
build("06_curiosa-pizzicato",104,[(A,'m'),(D,'m'),(G,'M'),(C,'M')],True,A,seed=66,arp=(12,0.7),arp_prog=1,mel=(45,0.8,1.2),bass=(32,0.7),drums={'shaker':0.5,'kick':0.35})
# 7 emotiva piano + cuerdas
build("07_emotiva",76,[(F,'M'),(C,'M'),(D,'m'),(70,'M')],False,F,seed=77,arp=(0,0.8),pad=(48,0.5),mel=(46,0.5,0.7),bass=(32,-0.5))
# 8 motivadora
build("08_motivadora",118,[(D,'M'),(A,'M'),(71,'m'),(G,'M')],False,D,seed=88,arp=(25,0.8),chords=(0,0.3,[0,2]),mel=(0,0.5,1.0),bass=(32,0.9),drums={'kick':0.8,'snare':0.5,'hat':0.35})
