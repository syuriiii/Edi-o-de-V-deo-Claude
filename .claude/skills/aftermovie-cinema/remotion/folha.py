import sys,cv2,glob,numpy as np
l=sorted(glob.glob('st/*.png'),key=lambda f:int(f[3:-4])); o=[]
for f in l: q=cv2.resize(cv2.imread(f),(640,360),interpolation=cv2.INTER_AREA); cv2.putText(q,f'{int(f[3:-4])/30:.1f}',(6,24),0,.7,(0,255,255),2); o.append(q)
n=3; o+=[o[0]*0]*(-len(o)%n); cv2.imwrite('../sheets/st.jpg',np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
