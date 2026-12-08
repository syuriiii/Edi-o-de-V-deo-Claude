import sys,os; sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"rebuild_cards.py")).read().split('if __name__=="__main__":')[0])
fr=[int(x) for x in os.environ["FR"].split(",")]
ims=[]
for i in fr:
    o=render(i); E=next(ed_frames(i,1))
    ims.append(np.hstack([cv2.resize(E,(360,640)),cv2.resize(o,(360,640))]))
    cv2.putText(ims[-1],str(i),(5,30),0,1,(0,0,255),2)
n=len(ims); cols=4; rows=(n+cols-1)//cols
while len(ims)<rows*cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(os.environ.get("OUT","t/test.jpg"),np.vstack([np.hstack(ims[r*cols:(r+1)*cols]) for r in range(rows)]))
