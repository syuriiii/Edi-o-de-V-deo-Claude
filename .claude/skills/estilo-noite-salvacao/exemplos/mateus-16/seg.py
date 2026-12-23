import cv2,sys
a=cv2.imread(sys.argv[1]);n=int(sys.argv[2])
for j in range(a.shape[0]//640):
  for i in range(n):
    x,y=i*480,j*640; f=480/1080
    cv2.rectangle(a,(x+int(80*f),y+int(110*f)),(x+int(1000*f),y+int(1330*f)),(80,80,255),1)
cv2.imwrite(sys.argv[1],a)
