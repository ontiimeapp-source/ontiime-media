from PIL import Image, ImageDraw, ImageFont
NAVY=(11,22,36); NAVY2=(18,34,56); GREEN=(31,203,133); BLUE=(30,120,235); CYAN=(31,182,242)
WHITE=(240,245,250); MUTED=(160,178,200); DARK=(11,22,36)
FD="/usr/share/fonts/truetype/google-fonts/"
def F(w,s): return ImageFont.truetype(FD+f"Poppins-{w}.ttf", s)
SS=2
class Canvas:
    def __init__(s,W,H,bg=NAVY):
        s.W,s.H=W,H; s.im=Image.new("RGB",(W*SS,H*SS),bg); s.d=ImageDraw.Draw(s.im)
    def rr(s,box,r,fill=None,outline=None,width=0):
        s.d.rounded_rectangle([v*SS for v in box],r*SS,fill=fill,outline=outline,width=width*SS)
    def ell(s,box,fill): s.d.ellipse([v*SS for v in box],fill=fill)
    def text(s,xy,t,font,fill=WHITE,anchor="la"):
        f=ImageFont.truetype(font.path,font.size*SS); s.d.text((xy[0]*SS,xy[1]*SS),t,font=f,fill=fill,anchor=anchor)
    def width(s,t,font): return ImageFont.truetype(font.path,font.size*SS).getlength(t)/SS
    def wrap(s,t,font,maxw):
        out=[];cur=""
        for w in t.split():
            n=(cur+" "+w).strip()
            if s.width(n,font)<=maxw: cur=n
            else: out.append(cur); cur=w
        if cur: out.append(cur)
        return out
    def para(s,x,y,t,font,fill,maxw,lh):
        for l in s.wrap(t,font,maxw): s.text((x,y),l,font,fill); y+=lh
        return y
    def mark(s,x,y,k=1.0):
        def e(cx,cy,r,c): s.ell((x+(cx-r)*k,y+(cy-r)*k,x+(cx+r)*k,y+(cy+r)*k),c)
        def p(x0,y0,x1,y1,c): s.rr((x+x0*k,y+y0*k,x+x1*k,y+y1*k),26*k,fill=c)
        e(30,24,24,CYAN); e(88,48,19,GREEN); p(8,70,52,175,BLUE); p(68,92,108,175,BLUE)
    def pill(s,x,y,t,font,bg=GREEN,fg=DARK,px=28,h=70):
        w=s.width(t,font)+2*px; s.rr((x,y,x+w,y+h),h/2,fill=bg)
        s.text((x+px,y+h/2),t,font,fg,anchor="lm"); return w
    def save(s,p): s.im.resize((s.W,s.H),Image.LANCZOS).save(p)
def footer(c,i=None,n=None,cta="Desliza"):
    y=c.H-70; c.text((90,y),"ontiime.app",F("Medium",30),MUTED)
    if i and n:
        x0=c.W/2-(n*28)/2+14
        for k in range(n): c.ell((x0+k*28-7,y+13,x0+k*28+7,y+27),GREEN if k+1==i else (60,76,100))
    if cta:
        w=c.width(cta,F("Bold",32)); x=c.W-90-w-50; c.text((x,y),cta,F("Bold",32),MUTED)
        ax=c.W-90-36; ay=y+17; c.d.line([(ax*SS,ay*SS),((ax+34)*SS,ay*SS)],fill=MUTED,width=4*SS)
        c.d.line([((ax+22)*SS,(ay-12)*SS),((ax+34)*SS,ay*SS),((ax+22)*SS,(ay+12)*SS)],fill=MUTED,width=4*SS,joint="curve")
