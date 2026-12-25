# st.sh nome colunas f1,f2,...  (esc .5)
cd ${P:?defina P=pasta do projeto}/rt; rm -rf /tmp/st; ESC=${ESC:-.5} timeout 100 node render.mjs stills $3 /tmp/st 2>&1 | grep -iE "error|cannot|undefined" | head -5
python3 -I - $1 $2 <<'P'
import sys,glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob('/tmp/st/*.jpg')); c=int(sys.argv[2]); W=1920//c; H=W*9//16
o=Image.new('RGB',(W*c,(H+4)*-(-len(fs)//c)))
for i,f in enumerate(fs):
    a=Image.open(f).resize((W-4,H)); d=ImageDraw.Draw(a); d.text((4,2),f[-9:-4],fill='yellow',stroke_width=2,stroke_fill='black'); o.paste(a,(i%c*W,i//c*(H+4)))
o.save(f'/tmp/{sys.argv[1]}.jpg',quality=88)
P
