"""3 verdades e 1 mentira (G5 Delay): transforma um spec.json em vídeo narrado, com cada história encenada por bonecos de palito.

  ~/.g5gol/venv/bin/python g5/tools/verdades/verdades.py <pasta>/spec.json            # video.mp4 + capa.jpg + story.jpg + check.jpg
  ~/.g5gol/venv/bin/python g5/tools/verdades/verdades.py <pasta>/spec.json --previa   # só check.jpg (rápido)
Usa o campo, os bonecos e a voz de g5/tools/gol. Spec, tipos de cena e cenas próprias (cenas.py): g5/VERDADES.md."""
import sys,os,math,random,subprocess,tempfile,copy,json,multiprocessing as mp
import numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'..','gol'))
import cena,voz,cairo
from cena import *
import gol as GM
from gol import titulo,rumo,confete,poeira,arco,raios,taca,CHUTE0,CHUTE1
SR=voz.SR; FPS=30
S={}; R=[]; DUR=0; ARENA={}
def e_(**k): return k
def chave(x): return '|'.join(x['arena'])
def preparar():
    """monta as arquibancadas uma vez só, para a torcida não piscar"""
    for x in R:
        k=chave(x)
        if k in ARENA: continue
        a,b=(S['kits'][q] for q in x['arena']); times(a,b); ARENA[k]=(a,b,list(STANDS),list(GOLEIRO['cores']))
    for k,v in S['kits'].items(): TIMES[k]=v
def arena(x): a,b,s,g=ARENA[chave(x)]; TIMES.update(a=a,b=b); STANDS[:]=s; GOLEIRO['cores']=g
# ---------- boneco com escala (Baixinho e gigantes) e cabelo no protagonista ----------
def boneco2(c,cam,pos,yaw,po,time,num=None,rosto=None,esc=1,eu=False):
    if num and str(num)==str(S.get('numero')): eu=True
    if eu and esc==1: esc=S.get('escala',1)
    p=V(pos[0],pos[1],0); k=copy.copy(cam); k.p=p+(cam.p-p)/esc; q=(pos[0],pos[1],(pos[2] if len(pos)>2 else 0)/esc); l=po.lift; po=P0(po); po['lift']=l/esc
    cena.boneco(c,k,q,yaw,po,time,num=num,rosto=rosto)
    if not eu: return
    J=junta(po,q,yaw); xy,z=k.pr(np.array([J['head'],J['neck']]))
    if z.min()<.5: return
    u=k.f/z[0]; R=.175*u; h=xy[0]; up=h-xy[1]; n=np.hypot(*up); up=up/n if n>.05*u else V(0,-1)
    y=math.radians(yaw); fr=V(-math.sin(y),math.cos(y),0); vd=(k.p-p); vd[2]=0; vd/=np.linalg.norm(vd); f=-float(fr@vd); ld=float(fr@k.M[0])
    tp,cor=S.get('cabelo','curto'),S.get('cor_cabelo','#15100d')
    if tp=='careca': return
    c.save(); c.translate(*h); c.rotate(math.atan2(up[1],up[0])+math.pi/2)
    if tp=='cascao':      # só a franja da frente (Ronaldo em 2002)
        if f<.3: c.set_source_rgb(*rgb(cor)); c.arc(ld*R*.5,-R*.72,R*.36,0,6.283); c.fill()
        c.restore(); return
    if tp in('black','comprido'):
        c.set_source_rgb(*rgb(cor)); g=(f+1)/2
        if tp=='black': c.arc(0,-R*.25,R*1.42,math.pi-.25-.9*g,.25+.9*g); c.close_path(); c.fill()
        else:
            for q in((-1,1) if g<.5 else (-1,0,1)): c.arc(q*R*.88,R*(.35+.25*g),R*.42,0,6.283); c.rectangle(q*R*.88-R*.42,-R*.3,R*.84,R*.7); c.fill()
    c.arc(0,0,R*1.08,0,6.283); c.clip()
    c.rotate(-ld*.75*(1 if up[1]<0 else -1)); c.set_source_rgb(*rgb(cor)); c.rectangle(-2*R,-2*R,4*R,2*R+lerp(-.42,.45,(f+1)/2)*R); c.fill(); c.restore()
GM.boneco=boneco2
def desenha(c,cam,itens,perto=.6,sol=None):
    pf=lambda i: np.dot(V(*i[0][:2],1)-cam.p,cam.M[2]); itens=[i for i in itens if pf(i)>perto]
    for i in itens:
        if sol: k=np.linspace(0,6.283,15)[:-1]; fill(c,cam.poly(np.c_[i[0][0]+.45*np.cos(k),i[0][1]+.36*np.sin(k),np.zeros(14)]),sol,.3)
        else: sombra(c,cam,*i[0][:2])
    for i in sorted(itens,key=lambda i:-pf(i)):
        if callable(i[1]): i[1](c,cam,i[0])
        else: boneco2(c,cam,i[0],i[1],i[2],i[3],**i[4])
def tel(c,tx,x,y,s,col=WHITE,ew=10,rot=0,k=1): c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k); txt(c,tx,0,s*.33,s,col,'c',INK,ew); c.restore()
# ---------- canguru ----------
def canguru(ph,esc=1.,cor='#C77F3C',filho=False,chuta=0,lado=1):
    """devolve um desenhista; ph é a fase do pulo (0..1 = um pulo inteiro)"""
    def f(c,cam,pos):
        a=math.sin(math.pi*(ph%1)); alto=pos[2] if len(pos)>2 else a*.75*esc; xy,z=cam.pr(V(pos[0],pos[1],alto)); u=cam.f/z[0]*esc
        if z[0]<.6: return
        est=cl(1.5*(a-.25)); k=1-2*(ph%1); inc=-.12+.34*k*a
        c.save(); c.translate(*xy[0]); c.scale(u*lado,-u); c.translate(0,.8); c.rotate(inc*-1); c.translate(0,-.8)
        q=.5*k*est
        hip,pei=(-.12,.78),(.2,1.28); joe=(.24-.25*q,.48); tor=(-.12-.45*est*cl(k+.5)+.3*est*cl(-k),.2+.06*est); pe=(tor[0]+.42,tor[1]-.13-.12*est*k)
        if chuta: joe=(.35,.62); tor=(.62,.45); pe=(1.0,.62)
        rab=[(-.3,.7),(-.62,.42+.25*a),(-.95,.16+.5*a),(-1.3,.12+.62*a+.1*math.sin(ph*6.28))]
        cab=(.43,1.68); foc=(.64,1.60); oz=.05*math.sin(ph*12)
        def pecas(seg):
            o=[]
            for (p,r),(p2,r2) in seg:
                for i in range(15): w=i/14; o.append((lerp(p[0],p2[0],w),lerp(p[1],p2[1],w),lerp(r,r2,w)))
            return o
        def pinta(P,cor):
            for w,col in((.035,INK),(0,cor)):
                c.set_source_rgb(*rgb(col))
                for x,y,r in P: c.new_path(); c.arc(x,y,r+w,0,6.283); c.fill()
        perna=lambda dx: pecas([(((hip[0]+.06+dx,hip[1]-.1),.21),((joe[0]+dx,joe[1]),.1)),((( joe[0]+dx,joe[1]),.085),((tor[0]+dx,tor[1]),.06)),(((tor[0]+dx,tor[1]),.065),((pe[0]+dx,pe[1]),.05))])
        esc2=GM.tom(cor,.78)
        pinta(perna(.14),esc2); pinta(pecas([(((.3,1.24),.07),((.52,1.02+oz),.05)),(((.52,1.02+oz),.05),((.66,1.12+oz),.045))]),esc2)
        for dx in(-.1,.02):   # orelhas
            pinta(pecas([(((cab[0]+dx*.6,cab[1]+.1),.05),((cab[0]+dx-.05,cab[1]+.36+oz*.5),.045))]),cor)
        corpo=pecas([((rab[i],lerp(.17,.05,i/3)),(rab[i+1],lerp(.17,.05,(i+1)/3))) for i in range(3)]+[((hip,.33),(pei,.2)),((pei,.17),(cab,.1)),((cab,.15),(foc,.085))])
        pinta(corpo,cor)
        c.set_source_rgb(*rgb('#F0D3A4'))
        for i in range(12): w=i/11; c.arc(lerp(.1,.3,w),lerp(.78,1.2,w),lerp(.17,.07,w),0,6.283); c.fill()
        if filho:
            jy=.95+.05*math.sin(ph*12.5); pinta([(.16,jy+.24,.035),(.13,jy+.18,.035),(.27,jy+.24,.035),(.25,jy+.18,.035),(.2,jy,.12),(.3,jy-.02,.07)],cor); c.set_source_rgb(*rgb(INK)); c.arc(.24,jy+.03,.022,0,6.283); c.fill()
            c.set_line_width(.04); c.arc(.14,.86,.17,math.pi*1.05,math.pi*1.95); c.stroke()
        pinta(perna(0),cor); pinta(pecas([(((.22,1.2),.075),((.42,.98-oz),.05)),(((.42,.98-oz),.05),((.57,1.06-oz),.045))]),cor)
        c.set_source_rgb(*rgb(INK)); c.arc(cab[0]+.06,cab[1]+.04,.032,0,6.283); c.fill(); c.arc(foc[0]+.065,foc[1]+.03,.035,0,6.283); c.fill()
        c.restore()
    return f
# ---------- cenas (s = segundos desde o começo da cena, d = duração) ----------
def c_gancho(c,t,s,cn):
    """o Romário vem para cima da câmera deixando a marcação no chão e chuta a bola na lente"""
    arena(cn); d=cn['d']; y=-14-6.3*s; zig=lambda q:.95*math.sin(q*3.3); x=zig(s); ph=s*12.5
    cam=Cam((x*.35+.5,y-5.4+.25*s,1.05),(x*.55,y,1.28),f=1560,cy=1240,); campo(c,cam,t,.5); cena.gol(c,cam); kk=d-.42
    po=correr(ph,1.05,13); k=cl((s-kk)/.14); po=mix(po,pose(**CHUTE0),sm((s-kk+.28)/.2)) if s>kk-.28 else po; po=mix(po,pose(**CHUTE1),k)
    it=[((x,y),180+rumo(V(-3.1*math.cos(s*3.3),6.3))*.8,po,'a',e_(eu=True,rosto='feliz' if s<kk else 'grito'))]
    for i,(ts,ld) in enumerate(((.35,1),(1.3,-1),(2.25,1))):      # carrinhos que passam no vazio
        yy=-14-6.3*ts-.5; q=s-ts; xx=ld*(.15+2.6*max(0,-q)*1.3)-ld*min(1.3,max(0,q)*2)-zig(ts)*.6; esq=pose(hr=78,hl=50,kr=5,kl=75,ar=-50,al=-30,br=40,bl=50,lean=-48)
        if q>-1.3: it.append(((xx+ld*.55*(q>-.4),yy+1.1),90*ld+ (20 if ld>0 else -20),mix(correr(ph+i,1.1,20),esq,sm((q+.35)/.25)),'b',e_(esc=1.1)))
    for i,(dx,dy) in enumerate(((-2.6,4),(2.9,5),(-4.4,8),(4.6,9),(.9,7))): it.append(((dx+x*.3,y+dy+.5*math.sin(s*3+i)),180,correr(ph+i*1.7,1,15),('b','a')[i%2],e_(esc=1.1 if i%2==0 else 1)))
    desenha(c,cam,it); u=cl((s-kk-.06)/.3); by=y-.95-.3*math.sin(ph*.5); b=V(x+.15,by,.16)
    if u>0: b=lerp(b,cam.p+(V(0,1.0,-.05)),u**.8)
    sombra(c,cam,b[0],b[1],.2); bola(c,cam,b,s*14); titulo(c,cn['tit'],t-9,t)
def warp(s,pts): return float(np.interp(s,*zip(*pts)))
def c_cabecada(c,t,s,cn):
    arena(cn); tk,d=cn['tk'],cn['d']; w=warp(s,[(0,-1.25),(tk-1.25,-.42),(tk,0),(tk+.35,.12),(tk+.85,.62),(d,.62+d-tk-.85)])   # câmera lenta no pulo
    H=V(.08,-6.95,2.55); A=V(13,-9.5,.3); G=V(-2.4,0,1.5); u=cl((w+1.25)/1.25); v=cl(w/.55)
    b=arco(A,H,2.4,u) if w<0 else lerp(H,G,v)+V(0,0,.35*4*v*(1-v)*.4)
    if w>=.55: q=w-.55; b=V(-2.4,min(1.5,q*8),max(.16,1.5-5*max(0,q-.1)**2))
    k=sm((s-tk+.1)/.75); o=sm(s/max(.1,tk)); p=lerp(V(-4.8+2.2*o,-13.2+.8*o,1.25),V(-.9,-14.2,2.0),k); g=lerp(V(lerp(2.6,.2,o),-6.6,lerp(1.5,2.0,o)),V(-.9,0,1.25),k)
    cam=Cam(p,g,f=lerp(lerp(1350,1800,o),2150,k),cy=1120); campo(c,cam,t,sm((w-.5)/.2)); cena.gol(c,cam,(-2.4,1.5) if w>.55 else None,w-.55)
    j=sm((w+.5)/.45)-(0 if w<.12 else sm((w-.12)/.4)); corre=max(0,-w-.45); r=correr(w*11,1,14)
    pr=pose(ar=50,al=50,br=55,bl=55,er=40,el=40,lean=-26,hr=-24,hl=-10,kr=55,kl=65); im=pose(ar=-35,al=-35,br=55,bl=55,er=30,el=30,lean=28,hr=15,hl=0,kr=25,kl=35)
    po=mix(mix(r,pr,sm((w+.5)/.25)),im,out((w+.05)/.1)); po=mix(po,pose(ar=150,al=150,br=25,bl=25),sm((w-.35)/.3)); po.lift=.98*max(0,j)+(.35*abs(math.sin((w-.75)*7)) if w>.75 else 0)
    it=[((0,-7.25-5*corre),0,po,'a',e_(num=S['numero'],eu=True))]
    for sx,dl in((-.72,.04),(.78,-.03)):
        jj=max(0,sm((w+.45+dl)/.45)-(0 if w<.15 else sm((w-.15)/.35))); q=mix(correr(w*9+sx,.7,10),pose(ar=35,al=35,br=60,bl=60,er=25,el=25,hr=-8,hl=6,kr=25,kl=35,lean=3),sm((w+.45)/.2)); q.lift=.1*jj
        it.append(((sx*(1.12+corre*.8),-6.15-2.2*corre),8*sx,q,'b',e_(esc=cn.get('gigantes',1.2))))
    it.append(((.5+.15*math.sin(t*5),-.5),180,pose(hr=18,hl=18,kr=34,kl=34,ar=30,al=30,br=40,bl=40,er=40,el=40,lean=10,sr=12,sl=12),'g',e_(esc=1.1)))
    for i,(x,y,tm) in enumerate(((3.6,-10.5,'a'),(4.3,-8.3,'b'),(-4.2,-5.0,'b'),(5.2,-5.2,'b'),(12.6,-9.9,'a'))): it.append(((x-.5*w*(i<4),y+1.2*w*(i<4)),[0,20,190,160,80][i],correr(w*9+i*2,.75,12),tm,e_(esc=1.15 if tm=='b' else 1)))
    desenha(c,cam,it,1); sombra(c,cam,b[0],b[1],.2)
    if 0<w<.9:
        us=np.linspace(max(0,v-.5),v,24); P=np.array([lerp(H,G,x)+V(0,0,.56*x*(1-x)) for x in us]); xy,z=cam.pr(P); c.set_line_cap(cairo.LINE_CAP_BUTT)
        for i in range(1,24): a=i/24; c.set_source_rgba(*rgb(YEL),a*.9*cl((.9-w)/.3)); c.set_line_width(.26*a*cam.f/z[i]); c.move_to(*xy[i-1]); c.line_to(*xy[i]); c.stroke()
    bola(c,cam,b,w*14)
    if abs(w)<.12 and s>=tk:    # estrela do impacto
        xy,_=cam.pr(b); q=(s-tk)/.35; c.set_source_rgba(1,1,1,1-q)
        for i in range(9): a=i*.7; c.set_line_width(12*(1-q)+1); c.move_to(xy[0,0]+(70+60*q)*math.cos(a),xy[0,1]+(70+60*q)*math.sin(a)); c.line_to(xy[0,0]+(100+190*q)*math.cos(a),xy[0,1]+(100+190*q)*math.sin(a)); c.stroke()
    titulo(c,cn['tit'],t-s+.1,t)
def c_deserto(c,t,s,cn):
    """deserto vermelho: um canguru pula por cima do Romário e leva a bola embora"""
    arena(cn); d=cn['d']; ts=cn['ts']; y=6.2*s; cy=y+.6+.35*math.sin(s*1.4)+1.0*sm((s-ts)/.6)
    cam=Cam((5.1,cy-.3,1.25),(0,cy+.1,1.45),f=1500,cy=1200)
    g=cairo.LinearGradient(0,0,0,1250); [g.add_color_stop_rgb(a,*rgb(h)) for a,h in((0,'#3B2A8C'),(.38,'#E0457B'),(.75,'#FF8A3D'),(1,'#FFD36B'))]; c.set_source(g); c.paint()
    c.set_source_rgba(1,.93,.6,.25); c.arc(700,1010,300+8*math.sin(t*4),0,6.283); c.fill(); c.set_source_rgb(1,.93,.62); c.arc(700,1010,215,0,6.283); c.fill()
    hz=cam.pr(V(-4000,cy,0))[0][0,1]
    for v,alt,col,L in((26,1,'#A8324F',900),(70,.62,'#7C2338',640)):      # morros em paralaxe
        for i in range(-1,5):
            x=(i*L-(s*v*3)%L)+(0 if v<50 else 300); h=170*alt*(1+.35*((i*7)%3)/2); c.set_source_rgb(*rgb(col)); c.move_to(x,hz+4); c.curve_to(x+60,hz-h*.5,x+70,hz-h,x+130,hz-h); c.line_to(x+L*.48,hz-h*.97); c.curve_to(x+L*.55,hz-h*.9,x+L*.55,hz-h*.3,x+L*.68,hz+4); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#D9552B')); c.rectangle(0,hz,W,H); c.fill()
    r=random.Random(4)
    for i in range(130):      # manchas do chão passando
        xx=-30+r.random()*33; yy=-6+r.random()*36; l=.5+r.random()*1.6; fill(c,cam.poly(np.array([[xx,yy,0],[xx+.12,yy+l,0],[xx+.3,yy+l*.9,0],[xx+.25,yy,0]])),('#B93F1E','#EE7340')[i%2],.75)
    for i in range(26):       # moitas
        xx,yy=-3-r.random()*26,-5+r.random()*36; xy,z=cam.pr(V(xx,yy,0)); uu=cam.f/z[0]
        for j in range(5): a=-2.5+j*.48; c.set_source_rgb(*rgb(('#5E7A2E','#47631F')[j%2])); c.set_line_width(.09*uu); c.move_to(*xy[0]); c.line_to(xy[0,0]+.5*uu*math.cos(a),xy[0,1]+.5*uu*math.sin(a)); c.stroke()
    ph=s*12.5; apos=sm((s-ts)/.15); po=correr(ph,1.05,16)
    if apos>0: po.update(ar=lerp(po.ar,150+15*math.sin(ph),apos),al=lerp(po.al,140-15*math.sin(ph),apos),br=25,bl=25,er=15,el=15)
    it=[((0,y),0,po,'a',e_(num=S['numero'],eu=True))]
    # o canguru grande: vem atrás, salta por cima (arco), cai na frente e carrega a bola
    a0=ts-.95; q=cl((s-a0)/.95)
    if s<a0: ky=y-2.3+.25*math.sin(s*3); kz=abs(math.sin(math.pi*s*1.75))*.7; kp=s*1.75
    elif q<1: ky=lerp(y-2.3,y+1.75,q); kz=2.5*4*q*(1-q)*.92; kp=q
    else: ky=y+1.75+.35*sm((s-ts)/.7); kz=abs(math.sin(math.pi*(s-ts)*1.75))*.75; kp=(s-ts)*1.75
    K=canguru(kp,.92,filho=True,chuta=1 if 0<s-ts<.16 else 0)
    bx=0;by=y+.85+.3*math.sin(ph*.5); 
    if s>ts: by=max(by,ky+.95+.12*abs(math.sin((s-ts)*6)))
    desenha(c,cam,[((-4.5,y-2+1.1*s),canguru(s*1.6+.3,.95,'#A9652F'),),((-7.5,y+3.4-.8*s),canguru(s*1.7+.7,.9,'#B8733A'),),((-10,y-4+1.5*s),canguru(s*1.5+.1,.95,'#A9652F'),)],sol='#5b1408')
    b=(bx,by,.16+(.5*abs(math.sin((s-ts)*6)) if s>ts else .06*abs(math.sin(ph*.5))))
    atras=s<ts-.45      # passa por cima e cai do lado da câmera
    itk=((.25,ky,kz),K); desenha(c,cam,it+[itk],sol='#5b1408'); bola(c,cam,b,-by*3)
    for i in range(7):      # poeira dos pés
        a=(s*2.2+i/7)%1; yy=y-.5-2.6*a+.2*(i%3); xy,z=cam.pr(V(.1,yy,.12+.5*a)); c.set_source_rgba(1,.72,.45,.5*(1-a)); c.arc(*xy[0],(.08+.26*a)*cam.f/z[0],0,6.283); c.fill()
    if 0<s-ts<.6: poeira(c,cam,.3,ky-.1,cl((s-ts)/.6))
    titulo(c,cn['tit'],t-s+.1,t)
def bici(c,t,w,cn,orb=0.):
    """w = tempo em relação ao toque na bola; orb gira a câmera em volta do lance congelado"""
    arena(cn); B=V(0,-9,2.05); G=V(2.5,0,1.8); A=V(-9,-3,.3); v=cl(w/.6); b=arco(A,B,2.2,cl((w+1.3)/1.3)) if w<0 else lerp(B,G,v)+V(0,0,1.0*v*(1-v))
    if w>=.6: q=w-.6; b=V(2.5,min(1.5,q*8),max(.16,1.8-5*max(0,q-.1)**2))
    k=sm((w-.02)/.55); a=math.radians(-32+orb); R=6.4; p=V(R*math.cos(a),-9+R*math.sin(a),.85); g=V(0,-8.95,1.45)
    p=lerp(p,V(4.2,-9.6,1.8),k); g=lerp(g,V(1.1,0,1.35),k); cam=Cam(p,g,f=lerp(2250,1650,k),cy=lerp(1210,1130,k)); campo(c,cam,t,sm((w-.55)/.2)); cena.gol(c,cam,(2.5,1.8) if w>.6 else None,w-.6); c.set_source_rgba(.03,.05,.16,.38*(1-k)); c.paint()
    A0=pose(hr=10,hl=78,kr=45,kl=35,ar=-40,al=-40,br=55,bl=55,er=15,el=15,tip=-62,lift=.75); Z=pose(hr=88,hl=8,kr=0,kl=70,ar=-55,al=-55,br=60,bl=60,tip=-98,lift=1.02); C=pose(hr=35,hl=40,kr=40,kl=50,ar=-60,al=-60,br=55,bl=55,tip=-92,lift=0)
    s=sm((w+.5)/.38); po=mix(mix(mix(pose(lean=-3,ar=30,al=30,br=40,bl=40,hr=5+32*math.sin(w*11),hl=5-32*math.sin(w*11),kr=30,kl=30),A0,s),Z,out((w+.1)/.12)),C,sm((w-.14)/.32))
    it=[((0,-9.05-2.2*max(0,-w-.5),),180,po,'a',e_(num=S['numero'],eu=True))]
    it.append(((1.0+.3*math.sin(t*4),-.5),180,mix(pose(hr=18,hl=18,kr=34,kl=34,ar=30,al=30,br=40,bl=40,er=40,el=40,lean=12,sr=12,sl=12),pose(hr=-10,hl=25,kr=35,kl=20,ar=165,al=176,br=12,bl=4,lean=4,roll=-50,lift=.5),sm((w-.3)/.3)),'g',{}))
    for i,(x,y,tm,yw) in enumerate(((-5,-3.4,'b',215),(-6.5,-16,'b',-50),(-11,-4.5,'b',230),(-13,-15.5,'a',-60))): it.append(((x,y),yw,pose(lean=8+3*math.sin(t*3+i),hr=10,hl=-8,kr=16,kl=10,ar=20+10*math.sin(t*4+i),al=-15,br=25,bl=25,er=40,el=40),tm,{}))
    desenha(c,cam,it,1.2); sombra(c,cam,b[0],b[1],.2)
    if 0<w<.95:
        us=np.linspace(max(0,v-.5),v,24); xy,z=cam.pr(np.array([lerp(B,G,x)+V(0,0,x*(1-x)) for x in us])); c.set_line_cap(cairo.LINE_CAP_BUTT)
        for i in range(1,24):
            if z[i]>.5: q=i/24; c.set_source_rgba(*rgb(ORANGE),q*.9); c.set_line_width(.26*q*cam.f/z[i]); c.move_to(*xy[i-1]); c.line_to(*xy[i]); c.stroke()
    bola(c,cam,b,w*13)
def c_bicicleta(c,t,s,cn):
    tk,d=cn['tk'],cn['d']; w=warp(s,[(0,-1.2),(tk-.8,-.4),(tk,0),(tk+.3,.08),(tk+.9,.68),(d,.68+d-tk-.9)]); bici(c,t,w,cn,18*sm(s/tk)); titulo(c,cn['tit'],t-s+.1,t)
def chuva(c,t,n=150):
    r=random.Random(8); c.set_source_rgba(.85,.93,1,.5); c.set_line_width(3)
    for i in range(n): x=r.random()*1300; v=2300+r.random()*900; y=(r.random()*2100+v*t)%2100-90; c.move_to(x-y*.1,y); c.line_to(x-y*.1-9,y+80)
    c.stroke()
def c_entrada(c,t,s,cn):
    """entra em campo na chuva, aponta pro céu, e o time joga o Baixinho para o alto"""
    arena(cn); d,tf=cn['d'],cn['tf']; x=33.5-4.9*min(s,tf); k=sm((s-tf+.25)/.6); yo=-45
    cam=Cam((x-4.9+.4*sm(s/2)-1.9*k,yo-1.3+1.8*sm(s/d),1.05+.2*k),(x,yo+.05,1.3+.5*k),f=1480,cy=1230); campo(c,cam,t,.55+.45*k)
    if cn.get('chuva'): c.set_source_rgba(.04,.08,.22,.34); c.paint()
    ph=s*11.5; it=[]
    if s<tf: 
        po=correr(ph,1,8); a=sm((s-.9)/.35); po.update(ar=lerp(po.ar,172,a),br=lerp(5,8,a),er=lerp(75,3,a)); it.append(((x,yo),90,po,'a',e_(eu=True,rosto='grito' if s>.9 else 'feliz')))
    else:
        q=(s-tf)*1.35; h=abs(math.sin(math.pi*q)); po=pose(tip=-88,ar=150,al=150,br=40,bl=40,hr=20+20*math.sin(t*9),hl=10-20*math.sin(t*9),kr=35,kl=45,lift=1.45+1.25*h); it.append(((x+.2,yo-.1),0,po,'a',e_(eu=True)))
    for i,(dx,dy) in enumerate(((.55,-.75),(.55,.75),(1.15,-1.35),(1.15,1.35),(-.45,-1.25),(-.45,1.2))):     # companheiros chegam correndo e jogam para o alto
        q=sm((s-tf+.75)/.75); px=lerp(x+5+1.2*i*.5,x+dx,q); py=yo+lerp(dy*2.6,dy,q); u=abs(math.sin(math.pi*(s-tf)*1.35)) if s>tf else 0
        pa=mix(correr(ph+i,1,12),pose(ar=165,al=165,br=12,bl=12,er=8+25*(1-u),el=8+25*(1-u),hr=12*(1-u),hl=12*(1-u),kr=30*(1-u),kl=30*(1-u),lift=.12*u),q); it.append(((px,py),90 if q<.9 else rumo(V(x-px,yo-py+.01)),pa,'a',e_(rosto='feliz') if dx>.5 and q<.9 or dx>1 else {}))
    it.append(((34.6,yo+1.7),90,pose(ar=165,al=165,br=14,bl=14,er=6,el=6,lift=.15*abs(math.sin(t*7))),'a',e_(rosto='grito')))
    it.append(((34.6,yo-2.1),90,pose(ar=150+20*math.sin(t*9),al=150-20*math.sin(t*9),br=20,bl=20,lift=.15*abs(math.sin(t*6+1))),'a',e_(rosto='grito')))
    desenha(c,cam,it)
    if cn.get('chuva'): chuva(c,t)
    if s>tf and cn.get('tit2'): confete(c,t,t-s+tf-1.6,TIMES['a']['torcida'])
    if s<tf-.05: titulo(c,cn['tit'],t-s+.1,t)
    else: titulo(c,cn.get('tit2') or cn['tit'],t-s+tf,t)
def bolanum(c,x,y,r,n,rot=0,cor=WHITE):
    c.new_path(); c.arc(x,y,r,0,6.283); c.set_source_rgb(*rgb(cor)); c.fill_preserve(); c.save(); c.clip(); c.set_source_rgba(0,0,0,.13); c.arc(x+r*.35,y+r*.4,r*1.05,0,6.283); c.arc_negative(x-r*.18,y-r*.2,r*1.05,6.283,0); c.fill(); c.restore(); c.new_path(); c.set_source_rgb(*rgb(INK)); c.set_line_width(max(3,r*.1)); c.arc(x,y,r,0,6.283); c.stroke(); txt(c,str(n),x,y+r*.47,r*1.35,INK if cor in(WHITE,YEL) else WHITE,'c')
def c_conta(c,t,s,cn):
    """quatro bolas numeradas giram em volta do Romário fazendo embaixadinha, cada vez mais rápido"""
    arena(cn); d=cn['d']; raios(c,t*3,BLUE); cam=Cam((0,-7.2,1.45),(0,0,1.35),f=1800,cy=1210); per=.52; q=s/per; n=int(q); f=q-n; h=4*f*(1-f)
    ch=sm(1-abs(f-.0)/.22) if f<.5 else sm(1-(1-f)/.3); po=mix(pose(ar=25,al=25,br=50,bl=50,er=25,el=25,lean=2,kr=8,kl=8),pose(hr=46,hl=-4,kr=28,kl=10,ar=-15,al=30,br=58,bl=58,er=20,el=20,lean=-7),ch)
    if n%2: po=espelha(po)
    an=s*1.5+1.1*s*s; L=[]
    for i in range(4): a=an+i*math.pi/2; L.append((math.cos(a),math.sin(a),i))
    def orb(i,X,Y):
        x=540+395*X; sc=1-.28*Y; y=1150-330*Y+14*math.sin(t*5+i); bolanum(c,x,y,82*sc,i+1,cor=YEL); txt(c,S['rotulos'][i],x,y+138*sc,50*sc,WHITE,'c',INK,7)
    for X,Y,i in L:
        if Y>0: orb(i,X,Y)
    desenha(c,cam,[((0,0),180,po,'a',e_(eu=True,rosto='feliz'))]); bola(c,cam,((-1 if n%2 else 1)*(.16)*-1*(1-2*f),-.45,.5+.72*h),t*8,R=.15)
    for X,Y,i in L:
        if Y<=0: orb(i,X,Y)
    titulo(c,cn['tit'],t-s+.05,t); w=cl(1-(s-cn['tc'])/(d-cn['tc']-.15)); c.set_source_rgb(*rgb(INK)); GM.fundo_hud(c,170,1765,740,30,28); c.fill()
    if w>.06: GM.fundo_hud(c,180,1765,720*w,20,18); c.set_source_rgb(*rgb(ORANGE if w<.5 else YEL)); c.fill()
def carimbo(c,s,tx='MENTIRA!'):
    if s<0: return
    k=lerp(2.6,1,out(s/.16)); tr=9*math.exp(-max(0,s-.16)*9)*math.sin(s*80); c.save(); c.translate(540+tr,560); c.rotate(-.13); c.scale(k,k); z=250; wd=larg(c,tx,z)/2+50
    c.set_source_rgb(*rgb(INK)); c.rectangle(-wd-16,-146,2*wd+32,292); c.fill(); c.set_source_rgb(*rgb(RED)); c.rectangle(-wd,-130,2*wd,260); c.fill(); c.set_source_rgb(1,1,1); c.set_line_width(9); c.rectangle(-wd+18,-112,2*wd-36,224); c.stroke(); txt(c,tx,0,84,z,WHITE,'c'); c.restore()
def c_mentira(c,t,s,cn):
    """a história falsa quase para no ponto alto (a bicicleta gira a câmera em volta), leva o carimbo e a fita volta"""
    tr,d=cn['tr'],cn['d']; x=cn['ref']; pico=x['pico']; bic=x['tipo']=='bicicleta'; f=globals()['c_'+x['tipo']]; y=dict(x,tit=None,tit2=None)
    def cena_(q,zoom=1):      # q = segundo dentro da história falsa
        c.save(); c.translate(540,1150); c.scale(zoom,zoom); c.translate(-540,-1150)
        if x['tipo'] in GMS: y.update(_t=t-q,_f=t-q+x['d'],_ev=t-q+x.get('ev',0),_tk=t-q+x.get('tk',0),_th=t-q+x.get('th',0),titulo=None,titulo2=None,titulo_gol=None)
        f(c,t,q,y); c.restore()
    if s<tr:
        if bic: bici(c,t,-.015+.01*math.sin(s*3),x,-35+75*sm(s/tr))
        else: cena_(pico-.06+.14*s,1+.1*sm(s/tr))
        carimbo(c,s-.22)
    else:
        q=(s-tr)/(d-tr)
        if bic: bici(c,t,lerp(0,-1.25,q),x,40-60*q)
        else: cena_(lerp(pico,0,q))
        sf=c.get_target(); sf.flush(); a=np.ndarray((H,sf.get_stride()//4,4),np.uint8,sf.get_data()); r=np.random.default_rng(int(s*30))
        for i in range(9): y_=int(r.integers(0,H-150)); hh=int(r.integers(20,150)); a[y_:y_+hh]=np.roll(a[y_:y_+hh],int(r.integers(-90,90)),1)
        for i in range(14): y_=int(r.integers(0,H-6)); a[y_:y_+4]=235
        sf.mark_dirty(); c.set_source_rgba(.2,.4,1,.14); c.paint(); c.set_source_rgb(1,1,1)
        for i in(0,1): X=450+i*110; c.move_to(X+100,520); c.line_to(X,590); c.line_to(X+100,660); c.close_path(); c.fill()
# ---------- cenas do gol no palito: chute, corrida, passe e arrancada aceitam os mesmos campos do g5/GOL-NO-PALITO.md ----------
GMS=('chute','corrida','passe','arrancada')
def ponte(nome):
    def f(c,t,s,cn):
        arena(cn); t0=t-s; x=dict(cn); b=GM.boneco
        for k in('ev','tk','th'):
            if k in cn: x['_'+k]=t0+cn[k]
        x.update(_i=9,_t=t0,_f=t0+cn['d'],_d=cn['d'],titulo=cn.get('tit'),titulo2=cn.get('tit2')); x.setdefault('num',S['numero'])
        if nome=='passe': x.setdefault('num2',S['numero']); x['num']=cn.get('num')
        def b2(c_,cam,pos,yaw,po,time,**k):      # goleiro que cai para o lado errado
            if time=='g': po=espelha(po); pos=(-pos[0],)+tuple(pos[1:])
            b(c_,cam,pos,yaw,po,time,**k)
        if cn.get('goleiro_erra'): GM.boneco=b2
        try: getattr(GM,'c_'+nome)(c,t,x)
        finally: GM.boneco=b
    return f
for n_ in GMS: globals()['c_'+n_]=ponte(n_)
def c_fim(c,t,s,cn):
    """corre para a câmera com o time atrás e desliza de joelhos"""
    arena(cn); ts=.95; y=-9-6*min(s,ts)-2.3*out((s-ts)/.9)*(s>ts); cam=Cam((.9-.5*s*.4,y-5.1+.25*s,1.0),(0,y,1.15),f=1560,cy=1290); campo(c,cam,t,1); cena.gol(c,cam); ph=s*12.5
    k=sm((s-ts+.12)/.25); cor=correr(ph,1,6); cor.update(ar=70+14*math.sin(ph),al=70-14*math.sin(ph),br=72,bl=72,er=6,el=6); des=pose(hr=8,hl=8,kr=98,kl=98,ar=150+8*math.sin(t*9),al=150-8*math.sin(t*9),br=42,bl=42,er=5,el=5,lean=-14,sr=10,sl=10)
    it=[((0,y),180,mix(cor,des,k),'a',e_(eu=True,rosto='grito'))]
    for i,(dx,dy) in enumerate(((-1.5,2.4),(1.5,2.1),(-.6,4),(2.5,4.4),(-2.7,4.8),(.9,5.6))):
        yy=max(y+dy*.55+.5,-9-5.6*s+dy); q=cl(1-(yy-(y+dy*.55+.5))*4); a=abs(math.sin(t*7+i)); p=mix(correr(ph+i*1.3,1,12),pose(ar=165,al=165,br=20,bl=20,kr=35*a,kl=30*a,hr=12*a,lift=.3*a),q)
        if i%2==0: p.update(ar=165,al=165,br=20,bl=20,er=5,el=5)
        it.append(((dx,yy),180,p,'a',e_(rosto='grito')))
    desenha(c,cam,it)
    if s>ts: poeira(c,cam,0,y+.5,cl((s-ts)/.9))
    confete(c,t,t-s-1.4,TIMES['a']['torcida']); titulo(c,cn['tit'],t-s+.1,t)
# ---------- roteiro ----------
FIXAS=('gancho','conta','mentira','fim')
HIST=('cabecada','bicicleta','deserto','entrada')+GMS
class Erro(SystemExit): pass
def erro(m): raise Erro('ERRO NO SPEC: '+m)
def carregar(sp,pasta):
    """valida o spec e carrega o cenas.py da pasta, se existir"""
    S.clear(); S.update(sp); R.clear(); mod=None
    for k in('craque','numero','kits','rotulos','mentira','cenas','source'):
        if not sp.get(k): erro(f'falta "{k}"')
    p=os.path.join(pasta,'cenas.py')
    if os.path.exists(p):
        g=globals(); antes=set(g); exec(compile(open(p,encoding='utf-8').read(),p,'exec'),g); mod=[k[2:] for k in g if k.startswith('c_') and k not in antes]
    if len(sp['rotulos'])!=4: erro('"rotulos" precisa de 4 palavras, uma por história')
    tipos=[x.get('tipo') for x in sp['cenas']]
    for i,t in enumerate(tipos):
        if t not in FIXAS+HIST+tuple(mod or ()): erro(f'cena {i+1}: tipo "{t}" não existe')
    if len(tipos)!=9 or tipos[0]!='gancho' or tipos[5]!='conta' or tipos[6]!='mentira' or tipos[8]!='fim': erro('a ordem é: gancho, 4 histórias, conta, mentira, a verdade por trás da mentira, fim')
    if sp['mentira'] not in(1,2,3,4): erro('"mentira" vai de 1 a 4')
    for i,x in enumerate(sp['cenas']):
        x=dict(x,n=x['tipo'],tit=x.get('titulo'),tit2=x.get('titulo2')); R.append(x)
        if not x.get('fala'): erro(f'cena {i+1} sem "fala"')
        if x['tipo']!='mentira' and not x['tit']: erro(f'cena {i+1} sem "titulo"')
        if 1<=i<=4: x['num']=None; x['h']=i
        if x.get('camisa'): x['num']=x['camisa']
        elif 'num' in x: del x['num']
        x.setdefault('arena',R[0].get('arena'))
        if not x['arena'] or len(x['arena'])!=2 or any(k not in sp['kits'] for k in x['arena']): erro(f'cena {i+1}: "arena" precisa de 2 nomes que existam em "kits"')
    R[6]['ref']=R[sp['mentira']]; R[6]['arena']=R[sp['mentira']]['arena']
    g=' '.join(l[0] for l in R[0]['tit']).split()
    if len(g)>7: erro(f'gancho com {len(g)} palavras; o limite é 7')
MIN=dict(cabecada=3.6,deserto=3.1,bicicleta=3.0,chute=3.4,passe=2.6,arrancada=3.0,corrida=3.0)
def montar(dur):
    global DUR
    t=0
    for i,x in enumerate(R):
        n=x['tipo']; x['a']=.12 if i==0 else .2; e=x['a']+dur[i]
        d=dict(gancho=e+.3,conta=e+1.65,mentira=e+.75,fim=e+1.1,entrada=e+.35,cabecada=max(e+.15,3.6)).get(n) or max(e+(.35 if n=='chute' else .25),MIN.get(n,2.8))
        d=x['d']=round(d*FPS)/FPS
        if n=='cabecada': x['tk']=x['pico']=d*.6
        elif n=='deserto': x['ts']=d*.52; x['pico']=x['ts']-.3
        elif n=='bicicleta': x['tk']=x['pico']=d*.53
        elif n=='entrada': x['tf']=d-1.55; x['pico']=x['tf']+.37
        elif n=='conta': x['tc']=.3
        elif n=='mentira': x['tr']=e+.1
        elif n=='chute': x['tk']=d-(1.75 if x.get('modo')=='penalti' else 2.1); x['th']=d-1.1; x['pico']=x['th']-.25; x.setdefault('titulo_gol',[['GOOOL!',300]])
        elif n=='corrida': x['ev']=d-1.3 if x.get('fim','segue')!='segue' else d; x['pico']=min(x['ev']+.25,d*.6) if x.get('fim','segue')=='segue' else x['ev']+.2
        else: x['pico']=d*x.get('ponto_alto',.55)
        x['t']=t; t+=d; x['f']=t
    DUR=t
def atual(t): return next((x for x in R if t<x['f']-1e-6),R[-1])
def hud(c,t,cn):
    txt(c,'@g5delay',540,182,44,WHITE,'c',INK,6); rev=R[6]['t']+.22; i=cn.get('h'); M=S['mentira']
    for n in range(1,5):
        x=540+(n-2.5)*128; feito=t>=rev; at=i==n; r=52*(1+.16*abs(math.sin(t*5))*at) if at else 42; cor=(RED if n==M else '#19B35B') if feito else YEL if at else WHITE if (i and n<i) or cn['n'] in('conta','mentira') else '#8D97A3'
        bolanum(c,x,262,r,n,cor=cor)
        if feito:
            c.set_source_rgb(1,1,1); c.set_line_width(7); c.new_path(); X,Y=x+34,262-34; c.arc(X,Y,21,0,6.283); c.set_source_rgb(*rgb(INK)); c.fill(); c.set_source_rgb(1,1,1)
            if n==M: c.move_to(X-9,Y-9); c.line_to(X+9,Y+9); c.move_to(X+9,Y-9); c.line_to(X-9,Y+9)
            else: c.move_to(X-10,Y+1); c.line_to(X-3,Y+9); c.line_to(X+10,Y-8)
            c.stroke()
    c.set_source_rgb(*rgb(ORANGE)); c.rectangle(0,0,W*t/DUR,14); c.fill()
LENTE=Cam((0,-10,0),(0,0,0),f=1000)
def quadro(t):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); cn=atual(t); globals()['c_'+cn['tipo']](c,t,t-cn['t'],cn)
    hud(c,t,cn)
    for x in R[1:]:      # a bola passa pela lente e troca de mundo, sem corte seco
        q=(t-x['t'])/.2
        if x['n']=='fim': continue
        if abs(q)<1:
            r=1350*(1-abs(q))**1.25; cx,cy=(lerp(540,620,-q),lerp(960,1420,-q)) if q<0 else (lerp(540,380,q),lerp(960,700,q)); LENTE.cy=960; bola(c,LENTE,((cx-540)/100,0,(960-cy)/100),t*9,R=r/100)
    s.flush(); return s
def img(t):
    from PIL import Image
    return Image.frombuffer('RGB',(W,H),bytes(quadro(t).get_data()),'raw','BGRX',0,1)
def mini(t):
    from PIL import ImageDraw
    q=img(t).resize((270,480)); ImageDraw.Draw(q).text((8,458),f'{t:.2f}',fill='white'); return q
def folha(ts,destino,L=8):
    from PIL import Image
    with mp.get_context('fork').Pool(4) as p: I=p.map(mini,ts)
    im=Image.new('RGB',(270*L,480*math.ceil(len(ts)/L)))
    for i,q in enumerate(I): im.paste(q,(i%L*270,i//L*480))
    im.save(destino,quality=85)
def parte(a):
    o,f0,f1=a; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','23','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(bytes(quadro(f/FPS).get_data()))
    p.stdin.close(); assert p.wait()==0; return o
# ---------- som ----------
def som(mudo,out_,wav,tmp):
    import soundfile as sf
    N=int(DUR*SR); t=np.arange(N)/SR; rg=np.random.default_rng(2); fx=np.zeros(N); pts=[(0,.3)]
    def put(s,at): i=max(0,int(at*SR)); s=s[:max(0,N-i)]; fx[i:i+len(s)]+=s
    Q=lambda d: np.arange(int(d*SR))/SR
    def baque(f0,d,a): q=Q(d); return a*np.sin(2*np.pi*(f0*q+f0*.06*(1-np.exp(-q*40))))*np.exp(-q/(d/5))
    def chute(at,a): put(baque(95,.28,a),at); n=int(.03*SR); put(.35*a*rg.standard_normal(n)*np.exp(-np.arange(n)/SR/.006),at)
    def boing(at,a=.16): q=Q(.32); put(a*np.sin(2*np.pi*np.cumsum(190+260*(q/.32)+50*np.sin(2*np.pi*15*q))/SR)*np.exp(-q*9),at)
    def apito(at,d): q=Q(d); put(.16*(np.sin(2*np.pi*2850*q+5*np.sin(2*np.pi*38*q))+.4*np.sin(2*np.pi*3050*q))*np.minimum(1,q/.01)*np.minimum(1,(d-q)/.04),at)
    def rede(at): q=Q(.45); put(voz.banda(rg.standard_normal(len(q)),2500,7000)*.4*np.exp(-q/.12)*np.minimum(1,q/.01),at)
    for x in R:      # torcida: sobe e desce conforme a cena
        t0,f,n=x['t'],x['f'],x['tipo']; A=lambda *q: pts.extend((t0+k,v) for k,v in q); d=x['d']
        if n=='gancho': A((.1,.3),(d-.05,.28))
        elif n in('cabecada','bicicleta'): g=x['tk']+.8; A((.1,.2),(x['tk']-.5,.28),(x['tk'],.13),(g-.05,.25),(g+.1,.95),(d-.05,.75))
        elif n=='chute': g=x['th']; A((.1,.22),(x['tk'],.13),(g-.05,.25),(g+.12,1),(d-.05,.95))
        elif n in('deserto','conta'): A((.1,.02),(d-.05,.02))
        elif n=='entrada': A((.15,.35),(x['tf'],.45),(x['tf']+.25,1),(d-.05,.85))
        elif n=='mentira': A((.2,.03),(.4,.3),(d-.05,.1))
        elif n=='fim': A((.1,.95),(d-1,.7))
        else: q=x.get('torcida',(.2,.5)); A((.1,q[0]),(x.get('pico',d*.6),q[1]),(d-.05,q[1]*.8))
    pts.append((DUR,0)); pts.sort()
    mur=voz.banda(rg.standard_normal(N),350,1100)*.7+voz.banda(rg.standard_normal(N),900,2600)*.3
    fx+=mur*(1+.25*np.sin(2*np.pi*.7*t)+.15*np.sin(2*np.pi*2.3*t+1))*np.interp(t,*zip(*pts))*.55
    for x in R[1:]: q=Q(.42); put(voz.banda(rg.standard_normal(len(q)),400,3800)*.3*np.sin(np.pi*q/.42)**2,x['t']-.21)
    for a in R:
        t0,d,n=a['t'],a['d'],a['tipo']
        if n=='gancho': chute(a['f']-.38,.9)
        elif n=='cabecada': put(baque(150,.2,.8),t0+a['tk']); rede(t0+a['tk']+.79)
        elif n=='bicicleta': chute(t0+a['tk'],1); rede(t0+a['tk']+.82)
        elif n=='chute':
            chute(t0+a['tk'],1); rede(t0+a['th'])
            if a.get('modo') in('falta','penalti'): apito(t0+a['tk']-1.15,.32)
        elif n=='passe': chute(t0+.45,.7)
        elif n=='corrida' and a.get('fim')=='falta': put(baque(75,.3,.6),t0+a['ev']); apito(t0+a['ev']+.15,.4)
        elif n=='deserto':
            q=Q(d); dr=sum(np.sin(2*np.pi*72*k*q+k)/k*(1+.8*np.sin(2*np.pi*2.6*q+k*.6)) for k in range(1,9)); put(.055*dr*np.minimum(1,q/.15)*np.minimum(1,(d-q)/.15),t0)
            for k in np.arange(.1,a['ts']-.95,.57): boing(t0+k)
            boing(t0+a['ts']-.95,.3); chute(t0+a['ts']+.03,.8)
            for k in np.arange(a['ts']+.1,d-.1,.57): boing(t0+k)
        elif n=='entrada' and a.get('chuva'): q=Q(d); put(voz.banda(rg.standard_normal(len(q)),1500,8000)*.13*np.minimum(1,q/.2)*np.minimum(1,(d-q)/.2),t0)
        elif n=='conta':
            for k in np.arange(0,d,.52): put(baque(130,.12,.35),t0+k)
            for k in range(6): q=Q(.06); put(.28*np.sin(2*np.pi*(1150 if k<5 else 1700)*q)*np.exp(-q*50),a['f']-1.6+k*.27)
        elif n=='mentira':
            q=Q(.5); put(.17*np.sign(np.sin(2*np.pi*146*q))*np.minimum(1,(.5-q)/.1)+.12*np.sign(np.sin(2*np.pi*110*q))*np.minimum(1,(.5-q)/.1),t0+.24); put(baque(60,.4,1),t0+.3)
            dd=d-a['tr']; q=Q(dd); put(.16*np.sin(2*np.pi*np.cumsum(500+1500*q/dd+350*np.sin(2*np.pi*17*q))/SR)+.1*rg.standard_normal(len(q))*np.sin(2*np.pi*13*q)**2,t0+a['tr'])
        for k,som_ in a.get('sons',[]):      # cenas próprias: [[segundo, "chute"|"baque"|"boing"|"apito"|"rede"], ...]
            dict(chute=lambda: chute(t0+k,1),baque=lambda: put(baque(75,.3,.8),t0+k),boing=lambda: boing(t0+k,.25),apito=lambda: apito(t0+k,.35),rede=lambda: rede(t0+k))[som_]()
    sf.write(f'{tmp}/fx.wav',np.clip(fx,-1,1),SR); b=np.zeros(N)
    for i,x in enumerate(R): j=int((x['t']+x['a'])*SR); s=wav[i,'fala'][:N-j]; b[j:j+len(s)]+=s
    sf.write(f'{tmp}/v.wav',b,SR)
    fc=f"[1:a]atrim=0:{DUR},aresample=44100,volume=.15,afade=t=out:st={DUR-1}:d=1[m];[2:a]aformat=channel_layouts=stereo,volume=.42[x];[3:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-2:LRA=9,aresample=44100,asplit[v][k];[x][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=250[x2];[m][x2][v]amix=inputs=3:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100[a]"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mudo,'-stream_loop','-1','-i',voz.TRACK,'-i',f'{tmp}/fx.wav','-i',f'{tmp}/v.wav','-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',out_],check=True)
def story(c):
    c.set_source_rgb(*rgb(ORANGE)); c.rectangle(110,1600,860,150); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(12); c.stroke(); txt(c,'DESCOBRE QUAL NO REEL',540,1708,92,WHITE,'c',INK,7)
def main():
    from PIL import Image
    arq=os.path.abspath(sys.argv[1]); pasta=os.path.dirname(arq); previa='--previa' in sys.argv; carregar(json.load(open(arq,encoding='utf-8')),pasta)
    fs=[x['fala'].strip() for x in R]; n=sum(map(len,fs)); wav=None
    if not previa: wav=voz.gerar([(i,'fala',f) for i,f in enumerate(fs)],S.get('pronuncia',{}))
    montar([len(wav[i,'fala'])/SR if wav else len(f)/16.5 for i,f in enumerate(fs)]); preparar()
    for i,x in enumerate(R): print(f"  cena {i+1} {x['tipo']}: {x['t']:.2f}s a {x['f']:.2f}s")
    if not 24<=DUR<=33: print(f'ATENÇÃO: vídeo com {DUR:.1f}s; o alvo é 24 a 33 s')
    if not 330<=n<=460: print(f'ATENÇÃO: falas com {n} caracteres; o alvo é 330 a 460')
    for f in fs:
        if len(f.split())<4: print(f'ATENÇÃO: fala "{f}" é curta demais e costuma sair embolada')
    folha([x['t']+x['d']*k for x in R for k in(.1,.25,.4,.5,.6,.7,.8,.93)],os.path.join(pasta,'check.jpg'))
    if previa: print(f'prévia: {pasta}/check.jpg ({DUR:.1f}s, com a duração das falas estimada)'); return
    with tempfile.TemporaryDirectory() as tmp:
        N=round(DUR*FPS); ps=[(f'{tmp}/p{i:02d}.mp4',N*i//16,N*(i+1)//16) for i in range(16)]
        with mp.get_context('fork').Pool(min(4,os.cpu_count() or 1)) as p: o=p.map(parte,ps,1)
        open(f'{tmp}/l.txt','w').write(''.join(f"file '{x}'\n" for x in o)); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/l.txt','-c','copy',f'{tmp}/m.mp4'],check=True); som(f'{tmp}/m.mp4',f'{pasta}/video.mp4',wav,tmp)
        im=img(S.get('capa_em',.5)); im.save(f'{pasta}/capa.jpg',quality=92); q=quadro(S.get('capa_em',.5)); story(cairo.Context(q)); q.flush(); Image.frombuffer('RGB',(W,H),bytes(q.get_data()),'raw','BGRX',0,1).save(f'{pasta}/story.jpg',quality=92)
        print(f'ok: vídeo de {DUR:.1f}s em {pasta}/video.mp4'); print('NARRAÇÃO: sim')
        # o transcritor lê no máximo 30 s por vez
        for a,b in((0,R[5]['f']),(R[5]['f'],DUR)): subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(a),'-to',str(b),'-i',f'{pasta}/video.mp4',f'{tmp}/t.wav'],check=True); print('TRANSCRIÇÃO DO ÁUDIO (confira com as falas): '+voz.transcrever(f'{tmp}/t.wav'))
if __name__=='__main__': main()
