import numpy as np,shutil
from PIL import Image
from scipy.ndimage import label
S='/tmp/'
def orig(q):return np.array(Image.open(f'../fala_mao/y3_{q:04d}.webp').convert('RGBA'))
def borda(q):
    A=orig(q)[...,3]>60;l,n=label(A);t=np.bincount(l.ravel());t[0]=0;A=l==t.argmax()
    return np.array([np.where(r)[0].max() if r.any() else -1 for r in A])
for q in range(386,400):shutil.copy(f'../fala_mao/y3_{q:04d}.webp',f'public/fala/y3/{q:04d}.webp')
a,z=borda(387),borda(398);W=Image.new('RGB',(2400,900),'#3355aa')
for i,q in enumerate(range(388,398)):
    im=orig(q);k=(q-387)/11
    for y in range(460,720):im[y,int(a[y]+(z[y]-a[y])*k)+8:,3]=0
    im[:460,905:,3]=0
    Image.fromarray(im).save(f'public/fala/y3/{q:04d}.webp',quality=92);o=Image.fromarray(im).resize((480,270));W.paste(o,(i%5*480,i//5*300),o)
W.save(S+'m.png')
