# folha quadro a quadro de cada passagem: python3 costuras.py video.mp4 folha.jpg 52.6 56.7 75.4 ...  (12 quadros por passagem, 0,4 s antes e depois)
# Procure: quadro preto ou chapado, clarao, motion que surge pronto, tamanho que pula. Qualquer um desses e travamento.
import sys,cv2,numpy as np
v=cv2.VideoCapture(sys.argv[1]); L=[]; ruim=[]
for t in map(float,sys.argv[3:]):
    l=[]; f0=max(0,int(round(t*30))-12); v.set(cv2.CAP_PROP_POS_FRAMES,f0)
    for k in range(24):
        ok,q=v.read()
        if not ok: break
        if cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).std()<4: ruim.append(round((f0+k)/30,2))
        if k%2==0: m=cv2.resize(q,(320,180),interpolation=cv2.INTER_AREA); cv2.putText(m,f'{(f0+k)/30:.2f}',(4,14),0,.45,(0,255,255),1); l.append(m)
    L.append(np.hstack(l+[np.zeros((180,320,3),np.uint8)]*(12-len(l))))
cv2.imwrite(sys.argv[2],np.vstack(L)); print('quadros chapados:',ruim or 'nenhum')
