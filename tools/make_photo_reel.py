import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE)
from brand import *
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2, subprocess
W,H,FPS=1080,1920,30; U=ROOT+"/assets/photos/"
P=dict(back='car-backseat-bags.jpg',bed='football-gear-on-bed.jpg',swim='swim-bag-door.jpg',bleach='bleachers-coffee-phone.jpg',cars='school-queue-windshield.jpg',gate='two-adults-school-gate.jpg',mount='phone-mount-school-gate_crop-top-sign.jpg',hall='backpack-hallway_blur-cereal-box.jpg',pgate='parent-phone-school-gate.jpg',fridge='busy-fridge-notes.jpg',coffee='coffee-phone-morning.jpg',fog='football-field-fog-parking.jpg',night='hand-phone-night-table.jpg',door='backpacks-by-door.jpg',rain='rain-school-gate-umbrellas.jpg',traffic='traffic-light-phone-mount.jpg',lunch='lunchboxes-sunday-table.jpg',pool='pool-bench-towels.jpg',corr='sports-corridor-bags.jpg',kitchen='kitchen-breakfast-bags.jpg',thermos='football-thermos-boots.jpg',grand='grandparents-hallway.jpg',costume='costume-bed-carnaval.jpg',summer='summer-door-flipflops.jpg')
CLIPS=dict(clip_people=('personas-paraguas.mp4',4.0),clip_grand=('abuelos-caminando.mp4',2.2))
FOX=dict(lunch=0.47)
CROP=dict(mount=(0,0.30,1,1.0))
BLUR=dict(hall=[(0.12,0.37,0.33,0.51)])
FOC=dict(back=0.5,bed=0.5,swim=0.5,bleach=0.4,cars=0.5,gate=0.55,mount=0.5,hall=0.5,pgate=0.5,fridge=0.4,coffee=0.5,fog=0.5,night=0.5,door=0.5,rain=0.5,traffic=0.5,lunch=0.5,pool=0.5,corr=0.5,kitchen=0.5,thermos=0.5,grand=0.5,costume=0.5,summer=0.5,clip_people=0.5,clip_grand=0.5)
def load_photo(k):
    if k in CLIPS: return load_clip(k)
    im=Image.open(U+P[k]).convert("RGB"); return grade(im,k)
def load_clip(k):
    f,mx=CLIPS[k]; cap=cv2.VideoCapture(ROOT+"/assets/clips/"+f); out=[]
    while len(out)<int(mx*FPS):
        ok,fr=cap.read()
        if not ok: break
        out.append(grade(Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)),k))
    return out
def grade(im,k):
    w,h=im.size
    for (a,b,c,d) in BLUR.get(k,[]):
        box=(int(a*w),int(b*h),int(c*w),int(d*h)); r=im.crop(box).filter(ImageFilter.GaussianBlur(max(w,h)//40)); im.paste(r,box)
    if k in CROP:
        a,b,c,d=CROP[k]; im=im.crop((int(a*w),int(b*h),int(c*w),int(d*h))); w,h=im.size
    s=max(W/w,H/h); im=im.resize((int(w*s+1),int(h*s+1)),Image.LANCZOS)
    x=int((im.width-W)*FOX.get(k,0.5)); y=int((im.height-H)*FOC[k]); a=np.asarray(im.crop((x,y,x+W,y+H))).astype(np.float32)
    yy=np.linspace(0,1,H)[:,None,None]
    g=0.22+0.45*np.exp(-((yy-0.52)/0.24)**2)+0.4*(yy>0.85)*(yy-0.85)/0.15
    a=a*(1-g)+np.array(NAVY,np.float32)*g
    return cv2.cvtColor(a.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)
def text_layer(pill,lines,sub):
    c=Canvas(W,H,(0,0,0))   # render on black and white to recover alpha
    def draw(bgc):
        c=Canvas(W,H,bgc)
        c.pill(70,330,pill,F("Bold",38),bg=GREEN,fg=DARK,px=34,h=84)
        mx=max(len(t) for t,_ in lines); sz=122 if mx<=11 else (104 if mx<=15 else 88)
        fo=F("Bold",sz); ty=560
        for t,col in lines: c.text((72,ty+5),t,fo,(0,0,0)); c.text((70,ty),t,fo,col); ty+=int(sz*1.18)
        if sub:
            ty+=26; sf=F("Medium",44); sl=c.wrap(sub,sf,860); bh=len(sl)*62+44; bw=max(c.width(l,sf) for l in sl)+64
            c.rr((70,ty,70+bw,ty+bh),26,fill=NAVY2); yy=ty+22
            for l in sl: c.text((102,yy),l,sf,WHITE); yy+=62
        c.mark(70,1500,0.34); c.text((140,1508),"ontiime.app",F("Bold",40),WHITE)
        return np.asarray(c.im.resize((W,H),Image.LANCZOS)).astype(np.float32)
    b=draw((0,0,0)); w=draw((255,255,255))
    alpha=1-(w-b).mean(2)/255.0; alpha=alpha.clip(0,1)
    col=np.where(alpha[...,None]>0.01,b/np.maximum(alpha[...,None],1e-3),0).clip(0,255)
    ys,xs=np.where(alpha>0.01); y0,y1=ys.min(),ys.max()+1
    return col[y0:y1,:,::-1].astype(np.float32),alpha[y0:y1,:].astype(np.float32),y0   # BGR
def cta_frame():
    c=Canvas(W,H,NAVY); 
    for i in range(H):   # soft gradient
        pass
    c.mark(70,220,0.6)
    c.text((70,520),"Quién lleva,",F("Bold",110),WHITE); c.text((70,645),"quién recoge",F("Bold",110),WHITE); c.text((70,770),"y a qué hora.",F("Bold",110),GREEN)
    c.para(70,960,"Un calendario compartido, con avisos, para que nadie se olvide.",F("Medium",44),MUTED,900,64)
    ap=Image.open(ROOT+"/assets/app_crop.png").convert("RGB"); r=900/ap.width; ap=ap.resize((900,int(ap.height*r)),Image.LANCZOS).crop((0,0,900,340))
    m=Image.new("L",ap.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,ap.width,ap.height],30,fill=255)
    c.im.paste(ap.resize((ap.width*SS,ap.height*SS)),(70*SS,1170*SS),m.resize((ap.width*SS,ap.height*SS)))
    c.pill(70,1610,"Descárgala gratis · enlace en la bio",F("Bold",36),px=32,h=80)
    return cv2.cvtColor(np.asarray(c.im.resize((W,H),Image.LANCZOS)),cv2.COLOR_RGB2BGR)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def scene_img(photo,u,layer,t_in,lt=0):
    if isinstance(photo,list): z=1.0; photo=photo[min(int(lt*FPS),len(photo)-1)]
    else: z=1.0+0.09*u
    M=np.float32([[z,0,(W-W*z)*0.5],[0,z,(H-H*z)*0.5]])
    f=cv2.warpAffine(photo,M,(W,H),flags=cv2.INTER_LINEAR)
    if layer is not None:
        col,al,y0=layer; k=ease(t_in/0.35) if t_in is not None else 1.0
        if k>0:
            dy=int((1-k)*26); h=col.shape[0]; ya=min(y0+dy,H-h)
            reg=f[ya:ya+h].astype(np.float32); a=(al*k)[...,None]
            f[ya:ya+h]=(reg*(1-a)+col*a).astype(np.uint8)
    return f
def render(name,scenes,music,out,dur=13.0):
    photos=[load_photo(k) for k,_,_,_ in scenes]; layers=[text_layer(p,l,s) for _,p,l,s in scenes]
    cta=cta_frame(); n=len(scenes); seg=(dur-3.0)/n; xf=0.3
    ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-ss","0","-t",str(dur),"-i",music,
        "-af",f"afade=t=out:st={dur-1.6}:d=1.6,volume=0.9","-c:v","libx264","-profile:v","high","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-ar","44100","-b:a","160k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for fi in range(int(dur*FPS)):
        t=fi/FPS; i=min(int(t/seg),n)
        def sc(j,tt):
            if j>=n: return cta
            s0=j*seg; return scene_img(photos[j],(tt-s0)/(seg+xf),layers[j],None if j==0 else tt-s0-0.1,tt-s0)
        f=sc(i,t)
        if i<n-1+1 and t>(i+1)*seg-xf:      # crossfade to next
            a=ease((t-((i+1)*seg-xf))/xf); g=sc(i+1,t); f=cv2.addWeighted(f,1-a,g,a,0)
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait()

M=ROOT+"/assets/music/"
R={
"r1_carga-coche":([("back","EL COCHE, 7:50",[("¿Quién se",WHITE),("acuerda de",WHITE),("todo esto?",GREEN)],"Mochila, bolsa, merienda…"),
   ("bed","LA NOCHE ANTES",[("Botas, camiseta,",WHITE),("espinilleras…",GREEN)],"Y la hora del partido"),
   ("swim","MARTES",[("Piscina el martes.",WHITE),("Fútbol el miércoles.",GREEN)],None),
   ("bleach","SÁBADO, 9:30",[("¿Y quién",WHITE),("lleva a quién?",GREEN)],None)],M+"04_camino-alegre.mp3"),
"r2_cola-cole":([("cars","16:25, PUERTA DEL COLE",[("La cola del",WHITE),("cole, desde",WHITE),("dentro",GREEN)],None),
   ("gate","EN LA PUERTA",[("Siempre la",WHITE),("misma pregunta",GREEN)],None),
   ("mount","EN EL COCHE",[("«¿Recoges tú",WHITE),("o recojo yo?»",GREEN)],None),
   ("hall","Y EN CASA",[("…y la mochila",WHITE),("otra vez aquí",GREEN)],None)],M+"02_tarde-ligera.mp3"),
"r3_domingo-noche":([("hall","DOMINGO, 21:00",[("¿Está todo",WHITE),("listo para",WHITE),("mañana?",GREEN)],"Mochila, bolsa, toalla…"),
   ("swim","¿TOALLA? ¿GAFAS?",[("¿Hoy piscina",WHITE),("o fútbol?",GREEN)],None),
   ("bed","¿Y LA CAMISETA?",[("Todo, la noche",WHITE),("antes. Siempre.",GREEN)],None)],M+"03_noche-calma.mp3"),
"r4_dos-adultos":([("gate","DOS ADULTOS, UN COLE",[("Dos adultos.",WHITE),("Un cole.",WHITE),("Una pregunta.",GREEN)],None),
   ("cars","16:25",[("¿Quién recoge",WHITE),("hoy?",GREEN)],None),
   ("bleach","SÁBADO",[("¿Quién lleva",WHITE),("el sábado?",GREEN)],None),
   ("mount","Y SI CAMBIA…",[("¿Quién se",WHITE),("entera?",GREEN)],None)],M+"01_manana-calida.mp3"),
"r5_propositos":([("gate","PROPÓSITO 2027",[("Este año,",WHITE),("nadie pregunta",WHITE),("«¿quién recoge?»",GREEN)],None),
   ("bed","LA NOCHE ANTES",[("Todo listo",WHITE),("antes de dormir",GREEN)],None),
   ("cars","16:25",[("Sin mensajes",WHITE),("de última hora",GREEN)],None),
   ("bleach","SÁBADOS",[("Todos sabiendo",WHITE),("a qué hora",GREEN)],None)],M+"08_motivadora.mp3"),
"r7_vacaciones":([("pgate","16:25, PUERTA DEL COLE",[("Todos miramos",WHITE),("el móvil:",WHITE),("¿hoy recoges tú?",GREEN)],None),
   ("door","VUELTA A LA RUTINA",[("Mochilas,",WHITE),("abrigos, bolsas…",GREEN)],None),
   ("night","LA NOCHE ANTES",[("¿Quién lleva",WHITE),("mañana?",GREEN)],None)],M+"05_navidad-suave.mp3"),
"r8_nevera":([("fridge","TU NEVERA, ENERO",[("¿Cuántos papeles",WHITE),("hay en tu",WHITE),("nevera?",GREEN)],None),
   ("coffee","LUNES, 7:45",[("Y tú buscando",WHITE),("el horario",GREEN)],None),
   ("pgate","16:25",[("«¿Recoges tú",WHITE),("o recojo yo?»",GREEN)],None),
   ("night","POR LA NOCHE",[("Todo en un",WHITE),("solo calendario",GREEN)],None)],M+"07_emotiva.mp3"),
"r9_sabado-niebla":([("fog","SÁBADO, 8:30",[("Partido, niebla",WHITE),("y ni idea de",WHITE),("a qué campo",GREEN)],None),
   ("bed","LA NOCHE ANTES",[("¿Está la camiseta",WHITE),("en la bolsa?",GREEN)],None),
   ("fog","PARKING DEL CAMPO",[("¿Quién lleva?",WHITE),("¿Quién recoge?",GREEN)],None)],M+"04_camino-alegre.mp3"),
"r10_no-me-digas":([("door","NO ME DIGAS QUE NO TE HA PASADO",[("Sales corriendo",WHITE),("y falta algo",WHITE),("en la bolsa",GREEN)],None),
   ("coffee","LUNES, 7:45",[("¿Hoy quién lleva?",WHITE),("¿Tú o yo?",GREEN)],None),
   ("pgate","16:25",[("¿Y quién",WHITE),("recoge hoy?",GREEN)],None),
   ("night","21:00",[("Mañana, otra vez",WHITE),("la misma pregunta",GREEN)],None)],M+"02_tarde-ligera.mp3"),
"r11_lluvia":([("rain","LLUVIA, 16:25",[("¿Quién recoge",WHITE),("hoy con esta",WHITE),("lluvia?",GREEN)],None),
   ("clip_people","PUERTA DEL COLE",[("Todos esperando…",WHITE),("¿y tú?",GREEN)],None),
   ("traffic","EN EL COCHE",[("«Voy tarde,",WHITE),("¿puedes recoger",WHITE),("tú?»",GREEN)],None)],M+"05_navidad-suave.mp3"),
"r12_domingo-fiambreras":([("lunch","DOMINGO, 21:00",[("¿Fiambreras,",WHITE),("mochilas y",WHITE),("todo listo?",GREEN)],None),
   ("pool","¿TOALLA? ¿GAFAS?",[("¿Hoy piscina",WHITE),("o fútbol?",GREEN)],None),
   ("corr","EL POLIDEPORTIVO",[("¿Y quién",WHITE),("lleva a quién?",GREEN)],None),
   ("kitchen","LUNES, 7:40",[("Y empieza",WHITE),("otra semana",GREEN)],None)],M+"03_noche-calma.mp3"),
"r13_sabado-barro":([("thermos","SÁBADO, 9:00",[("Barro, frío y",WHITE),("¿a qué hora",WHITE),("era el partido?",GREEN)],None),
   ("fog","EL CAMPO",[("¿Y en qué",WHITE),("campo era?",GREEN)],None),
   ("bed","LA NOCHE ANTES",[("¿Está la camiseta",WHITE),("en la bolsa?",GREEN)],None),
   ("bleach","LA GRADA",[("¿Quién lleva?",WHITE),("¿Quién recoge?",GREEN)],None)],M+"04_camino-alegre.mp3"),
"r14_abuelos":([("clip_grand","HOY RECOGEN LOS ABUELOS",[("¿Y el jueves?",WHITE),("¿Quién recoge?",GREEN)],None),
   ("grand","EN CASA DE LOS ABUELOS",[("Abrigo, mochila…",WHITE),("¿y los horarios?",GREEN)],None),
   ("cars","16:25",[("Cada tarde,",WHITE),("la misma pregunta",GREEN)],None)],M+"01_manana-calida.mp3"),
"r6_vuelta-cole":([("hall","4 DE ENERO",[("Vuelta al cole:",WHITE),("¿dónde está",WHITE),("la mochila?",GREEN)],None),
   ("swim","¿Y LA TOALLA?",[("¿Y las gafas",WHITE),("de piscina?",GREEN)],None),
   ("back","¿Y LA BOLSA?",[("¿Y la bolsa",WHITE),("del fútbol?",GREEN)],None),
   ("mount","Y LOS HORARIOS NUEVOS",[("Y los horarios",WHITE),("nuevos…",GREEN)],None)],M+"06_curiosa-pizzicato.mp3"),
}
if __name__=="__main__":
    import os; os.makedirs(ROOT+"/out",exist_ok=True)
    for k in (sys.argv[1:] or R):
        sc,mu=R[k]; render(k,sc,mu,f"{ROOT}/out/{k}.mp4"); print("ok",k)
