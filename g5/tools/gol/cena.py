"""Gol no palito (G5 Delay): campo, torcida, rede e bonecos de palito em 3D simples, desenhados com cairo.

Coordenadas em metros: o ataque é sempre para +y, a linha do gol é y=0 e x cresce para a direita de quem ataca.
Quem monta as cenas a partir do spec.json é o gol.py."""
import math, random, cairo, numpy as np
W,H=1080,1920
INK='#111417'; RED='#D7141A'; WHITE='#FFFFFF'; CREAM='#F3EFE6'; ORANGE='#FF5A1F'; YEL='#FFD23F'; BLUE='#1F5CFF'
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def sm(x): x=cl(x); return x*x*(3-2*x)
def out(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def lerp(a,b,t): return a+(b-a)*t
V=lambda *a: np.array(a,float)
class Cam:
    def __init__(s,pos,tgt,f=1500,cy=960,roll=0):
        s.p=V(*pos); d=V(*tgt)-s.p; d/=np.linalg.norm(d); r=np.cross(d,V(0,0,1)); r/=np.linalg.norm(r)
        s.M=np.array([r,np.cross(r,d),d]); s.f=f; s.cy=cy
    def v(s,P): return (np.atleast_2d(P)-s.p)@s.M.T
    def pr(s,P):
        q=s.v(P); z=np.maximum(q[:,2],.15); return np.c_[540+s.f*q[:,0]/z, s.cy-s.f*q[:,1]/z], q[:,2]
    def poly(s,P,near=.3):
        q=s.v(P); o=[]
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)]
            if a[2]>=near: o.append(a)
            if (a[2]>=near)!=(b[2]>=near): o.append(a+(b-a)*(near-a[2])/(b[2]-a[2]))
        return [(540+s.f*a[0]/a[2], s.cy-s.f*a[1]/a[2]) for a in o]
def fill(c,pts,col,a=1):
    if len(pts)<3: return
    c.set_source_rgba(*rgb(col),a); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); c.fill()
# ---------- campo ----------
def line3(c,cam,a,b,w=.14,col=WHITE,al=.95):
    a,b=V(*a),V(*b); d=b-a; n=V(-d[1],d[0],0); n/=np.linalg.norm(n)+1e-9; n*=w/2
    fill(c,cam.poly(np.array([a-n,b-n,b+n,a+n])),col,al)
def campo(c,cam,t,festa=0.):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.16,.45,.95); g.add_color_stop_rgb(.6,.62,.85,1); c.set_source(g); c.paint()
    for st in STANDS: stand(c,cam,t,festa,*st)
    fill(c,cam.poly(np.array([[-45,-110,0],[45,-110,0],[45,13,0],[-45,13,0]],float)),'#12B866')
    for i in range(-20,3,2):
        y=i*5.5; fill(c,cam.poly(np.array([[-45,y,0],[45,y,0],[45,min(13,y+5.5),0],[-45,min(13,y+5.5),0]],float)),'#0FA65B')
    L=lambda a,b: line3(c,cam,(*a,0),(*b,0))
    L((-34,0),(34,0)); L((-34,-105),(-34,0)); L((34,-105),(34,0)); L((-34,-52.5),(34,-52.5))
    for x,y in((20.16,16.5),(9.16,5.5)): L((-x,0),(-x,-y)); L((x,0),(x,-y)); L((-x,-y),(x,-y))
    for k in range(12):
        f=lambda k:(-90+(k-6)*53.1*2/12)*math.pi/180
        a,b=f(k),f(k+1); L((9.15*math.cos(a),-11+9.15*math.sin(a)),(9.15*math.cos(b),-11+9.15*math.sin(b)))
    # placas lisas (sem marca)
    for (p,q,n) in (((-45,12.9),(45,12.9),15),((-44.5,-110),(-44.5,13),20),((44.5,-110),(44.5,13),20)):
        for i in range(n):
            a=[lerp(p[j],q[j],i/n) for j in(0,1)]; b=[lerp(p[j],q[j],(i+1)/n) for j in(0,1)]
            fill(c,cam.poly(np.array([[*a,0],[*b,0],[*b,1.15],[*a,1.15]])),(CREAM,ORANGE,BLUE)[i%3])
rng=np.random.default_rng(5)
def mk(o,u,v,n,cols):
    a,b=rng.random(n),rng.random(n); P=V(*o)+a[:,None]*V(*u)+b[:,None]*V(*v)
    return (o,u,v,P,rng.random(n)*6.28,rng.integers(0,len(cols),n),cols)
PELE='#E8B48A'
TIMES={}      # 'a' e 'b', preenchidos por times(); cada um: padrao, cores, calcao, meiao, torcida
STANDS=[]
def times(a,b):
    """Recebe os dois times do spec e monta a torcida: a do time A à esquerda e nas laterais, a do B à direita do gol."""
    TIMES.update(a=a,b=b); claro=lambda h: rgb(h)[0]>.8 and rgb(h)[1]>.65 and rgb(h)[2]<.5      # goleiro amarelo, ou turquesa se alguém já joga de amarelo
    GOLEIRO['cores']=[b.get('goleiro') or ('#2ED3C6' if claro(a['cores'][0]) or claro(b['cores'][0]) else YEL)]; ca=[*a['torcida'],a['torcida'][0],PELE]; cb=[*b['torcida'],b['torcida'][0],PELE]; STANDS.clear()
    for o,u,v,n,c,t in (((-90,14,1.5),(90,0,0),(0,26,17),3400,ca,'a'),((0,14,1.5),(90,0,0),(0,26,17),3000,cb,'b'),
                        ((-46,-110,1.5),(0,126,0),(-26,0,17),4200,ca,'a'),((46,-110,1.5),(0,126,0),(26,0,17),4200,ca,'a'),((-60,-112,1.5),(120,0,0),(0,-26,17),3600,ca,'a')):
        STANDS.append((*mk(o,u,v,n,c),t))
def stand(c,cam,t,festa,o,u,v,P,ph,ci,cols,tm):
    o,u,v=V(*o),V(*u),V(*v); fill(c,cam.poly(np.array([o,o+u,o+u+v,o+v])),TIMES[tm].get('arquibancada','#3b4048'))
    am=(.12+.75*festa) if tm=='a' else .12*(1-festa)
    Q=P.copy(); Q[:,2]+=am*np.abs(np.sin(t*(3+5*festa)+ph)); xy,z=cam.pr(Q)
    ok=(z>1)&(xy[:,0]>-20)&(xy[:,0]<W+20)&(xy[:,1]>-20)&(xy[:,1]<H)
    for k,col in enumerate(cols):
        m=ok&(ci==k); c.set_source_rgb(*rgb(col))
        for (x,y),zz in zip(xy[m],z[m]):
            r=.36*cam.f/zz; c.new_sub_path(); c.arc(x,y,r,0,6.283)
        c.fill()
    top=np.array([o+v,o+u+v,o+u+v+V(0,0,2.2),o+v+V(0,0,2.2)]); fill(c,cam.poly(top),CREAM)
    n=7   # bandeiras lisas, sem escudo
    for i in range(n):
        b=o+u*((i+.5)/n)+v*(.25+.4*((i*37)%10)/10)+V(0,0,2); sw=math.sin(t*3+i*1.7)
        uu=u/np.linalg.norm(u)
        for s in range(4):
            q=[]
            for xx,zz in((0,s),(1,s),(1,s+1),(0,s+1)): q.append(b+uu*(xx*5.2+sw*.6*zz/2)+V(0,0,zz*.85+xx*sw*.7))
            fill(c,cam.poly(np.array(q)),TIMES[tm]['torcida'][s%2])
# ---------- gol e rede ----------
GX,GZ=3.66,2.44
def gol(c,cam,hit=None,th=0):
    def dis(P):
        if hit is None or th<=0: return P
        d=np.exp(-((P[:,0]-hit[0])**2+(P[:,2]-hit[1])**2)/.55); k=math.exp(-th*1.5)*(1-math.exp(-th*16))*(1+.3*math.sin(th*17))
        P=P.copy(); P[:,1]+=1.5*d*k*cl((P[:,1].mean()+.5)/1.); return P
    def path(P,w,a):
        xy,z=cam.pr(dis(P))
        if z.min()<.3: return
        c.set_source_rgba(1,1,1,a); c.set_line_width(max(1.3,w*cam.f/z.mean())); c.move_to(*xy[0])
        for p in xy[1:]: c.line_to(*p)
        c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); D=2.0
    zs=np.linspace(0,GZ,15); xs=np.linspace(-GX,GX,25)
    for x in np.linspace(-GX,GX,27): path(np.c_[np.full(15,x),np.full(15,D),zs],.016,.6); path(np.array([[x,0,GZ],[x,D,GZ]]),.016,.5)
    for z in np.linspace(0,GZ,10): path(np.c_[xs,np.full(25,D),np.full(25,z)],.016,.6)
    for s in(-GX,GX):
        for z in np.linspace(0,GZ,10): path(np.array([[s,0,z],[s,D,z]]),.016,.5)
        for y in np.linspace(0,D,7): path(np.array([[s,y,0],[s,y,GZ]]),.016,.5)
    P=np.array([[-GX,0,0],[-GX,0,GZ],[GX,0,GZ],[GX,0,0]],float); xy,z=cam.pr(P)
    if z.min()>.3:
        for w,col in((.21,INK),(.145,WHITE)):
            c.set_source_rgb(*rgb(col)); c.set_line_width(w*cam.f/z.mean()); c.move_to(*xy[0]); [c.line_to(*p) for p in xy[1:]]; c.stroke()
# ---------- boneco ----------
def ry(a): a=math.radians(a); return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
GOLEIRO=dict(padrao='lisa',cores=[YEL],calcao=INK,meiao=INK)
class P0(dict): __getattr__=dict.get
BASE=dict(hr=0,hl=0,kr=4,kl=4,ar=5,al=5,br=10,bl=10,er=12,el=12,lean=3,roll=0,tip=0,sr=3,sl=3,lift=0)
def pose(**k): d=P0(BASE); d.update(k); return d
def mix(a,b,t): return P0({k:lerp(a[k],b[k],t) for k in BASE})
def espelha(p):
    """Troca direita e esquerda: o mesmo gesto com a outra perna."""
    q=P0(p)
    for k in 'hkabes':
        if k+'r' in p: q[k+'r'],q[k+'l']=p[k+'l'],p[k+'r']
    q["roll"]=-p['roll']; return q
def correr(ph,amp=1.,lean=12):
    s,co=math.sin(ph),math.cos(ph)
    return pose(hr=12+46*amp*s,hl=12-46*amp*s,kr=22+70*amp*max(0,co),kl=22+70*amp*max(0,-co),ar=-46*amp*s,al=46*amp*s,er=75,el=75,lean=lean,lift=.10*abs(co)*amp)
def junta(po,pos,yaw):
    """Devolve as juntas em coordenadas do mundo. yaw=0 olha para o gol (+y)."""
    r=math.radians; J={}
    hip=V(0,0,0); le=r(po.lean); up=V(0,math.sin(le),math.cos(le)); J['hip']=hip; J['neck']=up*.56; J['head']=J['neck']+up*.25
    for s,sg in(('r',1),('l',-1)):
        h=V(sg*.085,0,0); a=r(po['h'+s]); b=r(po['s'+s]); d=V(sg*math.sin(b),math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b))
        a2=a-r(po['k'+s]); d2=V(sg*math.sin(b),math.sin(a2)*math.cos(b),-math.cos(a2)*math.cos(b))
        J['h'+s]=h; J['k'+s]=h+d*.45; J['f'+s]=J['k'+s]+d2*.45; J['t'+s]=J['f'+s]+V(0,math.cos(a2),math.sin(a2))*.15
        sh=J['neck']-up*.05+V(sg*.15,0,0); a=r(po['a'+s]); b=r(po['b'+s])
        d=V(sg*math.sin(b),math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b)); a2=a+r(po['e'+s]); b2=b
        d2=V(sg*math.sin(b2),math.sin(a2)*math.cos(b2),-math.cos(a2)*math.cos(b2))
        J['s'+s]=sh; J['e'+s]=sh+d*.28; J['w'+s]=J['e'+s]+d2*.28
    ks=list(J); M=np.array([J[k] for k in ks]); ro=r(po.roll); ti=r(po.tip)
    Rr=np.array([[math.cos(ro),0,math.sin(ro)],[0,1,0],[-math.sin(ro),0,math.cos(ro)]])      # + cai para a direita dele
    Rt=np.array([[1,0,0],[0,math.cos(ti),math.sin(ti)],[0,-math.sin(ti),math.cos(ti)]])        # + cai para a frente
    M=M@Rr.T@Rt.T; M[:,2]-=M[:,2].min()-po.lift-.03
    y=r(yaw); Rz=np.array([[math.cos(y),-math.sin(y),0],[math.sin(y),math.cos(y),0],[0,0,1]]); M=M@Rz.T+V(pos[0],pos[1],pos[2] if len(pos)>2 else 0)
    return dict(zip(ks,M))
def boneco(c,cam,pos,yaw,po,time,num=None,rosto=None):
    J=junta(po,pos,yaw); ks=list(J); xy,z=cam.pr(np.array([J[k] for k in ks])); S=dict(zip(ks,xy)); zz=z.mean()
    if z.min()<.5: return
    u=cam.f/zz; c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def ln(pts,w,col):
        c.set_source_rgb(*rgb(col)); c.set_line_width(w*u); c.move_to(*S[pts[0]]); [c.line_to(*S[p]) for p in pts[1:]]; c.stroke()
    Y=dict(zip(ks,z)); gk=time[0]=='g'; K=GOLEIRO if gk else TIMES[time]; C=K['cores']; cor=(K['calcao'],K['meiao'])
    def perna(s):
        ln(['h'+s,'k'+s,'f'+s,'t'+s],.145,WHITE); ln(['h'+s,'k'+s,'f'+s,'t'+s],.095,INK)
        a,b=S['h'+s],S['k'+s]; m=a+(b-a)*.62
        for w,col in((.235,INK),(.185,cor[0])): c.set_source_rgb(*rgb(col)); c.set_line_width(w*u); c.move_to(*a); c.line_to(*m); c.stroke()
        a,b=S['k'+s],S['f'+s]; m=a+(b-a)*.35; c.set_source_rgb(*rgb(cor[1])); c.set_line_width(.1*u); c.move_to(*m); c.line_to(*b); c.stroke()
    def braco(s):
        ln(['s'+s,'e'+s,'w'+s],.13,WHITE); ln(['s'+s,'e'+s,'w'+s],.082,INK)
        a,b=S['s'+s],S['e'+s]; m=a+(b-a)*.6; c.set_source_rgb(*rgb(K.get('manga',C[0]))); c.set_line_width(.125*u); c.move_to(*a); c.line_to(*m); c.stroke()
        if gk: c.set_source_rgb(*rgb(ORANGE)); c.arc(*S['w'+s],.085*u,0,6.283); c.fill()
    far=lambda p,q: ('r','l') if Y[p+'r']>Y[q+'l'] else ('l','r')
    a=far('k','k'); b=far('e','e'); trunk=(Y['sr']+Y['sl'])/2
    for s in b:
        if Y['e'+s]>trunk+.02: braco(s)
    perna(a[0]); perna(a[1])
    # tronco com a camisa
    hip,neck=S['hip'],S['neck']; ax=neck-hip; L=np.hypot(*ax)+1e-6; ax=ax/L; sh=np.hypot(*(S['sr']-S['sl'])); wd=max(.27*u,min(.40*u,sh*1.28)); n=V(-ax[1],ax[0]); L=max(L,.2*u)
    c.save(); c.translate(*hip); c.rotate(math.atan2(ax[1],ax[0])); rr=.09*u; x0=-.05*u; x1=L+.05*u
    def rr_path():
        c.new_path(); c.arc(x1-rr,-wd/2+rr,rr,-math.pi/2,0); c.arc(x1-rr,wd/2-rr,rr,0,math.pi/2); c.arc(x0+rr,wd/2-rr,rr,math.pi/2,math.pi); c.arc(x0+rr,-wd/2+rr,rr,math.pi,1.5*math.pi); c.close_path()
    rr_path(); c.set_source_rgb(*rgb(WHITE)); c.set_line_width(.075*u); c.stroke_preserve(); c.clip()
    pd=K['padrao']; c.set_source_rgb(*rgb(C[0])); c.paint()
    if pd=='faixas_h':
        k=5; h=(x1-x0)/k
        for i in range(k): c.set_source_rgb(*rgb(C[i%len(C)])); c.rectangle(x0+i*h,-wd,h+1,2*wd); c.fill()
    elif pd=='listras_v':
        k=5; h=wd/k
        for i in range(k): c.set_source_rgb(*rgb(C[i%len(C)])); c.rectangle(x0-5,-wd/2+i*h,x1-x0+10,h+1); c.fill()
    elif pd=='faixa_diagonal':
        c.set_source_rgb(*rgb(C[1])); c.set_line_width(.13*u); c.move_to(x0,-wd*.6); c.line_to(x1,wd*.6); c.stroke()
    elif pd=='faixa_peito':
        for i,k in enumerate(C[1:3]): c.set_source_rgb(*rgb(k)); c.rectangle(x0+(x1-x0)*(.52-.13*i),-wd,(x1-x0)*.13,2*wd); c.fill()
    elif pd=='gola':
        c.set_source_rgb(*rgb(C[1])); c.rectangle(x1-.07*u,-wd,.08*u,2*wd); c.fill()
    c.restore(); c.save(); c.translate(*hip); c.rotate(math.atan2(ax[1],ax[0])); rr_path(); c.set_source_rgb(*rgb(INK)); c.set_line_width(.022*u); c.stroke(); c.restore()
    if num:
        m=hip+(neck-hip)*.55; c.save(); c.translate(*m); c.rotate(math.atan2(ax[1],ax[0])+math.pi/2); c.scale(cl(sh/(.30*u),.2,1),1)
        txt(c,num,0,.12*u,.34*u,K.get('numero',WHITE),'c',K.get('borda_numero',INK),.05*u); c.restore()
    for s in b:
        if Y['e'+s]<=trunk+.02: braco(s)
    hx,hy=S['head']; R=.175*u; c.set_source_rgb(*rgb(CREAM)); c.arc(hx,hy,R,0,6.283); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(.05*u); c.stroke()
    if rosto:    # olhos e boca, só quando está de frente para a câmera
        c.set_source_rgb(*rgb(INK))
        for s in(-1,1): c.arc(hx+s*.06*u,hy-.03*u,.022*u,0,6.283); c.fill()
        if rosto=='grito': c.arc(hx,hy+.075*u,.05*u,0,6.283); c.fill()
        elif rosto=='triste': c.set_line_width(.022*u); c.arc(hx,hy+.12*u,.05*u,math.pi*1.1,math.pi*1.9); c.stroke()
        else: c.set_line_width(.022*u); c.arc(hx,hy+.04*u,.06*u,.15*math.pi,.85*math.pi); c.stroke()
def sombra(c,cam,x,y,r=.42,a=.28):
    k=np.linspace(0,6.283,15)[:-1]; fill(c,cam.poly(np.c_[x+r*np.cos(k),y+r*.8*np.sin(k),np.zeros(14)]),'#04331c',a)
def bola(c,cam,p,rot,R=.16):
    xy,z=cam.pr(V(*p)); u=cam.f/z[0]
    if z[0]<.4: return
    x,y=xy[0]; r=R*u; c.save(); c.arc(x,y,r,0,6.283); c.set_source_rgb(1,1,1); c.fill_preserve(); c.clip()
    c.set_source_rgb(*rgb(INK))
    for a,b in((0,0),(72,60),(144,60),(216,60),(288,60),(0,180),(36,120),(108,120),(180,120),(252,120),(324,120)):
        a,b=math.radians(a),math.radians(b); q=V(math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b)); k=rot
        q=V(q[0]*math.cos(k)-q[2]*math.sin(k),q[1],q[0]*math.sin(k)+q[2]*math.cos(k)); q=V(q[0],q[1]*.8-q[2]*.6,q[1]*.6+q[2]*.8)
        if q[2]>.05: c.arc(x+q[0]*r,y+q[1]*r,r*.27*(.4+.6*q[2]),0,6.283); c.fill()
    c.restore(); c.set_source_rgb(*rgb(INK)); c.set_line_width(max(2,r*.13)); c.arc(x,y,r,0,6.283); c.stroke()
# ---------- texto ----------
def fonte(c,s,w=900): c.select_font_face({900:'Barlow Condensed Black',800:'Barlow Condensed ExtraBold',600:'Barlow Condensed SemiBold'}[w]); c.set_font_size(s)
def txt(c,s,x,y,size,col=WHITE,al='c',edge=INK,ew=0,w=900):
    fonte(c,size,w); e=c.text_extents(s); xx=x-(e.x_advance/2 if al=='c' else e.x_advance if al=='r' else 0)
    c.new_path(); c.move_to(xx,y); c.text_path(s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ew: c.set_source_rgb(*rgb(edge)); c.set_line_width(ew*2); c.stroke_preserve()
    c.set_source_rgb(*rgb(col)); c.fill(); return e.x_advance
def larg(c,s,size,w=900): fonte(c,size,w); return c.text_extents(s).x_advance
def pop(c,x,y,s,f):
    c.save(); c.translate(x,y); c.scale(s,s); f(); c.restore()
