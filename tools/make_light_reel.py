"""Plantilla CLARA de Reel (alternativa a make_photo_reel.py, que es la oscura).
Foto sin degradado oscuro arriba (esquinas redondeadas abajo) + panel claro con pill y titular en azul marino/verde.
Uso: python3 tools/make_light_reel.py <clave>  -> out/<clave>_light.mp4
Se alterna con la plantilla oscura para que la graella tenga ritmo."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_photo_reel import P, CLIPS, FOX, CROP, BLUR, FOC, R, W, H, FPS, U, ROOT, cta_frame, ease, M
from brand import *
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2, subprocess

BG = (244, 247, 251); GREEN_D = (14, 150, 98); PH = 1180   # alto de la ventana de foto

def _fit(im, k, h):
    w0, h0 = im.size
    for (a, b, c, d) in BLUR.get(k, []):
        box = (int(a*w0), int(b*h0), int(c*w0), int(d*h0)); im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(max(w0, h0)//40)), box)
    if k in CROP:
        a, b, c, d = CROP[k]; im = im.crop((int(a*w0), int(b*h0), int(c*w0), int(d*h0)))
    w0, h0 = im.size; s = max(W*1.12/w0, h*1.12/h0)          # 12% de margen para el zoom
    im = im.resize((int(w0*s+1), int(h0*s+1)), Image.LANCZOS)
    x = int((im.width-int(W*1.12))*FOX.get(k, 0.5)); y = int((im.height-int(h*1.12))*FOC.get(k, 0.5))
    im = im.crop((x, y, x+int(W*1.12), y+int(h*1.12)))
    return cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR)

def load(k):
    if k in CLIPS:
        f, mx = CLIPS[k]; cap = cv2.VideoCapture(ROOT+"/assets/clips/"+f); out = []
        while len(out) < int(mx*FPS):
            ok, fr = cap.read()
            if not ok: break
            out.append(_fit(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), k, PH))
        return out
    return _fit(Image.open(U+P[k]).convert("RGB"), k, PH)

def panel(pill, lines):
    c = Canvas(W, H, BG)
    c.pill(70, PH+50, pill, F("Bold", 36), bg=GREEN, fg=DARK, px=30, h=78)
    mx = max(len(t) for t, _ in lines); sz = 104 if mx <= 12 else (90 if mx <= 16 else 78)
    ty = PH+160
    for t, col in lines:
        c.text((70, ty), t, F("Bold", sz), NAVY if col == WHITE else GREEN_D); ty += int(sz*1.17)
    c.mark(70, 1730, 0.27); c.text((125, 1735), "ontiime.app", F("Bold", 36), NAVY)
    a = np.asarray(c.im.resize((W, H), Image.LANCZOS)).copy()
    # esquinas redondeadas inferiores de la foto
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, -80, W, PH], 64, fill=255)
    return cv2.cvtColor(a, cv2.COLOR_RGB2BGR), np.asarray(m).astype(np.float32)/255.0

def scene(ph, base, mask, u, lt):
    if isinstance(ph, list): ph = ph[min(int(lt*FPS), len(ph)-1)]; z = 1.0 + 0.0*u
    else: z = 1.0 + 0.09*u
    ph_h, ph_w = ph.shape[:2]
    cw, ch = int(ph_w/1.12/ z), int(ph_h/1.12/ z)
    x0 = (ph_w-cw)//2; y0 = (ph_h-ch)//2
    crop = cv2.resize(ph[y0:y0+ch, x0:x0+cw], (W, PH), interpolation=cv2.INTER_LINEAR)
    f = base.copy(); reg = f[:PH].astype(np.float32); mk = mask[:PH, :, None]
    f[:PH] = (crop*mk + reg*(1-mk)).astype(np.uint8)
    return f

def render(scenes, music, out, dur=13.0):
    photos = [load(k) for k, _, _, _ in scenes]; panels = [panel(p, l) for _, p, l, _ in scenes]
    cta = cta_frame(); n = len(scenes); seg = (dur-3.0)/n; xf = 0.3
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", "0", "-t", str(dur), "-i", music,
        "-af", f"afade=t=out:st={dur-1.6}:d=1.6,volume=0.9", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def sc(j, tt):
        if j >= n: return cta
        s0 = j*seg; return scene(photos[j], panels[j][0], panels[j][1], (tt-s0)/(seg+xf), tt-s0)
    for fi in range(int(dur*FPS)):
        t = fi/FPS; i = min(int(t/seg), n); f = sc(i, t)
        if t > (i+1)*seg-xf and i < n:
            a = ease((t-((i+1)*seg-xf))/xf); f = cv2.addWeighted(f, 1-a, sc(i+1, t), a, 0)
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait()

# Versiones claras (misma historia que las oscuras, otras fotos cuando hace falta)
L = {
 "l6_vuelta-cole": ([("door","4 DE ENERO",[("Vuelta al cole:",WHITE),("¿dónde está",WHITE),("la mochila?",GREEN)],None),
   ("pool","¿Y LA TOALLA?",[("¿Y las gafas",WHITE),("de piscina?",GREEN)],None),
   ("thermos","¿Y LA BOLSA?",[("¿Y la bolsa",WHITE),("del fútbol?",GREEN)],None),
   ("corr","Y LOS HORARIOS NUEVOS",[("Y los horarios",WHITE),("nuevos…",GREEN)],None)], M+"06_curiosa-pizzicato.mp3"),
}
for src, new in (("r9_sabado-niebla", "l9_sabado-niebla"), ("r12_domingo-fiambreras", "l12_domingo-fiambreras"), ("r14_abuelos", "l14_abuelos")):
    L[new] = R[src]
if __name__ == "__main__":
    os.makedirs(ROOT+"/out", exist_ok=True)
    for k in (sys.argv[1:] or L):
        sc_, mu = L[k]; render(sc_, mu, f"{ROOT}/out/{k}.mp4"); print("ok", k)
