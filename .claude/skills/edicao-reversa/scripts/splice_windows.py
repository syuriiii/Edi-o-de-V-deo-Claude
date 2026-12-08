import sys,os
exec(open(os.path.expanduser("~/projetos/historia/sc/rb2.py")).read().split('if __name__=="__main__":')[0])
W=[(5505,5634),(8013,8148)]
src=sys.argv[1]; out=sys.argv[2]
rd=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=10**7)
wr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-i",src,"-map","0:v","-map","1:a","-c:a","copy","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
sz=1080*1920*3; i=0
while True:
    b=rd.stdout.read(sz)
    if len(b)<sz: break
    if any(a<=i<e for a,e in W): b=render(i).tobytes()
    wr.stdin.write(b); i+=1
wr.stdin.close(); wr.wait(); print("frames",i)
