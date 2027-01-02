"""Gol no palito (G5 Delay): transforma um spec.json em vídeo narrado de um gol com bonecos de palito.

  ~/.g5gol/venv/bin/python g5/tools/gol/gol.py <pasta>/spec.json            # vídeo + story.jpg + capa.jpg + check.jpg
  ~/.g5gol/venv/bin/python g5/tools/gol/gol.py <pasta>/spec.json --previa   # só check.jpg (rápido, para acertar as cenas)
Antes, uma vez por máquina: bash g5/tools/gol/instalar.sh. Formato do spec e dos tipos de cena: g5/GOL-NO-PALITO.md.
"""
import json, os, subprocess, sys, tempfile, multiprocessing as mp
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from cena import *
import cena
FPS=30; RUN=.75
S={}; CENAS=[]; DUR=0
class Erro(SystemExit): pass
def erro(m): raise Erro('ERRO NO SPEC: '+m)
# ---------- linha do tempo ----------
TIPOS=('corrida','cartaz','passe','arrancada','chute','comemoracao','festa')
MODOS=('falta','penalti','chute','cabeca','voleio','bicicleta')
def dur_fala(cn,k): return cn.get('_d'+k,0)
def montar(spec,durs):
    """Calcula o começo e a duração de cada cena a partir das falas. durs: {(cena, 'fala'|'fala2'): segundos}"""
    global DUR
    S.clear(); S.update(spec); CENAS.clear(); t=0
    for i,cn in enumerate(spec['cenas']):
        cn=dict(cn,_i=i,_t=t); a=durs.get((i,'fala'),0); b=durs.get((i,'fala2'),0); cn['_a0']=t+.1
        tp=cn['tipo']
        if tp=='corrida':
            ev=max(2.2,a+.05) if cn.get('fim','segue')!='segue' else max(1.8,a+.3); cn['_ev']=t+ev; d=ev
            if cn.get('fim','segue')!='segue': cn['_b0']=t+ev+.45; d=ev+max(1.5,.45+b+.15)
        elif tp=='chute':
            p=max(2.3 if cn['modo'] in('falta','penalti') else 1.5,a+.35); cn['_tk']=t+p; cn['_b0']=t+p-.05
            v=cl(b-.4,1.1,3.0) if b else 1.6; cn['_th']=cn['_tk']+v; d=max(p+v+.6,p+b+.15)
        elif tp=='festa':
            d=max(1.6,a+.15); cn['_q']=t+d; d+=1.7 if cn.get('pergunta') else .6
        else: d=max({'cartaz':1.6,'passe':1.5,'arrancada':2.2,'comemoracao':1.4}[tp],a+.25)
        cn['_d']=round(d*FPS)/FPS; cn['_f']=t+cn['_d']; t=cn['_f']; CENAS.append(cn)
    DUR=t; return t
def validar(sp):
    for k in('a','b'):
        for q in('sigla','padrao','cores','calcao','meiao','torcida'):
            if q not in sp['times'][k]: erro(f'times.{k} sem "{q}"')
        if len(sp['times'][k]['torcida'])<2: erro(f'times.{k}.torcida precisa de 2 cores ou mais')
    if not sp['cenas']: erro('sem cenas')
    for i,c in enumerate(sp['cenas']):
        if c.get('tipo') not in TIPOS: erro(f'cena {i+1}: tipo "{c.get("tipo")}" não existe ({", ".join(TIPOS)})')
        if c['tipo']=='chute':
            if c.get('modo') not in MODOS: erro(f'cena {i+1}: modo deve ser um de {", ".join(MODOS)}')
            x,z=c.get('alvo',(9,9))
            if not(-3.5<=x<=3.5 and .15<=z<=2.3): erro(f'cena {i+1}: alvo fora do gol; x de -3.5 a 3.5, altura de 0.15 a 2.3')
            if not(-45<=c.get('de',[0,0])[1]<=-4): erro(f'cena {i+1}: "de" precisa estar entre y=-45 e y=-4')
    if sum(c['tipo']=='chute' for c in sp['cenas'])!=1: erro('o vídeo precisa de exatamente 1 cena "chute"')
    g=' '.join(l[0] for l in sp['cenas'][0].get('titulo',[])).split()
    if not 1<=len(g)<=7: erro(f'gancho (titulo da 1ª cena) com {len(g)} palavras; o limite é 7')
# ---------- tela ----------
def fundo_hud(c,x,y,w,h,r=20):
    c.new_path()
    for cx,cy,a in((x+w-r,y-h+r,-.5),(x+w-r,y+h-r,0),(x+r,y+h-r,.5),(x+r,y-h+r,1)): c.arc(cx,cy,r,a*math.pi,(a+.5)*math.pi)
    c.close_path()
def hud(c,t):
    ch=next(x for x in CENAS if x['tipo']=='chute'); tg=ch['_f']; y=262; A,B=S['times']['a'],S['times']['b']
    cn=atual(t); pl=S['placar_depois'] if t>=tg else cn.get('placar',S['placar_antes']); tp=cn.get('tempo',S['tempo'])
    wa,wb=max(150,larg(c,A['sigla'],60)+56),max(150,larg(c,B['sigla'],60)+56); wt=max(170,larg(c,tp,54)+52); tot=wa+wb+224+wt; x=540-tot/2
    c.save(); fundo_hud(c,x,y,tot,44); c.set_source_rgb(*rgb(INK)); c.fill_preserve(); c.clip(); c.set_source_rgb(*rgb(ORANGE)); c.rectangle(x+tot-wt,y-50,wt,100); c.fill(); c.restore()
    txt(c,A['sigla'],x+wa/2,y+21,60); txt(c,B['sigla'],x+wa+224+wb/2,y+21,60)
    s=1+.7*(1-out((t-tg)/.35)) if t>=tg else 1
    pop(c,x+wa+42,y,s,lambda: txt(c,str(pl[0]),0,26,76,YEL)); txt(c,'x',x+wa+112,y+16,44,'#9AA3AB'); txt(c,str(pl[1]),x+wa+182,y+26,76,YEL)
    txt(c,tp,x+tot-wt/2,y+19,54); txt(c,'@g5delay',540,182,44,WHITE,'c',INK,6)
    c.set_source_rgb(*rgb(ORANGE)); c.rectangle(0,0,W*t/DUR,14); c.fill()
def titulo(c,linhas,t0,t,fim=1e9):
    """linhas: [[texto, tamanho], ...]. A 1ª sai amarela e as outras brancas; o texto encolhe até caber na largura."""
    y=430
    for i,l in enumerate(linhas or []):
        s=l[0]; size=z=l[1] if len(l)>1 else (210 if i==0 else 150); col=YEL if i==0 else WHITE
        while larg(c,s,z)>940: z-=3
        size=min(size,z*1.25); y+=size*.80; k=(t-t0-.1*i)/.22
        if k>0 and t<fim: pop(c,540,y-size*.33,lerp(1.5 if larg(c,s,z)<620 else 1.14,1,back(k))+.015*min(3,t-t0),lambda: txt(c,s,0,z*.33,z,col,'c',INK,13))
        y+=size*.12
def desenha(c,cam,itens,perto=.5):
    itens=[i for i in itens if np.dot(V(*i[0][:2],1)-cam.p,cam.M[2])>perto]
    for it in itens: sombra(c,cam,it[0][0],it[0][1])
    for it in sorted(itens,key=lambda i:-np.dot(V(*i[0][:2],1)-cam.p,cam.M[2])): boneco(c,cam,it[0],it[1],it[2],it[3],**it[4])
def rumo(d): return math.degrees(math.atan2(-d[0],d[1]))
CHUTE0=dict(hr=-48,hl=10,kr=80,kl=14,ar=45,al=-45,br=45,bl=75,er=15,el=10,lean=6,roll=-12)
CHUTE1=dict(hr=72,hl=-12,kr=6,kl=8,ar=-40,al=40,br=40,bl=70,er=10,el=10,lean=-12,roll=-10,lift=.06)
def poeira(c,cam,x,y,q):
    for i in range(12):
        a=i*.52; p=V(x+.9*math.cos(a)*q,y+1.1*math.sin(a)*q,.15+.6*q*abs(math.sin(a*2))); xy,z=cam.pr(p)
        if z[0]>.5: c.set_source_rgba(.95,.93,.85,.75*(1-q)); c.arc(*xy[0],(.07+.2*q)*cam.f/z[0],0,6.283); c.fill()
# ---------- cenas ----------
def c_corrida(c,t,cn):
    """câmera de lado; fim: 'segue', 'falta' (derrubado) ou 'drible' (o marcador passa direto)"""
    t0,ev=cn['_t'],cn['_ev']; fim=cn.get('fim','segue'); q=cn.get('quem','a'); o='b' if q=='a' else 'a'; tt=t-t0; te=min(tt,ev-t0) if fim=='falta' else tt
    y=-47+6*te; k0=ev-t0; fall=sm((t-ev)/.5) if fim=='falta' else 0; ey=y+(1.7*out((t-ev)/.8) if fim=='falta' else 0)
    cam=Cam((3.1-.5*sm(tt/3.5),ey-.3+.07*min(tt,4),1.5),(-5,ey+.15,1.35),f=1560+30*min(tt,5),cy=1180); campo(c,cam,t)
    ph=tt*12.5; E_=mix(correr(ph,1.05,16),pose(hr=25,hl=-25,kr=50,kl=70,ar=150,al=130,br=35,bl=35,er=20,el=20,tip=80,lean=5),fall); E_.lift=.1*(1-fall)+(.55*math.sin(math.pi*cl((t-ev)/.5)) if fim=='falta' else 0)
    it=[]
    if fim=='segue': it.append(((-6.3,y-2.6-.4*math.sin(tt)),0,correr(ph+1.4,1.1,20),o,{}))
    else:
        gap=lerp(3.1,1.0,sm(tt/k0)); k=sm((t-ev+.4)/.35); esc=pose(hr=78,hl=50,kr=5,kl=75,ar=-50,al=-30,br=40,bl=50,er=20,el=20,lean=-48)
        vy=(-47+6*min(tt,k0))-gap+.75*k+1.1*out((t-ev)/.7); it.append(((-5.35,vy),-4,mix(correr(ph+1.4,1.1,20),esc,k),o,{}))
        if fim=='drible': E_.lift+=.45*math.sin(math.pi*cl((t-ev+.25)/.5))
    it.append(((-5,ey),0,E_,q,{'num':cn['num']} if cn.get('num') else {}))
    for dx,dy,tm,p in((-9,4,o,0),(-12,-3.4,q,2),(-15,9,o,4),(-10,-8,o,1),(-17,2.5,q,3)): it.append(((dx-3,-47+5.6*tt+dy),0,correr(ph*.95+p,.9),tm,{}))
    solta=fim=='falta' and t>=ev; by=y+.9+5.5*out((t-ev)/1.6) if solta else y+.85+.35*math.sin(ph*.5)
    desenha(c,cam,it); pos=(-5.05,by,.16+(0 if solta else .07*abs(math.sin(ph*.5)))); sombra(c,cam,pos[0],pos[1],.2); bola(c,cam,pos,-by*3)
    if fim!='segue' and ev-.05<t<ev+.7: poeira(c,cam,-5,ey-.3 if fim=='falta' else vy+.8,cl((t-ev)/.7))
    if t<ev or fim=='segue' or not cn.get('titulo2'): titulo(c,cn.get('titulo'),-9 if cn['_i']==0 else t0+.05,t)
    else: titulo(c,cn['titulo2'],ev+.12,t)
def taca(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def sh():
        c.new_path(); c.move_to(-60,-210); c.line_to(60,-210); c.curve_to(60,-110,30,-85,12,-75); c.line_to(12,-35); c.line_to(45,-20); c.line_to(45,0); c.line_to(-45,0); c.line_to(-45,-20); c.line_to(-12,-35); c.line_to(-12,-75); c.curve_to(-30,-85,-60,-110,-60,-210); c.close_path()
    for w,col in((26,INK),(12,YEL)):
        c.set_source_rgb(*rgb(col)); c.set_line_width(w)
        for g in(-1,1): c.new_path(); c.move_to(g*56,-190); c.curve_to(g*115,-190,g*100,-120,g*36,-105); c.stroke()
    sh(); c.set_source_rgb(*rgb(INK)); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(*rgb(YEL)); c.fill()
    c.set_source_rgba(1,1,1,.7); c.set_line_width(9); c.move_to(-38,-190); c.curve_to(-38,-140,-30,-120,-22,-108); c.stroke(); c.restore()
def tom(h,k): return '#%02x%02x%02x'%tuple(int(255*cl(v*k if k<1 else v+(1-v)*(k-1))) for v in rgb(h))
def raios(c,t,cor,cx=540,cy=1150):
    c.set_source_rgb(*rgb(cor)); c.paint(); c.set_source_rgb(*rgb(tom(cor,1.13)))
    for i in range(12):
        k=i*math.pi/6+t*.25; c.move_to(cx,cy); c.line_to(cx+2200*math.cos(k),cy+2200*math.sin(k)); c.line_to(cx+2200*math.cos(k+.26),cy+2200*math.sin(k+.26)); c.close_path(); c.fill()
    c.set_source_rgb(*rgb(tom(cor,.72))); c.rectangle(0,1440,W,H); c.fill()
def c_cartaz(c,t,cn):
    """fundo liso: um grupo comemora (ou lamenta) e, se quiser, um jogador do outro time olha"""
    t0=cn['_t']; raios(c,t,cn.get('fundo',BLUE)); tt=t-t0; cam=Cam((0,-7.5,1.5),(0,0,1.25),f=1650,cy=1180); g=cn.get('grupo','b'); hum=cn.get('humor','feliz'); fr=cn.get('frente'); dx=.45 if fr else 0; it=[]
    for i,(x,y) in enumerate(((-1.08,.3),(1.08,.3),(-.45,1.5),(.62,1.5))):
        j=abs(math.sin(t*6+i*1.3)); po=pose(hr=10*j,hl=-5*j,kr=30*j,kl=25*j,ar=160,al=160,br=18,bl=18,er=10+20*j,el=10,lift=.32*j) if hum=='feliz' else pose(ar=10+3*math.sin(t*3+i),al=10,lean=14,er=5,el=5)
        it.append(((x+dx,y),180,po,g,{'rosto':hum}))
    desenha(c,cam,it)
    if cn.get('taca'): taca(c,540+255*dx,1430+12*math.sin(t*6),1.25*back(tt/.3))
    if fr: desenha(c,cam,[((-1.2,-1.6),180,pose(ar=10,al=10,lean=14,er=5,el=5) if hum=='feliz' else pose(ar=160,al=160,br=20,bl=20,lift=.2*abs(math.sin(t*6))),fr,{'rosto':'triste' if hum=='feliz' else 'feliz'})])
    titulo(c,cn.get('titulo'),-9 if cn['_i']==0 else t0+.05,t)
def arco(a,b,h,u): return V(lerp(a[0],b[0],u),lerp(a[1],b[1],u),lerp(a[2],b[2],u)+h*4*u*(1-u))
def c_passe(c,t,cn):
    """passe ou cruzamento: sai de 'de', chega em 'para'; a câmera vai atrás da bola"""
    t0=cn['_t']; A,B=V(*cn['de']),V(*cn['para']); d=(B-A)/np.linalg.norm(B-A); n=V(d[1],-d[0]); q=cn.get('quem','a'); o='b' if q=='a' else 'a'
    tk=t0+.45; u=cl((t-tk)/(cn['_f']-tk-.12)); h=cn.get('altura',.3); D=np.linalg.norm(B-A); p=arco((*A,.16),(*B,.16),h,u); k=sm(u)
    base=A+d*D*k*.82; cam=Cam((*(base-d*9.5-n*1.6),2.9+h*.25),(*(base+d*6),1.3),f=1500,cy=1120); campo(c,cam,t); gol(c,cam)
    r=cl((t-t0)/.45); pp=A-d*lerp(2.6,.4,r)-n*.2; po=mix(correr(r*7,.9,12),pose(**CHUTE0),sm((r-.5)/.3)) if r<.85 else mix(pose(**CHUTE0),pose(**CHUTE1),(r-.85)/.15)
    if t>tk: po=mix(pose(**CHUTE1),pose(lean=6),sm((t-tk-.2)/.4)); pp=A-d*.4-n*.2+d*.6*out((t-tk)/.5)
    it=[((*pp,),rumo(d),po,q,{'num':cn['num']} if cn.get('num') else {})]; g=V(0,0)-B; g=g/np.linalg.norm(g); cor=cn.get('corre',4.0)
    rp=B-g*(cor*(1-u)+.5); it.append(((*rp,),rumo(g),correr(t*11,1,13),q,{'num':cn['num2']} if cn.get('num2') else {}))
    for i,(x,y) in enumerate(((.35,2.6),(.55,-2.9),(.8,3.4))): z=A+d*D*x+n*y; it.append(((*(z+g*1.2*u),),rumo(A-z) if u<.5 else rumo(g),correr(t*10+i*2,.6,10),o,{}))
    desenha(c,cam,it,2.5); sombra(c,cam,p[0],p[1],.2); bola(c,cam,p,t*9); titulo(c,cn.get('titulo'),-9 if cn['_i']==0 else t0+.05,t)
def c_arrancada(c,t,cn):
    """o jogador conduz de 'de' até 'para' passando por n marcadores; câmera atrás dele"""
    t0=cn['_t']; A,B=V(*cn['de']),V(*cn['para']); N=cn.get('marcadores',3); D=np.linalg.norm(B-A); d=(B-A)/D; n=V(d[1],-d[0]); q=cn.get('quem','a'); o='b' if q=='a' else 'a'
    u=(t-t0)/cn['_d']; v=min(D,11.5*cn['_d']); A=B-d*v; s=u*v
    def zig(s): return 1.15*math.sin(math.pi*(s/v*N+.0))*min(1,(v-s)/3)
    def pos(s): return A+d*s+n*zig(s)
    P=pos(s); ya=rumo(pos(min(v,s+.6))-pos(s-.6)) if s<v-.1 else rumo(d); cam=Cam((*(A+d*(s-8.6)+n*(.35*zig(s)-.8)),3.1),(*(A+d*(s+4)+n*.3*zig(s)),1.1),f=1480,cy=1150); campo(c,cam,t); gol(c,cam)
    it=[((*P,),ya,correr(s*2.0,1.05,15),q,{'num':cn['num']} if cn.get('num') else {})]
    for i in range(N):
        sd=v*(i+.5)/N; lado=1 if i%2==0 else -1; k=sm((s-sd+2.6)/2.2); z=A+d*(sd+.5)+n*(-lado*(1.5-2.0*(1-k))*1.0)-d*(1-k)*-2.6
        esc=pose(hr=75,hl=45,kr=5,kl=80,ar=-50,al=-30,br=45,bl=50,lean=-46); it.append(((*z,),rumo(-d)+lado*65*k,mix(correr(s*1.9+i,.9,10),esc,k),o,{}))
    for i,(x,y) in enumerate(((-9,5),(10,9),(-13,14),(13,-1))): it.append(((*(A+d*(s*.9+y)+n*x),),rumo(d),correr(s*1.8+i*2,.95),(q,o)[i%2],{}))
    b=pos(min(v,s+.75+.3*math.sin(s*1.1))); desenha(c,cam,it,2.5); sombra(c,cam,b[0],b[1],.2); bola(c,cam,(b[0],b[1],.16),s*3)
    titulo(c,cn.get('titulo'),-9 if cn['_i']==0 else t0+.05,t)
ALT=dict(falta=.16,penalti=.16,chute=.16,cabeca=2.12,voleio=.85,bicicleta=1.75)
def c_chute(c,t,cn):
    t0,tk,th=cn['_t'],cn['_tk'],cn['_th']; m=cn['modo']; parada=m in('falta','penalti'); q=cn.get('quem','a'); o='b' if q=='a' else 'a'
    B=V(*cn['de']); R=np.linalg.norm(B); d=-B/R; n=V(d[1],-d[0]); z0=ALT[m]; HX,HZ=cn['alvo']; curva=cn.get('curva',0); alt=cn.get('altura',1.75 if m=='falta' else .25); pe=-1 if cn.get('pe')=='esquerdo' else 1
    def traj(u): return V(lerp(B[0],HX,u)+curva*4*u*(1-u)*(1-.25*u),lerp(B[1],0,u),z0+(HZ-z0)*u+alt*4*u*(1-u)*(.75+.5*u)*.95)
    u=cl((t-tk)/(th-tk)); dv=th-tk; fl=sm((t-tk-.05)/(dv*.8)); bb=B-d*.4-n*.2*pe; r=cl((t-tk+RUN)/RUN)
    # onde está o batedor
    if parada: a=B-d*4.2-n*1.3*pe; pp=lerp(a,bb,r**1.15) if r>0 else a
    else: vel=5.2; pp=bb-d*max(0,tk-t)*vel
    p1,g1=V(*(B-d*12.3),2.2),V(*(B+d*.76*R),1.75); yf=min(-12.5,B[1]-5.5); p2,g2=V(HX*.46,yf,1.85),V(HX*.44,0,1.85); f2=1560*(-yf/12.5)
    if parada and R>18: k=sm((t-t0)/min(1.75,tk-t0-.6)); p=lerp(V(*(B-d*19.8),13),p1,k); g=lerp(V(*(B*.55),0),g1,k); f=lerp(1250,2500,k)
    else: k=1; of=np.r_[(pp-bb)*(0 if parada else 1),0]; p,g,f=p1+of,g1+of*.5,2500
    if u>0: p,g,f=lerp(p1,p2,fl),lerp(g1,g2,fl),lerp(2500,f2,fl)
    if t>th: s=.10*math.exp(-(t-th)*7); p=p+V(s*math.sin(t*90),0,s*math.cos(t*77))
    cam=Cam(p,g,f=f,cy=1060); campo(c,cam,t,sm((t-th)/.3)); gol(c,cam,(HX,HZ) if t>th else None,t-th); it=[]
    if m=='falta':
        J=cl((u-.08)/.42); nb=cn.get('barreira',5); cb=B+d*9.15-n*.75
        for i in range(nb):
            z=cb+n*(i-(nb-1)/2)*.52; it.append(((*z,),rumo(-d),pose(ar=22,al=22,br=-14,bl=-14,er=18,el=18,hr=4,hl=-4,kr=4+30*math.sin(math.pi*J),kl=4+20*math.sin(math.pi*J),lift=.5*math.sin(math.pi*J)*(.85+.15*math.sin(i*2.1)),lean=2+2*math.sin(t*3+i)),o,{}))
    # goleiro
    G=cn.get('goleiro','pula'); sg=1 if HX>=0 else -1; gy=-cn.get('goleiro_adiantado',.45); w=sm((u-.60)/.40); par=pose(hr=18,hl=18,kr=34,kl=34,ar=30,al=30,br=40,bl=40,er=40,el=40,lean=16,sr=14,sl=14)
    gx=cn.get('goleiro_x',.25*sg); baixo=HZ<1.0
    if G=='pula':
        gk=mix(par,pose(hr=-10,hl=25,kr=35,kl=20,ar=165,al=176,br=12,bl=4,er=8,el=2,lean=4,roll=-82 if baixo else -62),w)
        if sg<0: gk=espelha(gk)
        gk.lift=(.18 if baixo else .95*cl(HZ/2.14,.5,1))*math.sin(math.pi*.5*w)*(1 if t<th else max(0,1-((t-th)/.5)**2)); gx=gx+.18*math.sin(t*5)*(1-w)+(HX-sg*1.58-gx)*w
    elif G=='volta':      # adiantado: recua olhando a bola passar por cima
        w=sm((u-.25)/.7); gk=mix(par,pose(hr=-15,hl=12,kr=15,kl=15,ar=170,al=165,br=14,bl=14,er=4,el=4,lean=-16),w); gk.lift=.30*math.sin(math.pi*cl((u-.72)/.4)); gy=lerp(gy,gy*.3-.3,w); gx=lerp(gx,HX*.55,w)
    else: gk=mix(par,pose(ar=8,al=8,lean=4,hr=6,hl=-6),w)      # fica parado
    it.append(((gx,gy),180,gk,'g',{}))
    if m!='penalti':
        # os outros ficam do lado oposto ao canto escolhido e fora da linha do chute, para não tapar o gol
        L=((5.5,-13,q,20),(6.3,-12.2,o,190),(4.4,-14.5,o,185),(8.8,-16.5,o,160)) if parada else ((3.4,B[1]*.45,o,180),(4.9,B[1]*.5,o,170),(6.8,B[1]*.6,q,10))
        for x,y,tm,ya in L:
            x*=-sg
            if abs(x-lerp(B[0],HX,1-y/B[1]))<2.0: continue
            it.append(((x,y),ya,pose(lean=8+3*math.sin(t*4+x),hr=10,hl=-8,kr=14,kl=10,ar=20,al=-15,br=25,bl=25,er=40,el=40),tm,{}))
        if not parada and cn.get('perseguidor',True): z=pp-d*1.9+n*1.5*pe; it.append(((*z,),rumo(d),correr(t*11,1,16),o,{}))
    # batedor
    yaw=rumo(bb-(B-d*4.2-n*1.3*pe)) if parada else rumo(d)
    if parada and r<=0: po=pose(lean=4+1.5*math.sin(t*4),ar=6,al=6,br=26,bl=26,er=28,el=28,sr=7,sl=7); yaw=yaw*.6
    elif m in('falta','penalti','chute'):
        po=correr(r*9.4+.4 if parada else (t-tk)*11.5+9.8,.95,14); b0,b1=pose(**CHUTE0),pose(**CHUTE1)
        if r>=.9: po=mix(b0,b1,out((r-.9)/.1))
        elif r>.66: po=mix(po,b0,sm((r-.66)/.2))
        if t>tk: po=mix(b1,pose(hr=20,kr=20,lean=8,br=40,bl=40),sm((t-tk-.25)/.5))
    else:
        s=sm((t-tk+.42)/.34); e=out((t-tk+.07)/.12); fim=sm((t-tk-.15)/.5)
        A,Z={'cabeca':(pose(ar=40,al=40,br=50,bl=50,er=40,el=40,lean=-24,hr=-20,hl=-10,kr=50,kl=60,lift=.42),pose(ar=-30,al=-30,br=55,bl=55,er=30,el=30,lean=26,hr=15,hl=5,kr=25,kl=30,lift=.45)),
             'voleio':(pose(hr=-35,hl=8,kr=85,kl=10,ar=20,al=-20,br=70,bl=80,lean=-8,roll=-34),pose(hr=82,hl=-4,kr=4,kl=10,ar=-30,al=30,br=70,bl=80,lean=-20,roll=-38,lift=.1)),
             'bicicleta':(pose(hr=10,hl=75,kr=40,kl=40,ar=-30,al=-30,br=60,bl=60,tip=-65,lift=.75),pose(hr=82,hl=10,kr=0,kl=60,ar=-50,al=-50,br=65,bl=65,tip=-100,lift=.95))}[m]
        po=mix(mix(correr((t-tk)*11.5,.95,14),A,s),Z,e); po=mix(po,pose(hr=10,kl=40,kr=40,lean=10,br=40,bl=40,tip=-95 if m=='bicicleta' else 0),fim)
        if m=='bicicleta': yaw=rumo(d)+180; pp=bb-d*max(0,tk-t)*3.0 if t<tk else bb
    if pe<0: po=espelha(po)
    if t>tk and m!='bicicleta': pp=bb+d*.7*out((t-tk)/.6)
    it.append(((*pp,),yaw,po,q,{'num':cn['num']} if cn.get('num') else {}))
    # bola
    if t>th: bp=V(HX-.1*sg*cl(t-th),min(1.5,7*(t-th)),max(.16,HZ-5*max(0,t-th-.15)**2*1.3))
    elif u>0 or parada: bp=traj(u)
    elif cn.get('vem_de'): bp=arco((*cn['vem_de'],.16),(*B,z0),cn.get('vem_altura',.2 if z0<.5 else 2.2),cl((t-t0)/(tk-t0)))
    else: bp=V(*(pp+d*(.95+.25*math.sin(t*9))+n*.15),.16); bp=V(*lerp(bp[:2],B,sm((t-tk+.5)/.5)),.16)
    it=[i for i in it if np.dot(V(*i[0][:2],1)-cam.p,cam.M[2])>4.3]; prof=lambda P: np.dot(V(P[0],P[1],1)-cam.p,cam.M[2]); pb=prof(bp); far=[i for i in it if prof(i[0])>pb]; near=[i for i in it if prof(i[0])<=pb]
    if m=='falta' and t<tk and cn.get('linha',True):
        qz=sm((t-t0-.2)/.6)
        for i in range(25):
            if i/25<qz: line3(c,cam,(*(B-B*((i+.12)/25)),.02),(*(B-B*((i+.68)/25)),.02),.22,YEL,cl((tk-RUN+.1-t)/.3))
    desenha(c,cam,far)
    if u<=0: sombra(c,cam,bp[0],bp[1],.2); bola(c,cam,bp,0 if parada else t*9); desenha(c,cam,near)
    else:
        desenha(c,cam,near); us=np.linspace(max(0,u-.62),u,46); xy,z=cam.pr(np.array([traj(x) for x in us])); al=1 if t<th else cl(1-(t-th)/.5); c.set_line_cap(cairo.LINE_CAP_BUTT)
        for i in range(1,len(us)):
            if z[i]>.5 and z[i-1]>.5:
                w=i/len(us); c.set_source_rgba(*[lerp(a_,b_,w) for a_,b_ in zip(rgb(ORANGE),rgb(YEL))],al*w*cl((z[i]-2.5)/4)); c.set_line_width(.26*w*cam.f/z[i]); c.move_to(*xy[i-1]); c.line_to(*(xy[i]+(xy[i]-xy[i-1])*.06)); c.stroke()
        sombra(c,cam,bp[0],min(bp[1],1.6),.22); bola(c,cam,bp,u*16,R=.17)
    T1,T2=cn.get('titulo'),cn.get('titulo2'); meio=t0+(tk-RUN*.5-t0)*.5; ini=-9 if cn['_i']==0 else t0+.3
    if T2: titulo(c,T1,ini,t,fim=meio-.08); titulo(c,T2,meio,t,fim=tk-.1)
    else: titulo(c,T1,ini,t,fim=tk-.1)
    titulo(c,cn.get('titulo_gol'),th-.05,t)
def confete(c,t,t0,cores,n=130):
    r=random.Random(3); cores=[*cores,YEL,WHITE,ORANGE]
    for i in range(n):
        x=r.random()*1080; v=300+r.random()*420; y0=-r.random()*1500; s=12+r.random()*16; p=r.random()*6; y=y0+v*(t-t0)+350; x+=40*math.sin(t*2+p)
        if -30<y<H: c.save(); c.translate(x,y); c.rotate(t*3+p); c.scale(1,math.sin(t*6+p)); c.set_source_rgb(*rgb(cores[i%len(cores)])); c.rectangle(-s/2,-s*.3,s,s*.6); c.fill(); c.restore()
def c_comemoracao(c,t,cn):
    t0=cn['_t']; tt=t-t0; q=cn.get('quem','a'); y=-8-5.2*tt; cam=Cam((.5,y-6.2,1.25),(.5,y,1.35),f=1620,cy=1210); campo(c,cam,t,1); gol(c,cam); ph=t*12; P=correr(ph,1,6)
    P.update(ar=60+14*math.sin(ph),al=60-14*math.sin(ph),br=72,bl=72,er=8,el=8); it=[((.5,y),180,P,q,{'rosto':'grito'})]
    for i,(dx,dy) in enumerate(((-1.5,2.6),(1.6,2.2),(-.5,4.6),(2.7,4.8),(-2.8,5.4))):
        k=correr(ph+i*1.3,1,12)
        if i%2==0: k.update(ar=165,al=165,br=20,bl=20,er=5,el=5)
        it.append(((.5+dx*(1-.1*min(tt,3)),y+dy-.9*min(tt,1.5)),180,k,q,{'rosto':'grito'}))
    desenha(c,cam,it); confete(c,t,t0-1.2,TIMES[q]['torcida']); titulo(c,cn.get('titulo') or [['GOOOOL!',330]],t0+.02,t)
def c_festa(c,t,cn):
    t0=cn['_t']; q=cn.get('quem','a'); raios(c,t,cn.get('fundo','#C4121A')); cam=Cam((0,-7.6,1.5),(0,0,1.25),f=1600,cy=1200); it=[]
    for i,(x,y) in enumerate(((-.78,.2),(.78,.2),(-1.5,1.2),(1.5,1.2),(0,1.3),(-.75,2.3),(.75,2.3))):
        j=abs(math.sin(t*5.5+i*1.1)); it.append(((x,y),180,pose(hr=14*j,hl=-6*j,kr=40*j,kl=30*j,ar=165,al=165,br=20,bl=20,er=6,el=6,lift=.34*j),q,{'rosto':'feliz'}))
    j=abs(math.sin(t*5.5)); it.append(((0,-.9),180,pose(ar=168,al=168,br=9,bl=9,er=2,el=2,kr=20*j,kl=20*j,hr=8*j,lift=.2*j),q,{'rosto':'grito'})); desenha(c,cam,it)
    if cn.get('taca'): J=junta(it[-1][2],(0,-.9),180); xy,_=cam.pr(np.array([J['wr'],J['wl']])); k=xy.mean(0); taca(c,k[0],k[1]+18,.95)
    confete(c,t,t0-2.2,TIMES[q]['torcida']); Q=cn['_q'] if cn.get('pergunta') else 1e9
    if t<Q: titulo(c,cn.get('titulo'),t0+.05,t)
    else: titulo(c,cn['pergunta'],Q,t)
def atual(t): return next((x for x in CENAS if t<x['_f']-1e-6),CENAS[-1])
def quadro(t):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); cn=atual(t); globals()['c_'+cn['tipo']](c,t,cn); hud(c,t)
    cortes=[x['_t'] for x in CENAS[1:]]+[x['_th'] for x in CENAS if '_th' in x]; fl=max([.75*(1-(t-k)/.14) for k in cortes if 0<=t-k<.14]+[0])
    if fl: c.set_source_rgba(1,1,1,fl); c.paint()
    s.flush(); return s
def imagem(t):
    from PIL import Image
    return Image.frombuffer('RGB',(W,H),bytes(quadro(t).get_data()),'raw','BGRX',0,1)
# ---------- saída ----------
def iniciar(spec,durs): times(spec['times']['a'],spec['times']['b']); montar(spec,durs)
def parte(a):
    o,f0,f1=a; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','27','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(bytes(quadro(f/FPS).get_data()))
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg falhou')
    return o
def folha(pasta):
    """check.jpg: 3 ou mais momentos de cada cena, com o segundo escrito, para o revisor"""
    from PIL import Image,ImageDraw
    ts=[]
    for x in CENAS:
        ts+=[x['_t']+.02 if x['_i']==0 else x['_t']+.3,x['_t']+x['_d']*.55,x['_f']-.08]
        if x['tipo']=='chute': ts+=[x['_tk'],*(lerp(x['_tk'],x['_th'],k) for k in(.2,.4,.6,.8)),x['_th']+.2]
        if x.get('_ev'): ts+=[x['_ev']+.15]
        if x.get('_q') and x.get('pergunta'): ts+=[x['_q']-.1]
    ts=sorted(ts); w,h=270,480; L=8; im=Image.new('RGB',(w*L,h*math.ceil(len(ts)/L)))
    for i,t in enumerate(ts):
        q=imagem(t).resize((w,h)); ImageDraw.Draw(q).text((8,h-22),f'{t:.2f}s',fill='white'); im.paste(q,(i%L*w,i//L*h))
    im.save(os.path.join(pasta,'check.jpg'),quality=85)
def main():
    sp=json.load(open(sys.argv[1],encoding='utf-8')); pasta=os.path.dirname(os.path.abspath(sys.argv[1])); validar(sp); previa='--previa' in sys.argv
    import voz
    itens=[(i,k,c[k].strip()) for i,c in enumerate(sp['cenas']) for k in('fala','fala2') if c.get(k,'').strip()]; wav={}; motivo=''
    if not itens: motivo='nenhuma cena tem "fala"'
    elif not previa:
        try: wav=voz.gerar(itens,sp.get('pronuncia',{}))
        except Exception as e: motivo=f'{type(e).__name__}: {e}'
    durs={(i,k):(len(wav[i,k])/voz.SR if wav else len(x)/17.5) for i,k,x in itens}
    iniciar(sp,durs); folha(pasta)
    av=[]; n=sum(len(x) for *_,x in itens)
    if not 15<=DUR<=28: av.append(f'vídeo com {DUR:.1f}s; o alvo é 15 a 28 s')
    if not 180<=n<=330: av.append(f'falas com {n} caracteres; o alvo é 180 a 330')
    for i,k,x in itens:
        if len(x.split())<4: av.append(f'fala "{x}" é curta demais e costuma sair embolada; use 4 palavras ou mais')
    for a in av: print('ATENÇÃO:',a)
    for x in CENAS: print(f"  cena {x['_i']+1} {x['tipo']}: {x['_t']:.2f}s a {x['_f']:.2f}s")
    if previa: print(f'prévia: {pasta}/check.jpg ({DUR:.1f}s, com a duração das falas estimada)'); return
    with tempfile.TemporaryDirectory() as tmp:
        N=round(DUR*FPS); k=12; ps=[(f'{tmp}/p{i:02d}.mp4',N*i//k,N*(i+1)//k) for i in range(k)]
        with mp.get_context('fork').Pool(min(4,os.cpu_count() or 1)) as pool: o=pool.map(parte,ps,1)
        open(f'{tmp}/l.txt','w').write(''.join(f"file '{x}'\n" for x in o)); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/l.txt','-c','copy',f'{tmp}/mudo.mp4'],check=True)
        voz.sonorizar(f'{tmp}/mudo.mp4',os.path.join(pasta,'video.mp4'),CENAS,DUR,wav,tmp)
    im=imagem(0); im.save(os.path.join(pasta,'story.jpg'),quality=92); im.save(os.path.join(pasta,'capa.jpg'),quality=92)
    print(f'ok: vídeo de {DUR:.1f}s em {pasta}/video.mp4')
    print(f'NARRAÇÃO: não ({motivo}); NÃO publique este vídeo sem narração' if motivo else 'NARRAÇÃO: sim')
    if wav and '--sem-transcricao' not in sys.argv: print('TRANSCRIÇÃO DO ÁUDIO (confira com as falas): '+voz.transcrever(os.path.join(pasta,'video.mp4')))
if __name__=='__main__': main()
