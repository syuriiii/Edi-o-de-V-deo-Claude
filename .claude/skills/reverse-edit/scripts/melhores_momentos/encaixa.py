# troca quadros do vídeo pronto pelos trechos renderizados (seg3/<quadro>.mp4), converte a cor de verdade e põe o som novo
# base.mp4 = render original; corte.json (opcional) = faixas do original que ficam; trechos.json = faixas trocadas
import json,subprocess,os,sys
base,saida=sys.argv[1],sys.argv[2]; W,H=1080,1920; B=W*H*3//2
G=json.load(open('corte.json')) if os.path.exists('corte.json') else [[0,10**9]]; S={a:b for a,b in json.load(open('trechos.json'))}
dur=json.load(open('rot/video3.json'))['roteiro']['dur']; N=round(dur*30)
le=lambda f,*x:subprocess.Popen(['ffmpeg','-v','error','-i',f,*x,'-pix_fmt','yuvj420p','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=B)
sel='+'.join(f'between(n,{u},{v})' for u,v in G); b=le(base,'-vf',f"select='{sel}'",'-fps_mode','passthrough')
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuvj420p','-color_range','pc','-s',f'{W}x{H}','-r','30','-i','-','-i','final.wav','-vf','scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','veryfast','-b:v','7M','-maxrate','12M','-bufsize','16M','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-t',str(dur),'-movflags','+faststart',saida],stdin=subprocess.PIPE)
s=None
for n in range(N):
    q=b.stdout.read(B); assert len(q)==B,('acabou o base',n)
    if n in S: s,fim=le(f'seg3/{n:05d}.mp4'),S[n]
    if s:
        q=s.stdout.read(B); assert len(q)==B,('acabou o trecho',n)
        if n==fim: assert not s.stdout.read(1); s=None
    e.stdin.write(q)
e.stdin.close(); assert e.wait()==0; print('ok',N,'quadros')
