"""Voz (Kokoro, gratuita e sem chave), efeitos sintetizados e mixagem do gol no palito."""
import os, re, subprocess, numpy as np
SR=44100; VOZ='pm_alex'; VEL=1.12
BASE=os.path.expanduser('~/.g5gol'); TRACK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','assets','trilha-padrao.m4a')
# nomes que o Kokoro erra: palavra -> fonemas (IPA). O spec pode acrescentar outros em "pronuncia".
PRONUNCIA={'Edílson':'edʒˈiʊsoŋ','Petkovic':'pˈɛtkovitʃ'}
FIX=[('lj','ʎ'),('kˈuɾəvæ','kˈuɾvæ')]
def fonemas(k,t,pr):
    f=k.tokenizer.phonemize(t,'pt-br')      # a frase inteira primeiro, para manter a ligação entre as palavras
    sem=lambda x: re.sub('[ˈˌ]','',x)
    for p,ipa in {**PRONUNCIA,**pr}.items():
        if p not in t: continue
        alvo=sem(k.tokenizer.phonemize(p,'pt-br').strip()); m=re.search('[ˈˌ]*'.join(['',*map(re.escape,alvo)]),f)
        if m: f=f[:m.start()]+ipa+f[m.end():]
        else: print(f'ATENÇÃO: não consegui trocar a pronúncia de "{p}"')
    for a,b in FIX: f=f.replace(a,b)
    return f
def gerar(itens,pr):
    from kokoro_onnx import Kokoro
    k=Kokoro(f'{BASE}/kokoro-v1.0.onnx',f'{BASE}/voices-v1.0.bin'); R={}
    for i,c,t in itens:
        s,sr=k.create(fonemas(k,t,pr),voice=VOZ,speed=VEL,is_phonemes=True); ix=np.where(np.abs(s)>.01)[0]
        if len(ix)<1000: raise RuntimeError(f'voz vazia em "{t}"')
        s=s[max(0,ix[0]-2400):ix[-1]+1800]; R[i,c]=np.interp(np.arange(int(len(s)*SR/sr))*sr/SR,np.arange(len(s)),s)
    return R
def banda(x,a,b):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=np.exp(-(np.maximum(0,a-f)/(a*.4))**2)*np.exp(-(np.maximum(0,f-b)/(b*.5))**2); y=np.fft.irfft(F,len(x)); return y/np.abs(y).max()
def sonorizar(mudo,out,cenas,dur,wav,tmp):
    import soundfile as sf
    N=int(dur*SR); t=np.arange(N)/SR; rng=np.random.default_rng(2); fx=np.zeros(N)
    def put(s,at): i=max(0,int(at*SR)); s=s[:max(0,N-i)]; fx[i:i+len(s)]+=s
    def apito(d): q=np.arange(int(d*SR))/SR; return .17*(np.sin(2*np.pi*2850*q+5*np.sin(2*np.pi*38*q))+.4*np.sin(2*np.pi*3050*q))*np.minimum(1,q/.01)*np.minimum(1,(d-q)/.04)
    def baque(f0,d,a): q=np.arange(int(d*SR))/SR; return a*np.sin(2*np.pi*(f0*q+f0*.06*(1-np.exp(-q*40))))*np.exp(-q/(d/5))
    def chute(at,a): put(baque(95,.28,a),at); n=int(.03*SR); put(.35*a*rng.standard_normal(n)*np.exp(-np.arange(n)/SR/.006),at)
    ch=next(x for x in cenas if x['tipo']=='chute'); tk,th=ch['_tk'],ch['_th']; parada=ch['modo'] in('falta','penalti')
    pts=[(0,.16)]
    for x in cenas:
        if x['_t']<ch['_t']:
            if x['tipo']=='cartaz': pts+=[(x['_t'],.08),(x['_f']-.01,.1)]
            else: pts+=[(x['_t']+.01,.16),(x['_f']-.05,.26)]
            if x['tipo']=='corrida' and x.get('fim','segue')!='segue': pts+=[(x['_ev']-.3,.24),(x['_ev']+.2,.42)]
    pts+=[(ch['_t']+.02,.16),(tk-.7,.26),(tk,.14),(tk+.3,.16),(th-.1,.34),(th+.12,1),(th+1.5,.9),(max(th+2.5,dur-3),.5),(dur-.8,.35),(dur,0)]; pts.sort()
    mur=banda(rng.standard_normal(N),350,1100)*.7+banda(rng.standard_normal(N),900,2600)*.3
    fx+=mur*(1+.25*np.sin(2*np.pi*.7*t)+.15*np.sin(2*np.pi*2.3*t+1))*np.interp(t,*zip(*pts))*.55
    for x in cenas:
        if x['tipo']=='corrida' and x.get('fim')=='falta': put(baque(75,.3,.6),x['_ev']); put(apito(.16),x['_ev']+.12); put(apito(.5),x['_ev']+.34)
        if x['tipo']=='passe': chute(x['_t']+.45,.7)
    if parada:
        put(apito(.35),tk-1.3)
        for k in range(4): put(baque(55,.25,.5),tk-2.1+k*.5); put(baque(50,.22,.35),tk-1.95+k*.5)
    chute(tk,1.0); n=int(.45*SR); q=np.arange(n)/SR; put(banda(rng.standard_normal(n),2500,7000)*.4*np.exp(-q/.12)*np.minimum(1,q/.01),th)
    for x in cenas[1:]: n=int(.3*SR); q=np.arange(n)/n; put(banda(rng.standard_normal(n),500,3500)*.16*np.sin(np.pi*q)**2,x['_t']-.15)
    sf.write(f'{tmp}/fx.wav',np.clip(fx,-1,1),SR); v=bool(wav); mv,fv=(.14,.42) if v else (.42,.8)
    ins=['-i',mudo,'-stream_loop','-1','-i',TRACK,'-i',f'{tmp}/fx.wav']
    fc=[f"[1:a]atrim=0:{dur},aresample=44100,volume='{mv}*if(between(t,{tk-.75},{th}),0.35,1)':eval=frame,afade=t=out:st={dur-1}:d=1[m]",f'[2:a]aformat=channel_layouts=stereo,volume={fv}[x]']; lab='[m][x]'
    if v:
        b=np.zeros(N); fim=0
        for x in cenas:
            for k,a in(('fala','_a0'),('fala2','_b0')):
                s=wav.get((x['_i'],k))
                if s is None: continue
                if a not in x: raise RuntimeError(f'cena {x["_i"]+1}: "fala2" não vale neste tipo de cena')
                i=int(x[a]*SR)
                if i<fim-SR*.05: raise RuntimeError(f'cena {x["_i"]+1}: as falas ficariam uma em cima da outra')
                fim=i+len(s); s=s[:max(0,N-i)]; b[i:i+len(s)]+=s
        sf.write(f'{tmp}/v.wav',b,SR); ins+=['-i',f'{tmp}/v.wav']
        fc+=['[3:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-2:LRA=9,aresample=44100,asplit[v][k]','[x][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=250[x2]']; lab='[m][x2][v]'
    fc.append(f"{lab}amix=inputs={3 if v else 2}:normalize=0,loudnorm=I={-15 if v else -17}:TP=-1.5:LRA=11,aresample=44100[a]")
    subprocess.run(['ffmpeg','-y','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(dur),'-movflags','+faststart',out],check=True)
def transcrever(video):
    """Ninguém na rotina consegue ouvir o vídeo: um transcritor diz o que se entende do áudio final."""
    try:
        import sherpa_onnx
        d=f'{BASE}/whisper/small-'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',num_threads=4)
        b=subprocess.run(['ffmpeg','-loglevel','error','-i',video,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
        st=r.create_stream(); st.accept_waveform(16000,np.frombuffer(b,np.float32)); r.decode_stream(st); return st.result.text.strip()
    except Exception as e: return f'não deu ({type(e).__name__})'
