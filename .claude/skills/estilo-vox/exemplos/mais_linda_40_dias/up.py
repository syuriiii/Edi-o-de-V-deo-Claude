import torch,torch.nn as nn,cv2,numpy as np,os,sys
class N(nn.Module):
    def __init__(s,nf=64,nc=32):
        super().__init__();b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,48,3,1,1)];s.body=nn.ModuleList(b);s.u=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.u(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
m=N();m.load_state_dict(torch.load(os.path.expanduser('~/.cache/vox/realesr.pth'),weights_only=True,map_location='cpu')['params']);m.eval()
def up(a):
    x=torch.from_numpy(a[...,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.no_grad():y=m(x)[0].clamp(0,1).permute(1,2,0).numpy()
    return (y[...,::-1]*255).astype('uint8')
if __name__=='__main__':
    a=cv2.imread('web/yt_dBn3qmBfIZU.jpg')[150:560,835:1155];cv2.imwrite('img/clube.png',up(a))
    a=cv2.imread('img/arte.jpg')[540:1560,0:1000];b=cv2.resize(up(a),(1600,1632),interpolation=cv2.INTER_AREA);cv2.imwrite('img/mao2.png',b)
