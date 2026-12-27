import subprocess,numpy as np
# azul da camisa da boneca no lugar dela, em todos os quadros
p=subprocess.Popen(['ffmpeg','-v','error','-i','Retrospectiva_FJU_2026_LIBRAS_v2.mp4','-vf','crop=120:120:150:830,scale=24:24','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
n=0;F=[]
while True:
    b=p.stdout.read(1728)
    if len(b)<1728:break
    a=np.frombuffer(b,np.uint8).reshape(-1,3).astype(int);s=((a[:,2]>150)&(a[:,2]>a[:,0]+70)&(a[:,2]>a[:,1]+50)).mean()
    if s<.25:F.append((n,round(s,2)))
    n+=1
print(n,'sem boneca:',len(F),F[:20])
