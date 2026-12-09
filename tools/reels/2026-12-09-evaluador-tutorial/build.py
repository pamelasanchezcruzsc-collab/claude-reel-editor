import json,subprocess,os,wave,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SP={1:[(0.55,24.2)],
 2:[(6.5,39.9),(48.6,53.8),(58.35,64.4),(66.3,77.7)],
 3:[(11.2,23.0),(38.25,44.6),(68.5,111.9),(147.7,160.6),(185.75,192.6)],
 4:[(34.4,50.4),(58.7,67.6),(77.5,89.1),(98.0,106.9),(109.55,126.4)],
 5:[(2.8,13.0),(16.3,49.3),(95.6,103.0),(105.4,112.4),(122.0,135.3),(140.2,144.5),(152.1,175.3),(178.6,190.3)],
 6:[(14.2,22.3),(24.7,32.1),(42.5,49.9),(55.5,64.0)],
 7:[(3.9,23.3)]}
LU={1:-15.8,2:-20.1,3:-21.8,4:-20.3,5:-21.2,6:-19.3,7:-20.6}
def lv(b):
    w=wave.open(f'asr/b{b}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    h=int(sr*0.05);n=len(x)//h;return 20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
def refine_end(L,e,nxt):
    i=int(e/0.05);lim=min(int((e+0.6)/0.05),len(L)-1,int((nxt-0.05)/0.05) if nxt else 10**9)
    last=i
    for k in range(i,lim+1):
        if L[k]>-40: last=k
    return round((last+1)*0.05+0.15,3)
os.makedirs('parts',exist_ok=True);files=[];log=[]
VF={1:"scale=1920:1080,setsar=1,fps=30",**{b:"scale=-2:1080,pad=1920:1080:(ow-iw)/2:0:black,setsar=1,fps=30" for b in range(2,8)}}
for b in range(1,8):
    s=f"parts/sep{b}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-t","2","-i",f"sep/s{b}.png","-f","lavfi","-t","2","-i","anullsrc=r=48000:cl=stereo",
      "-vf","scale=1920:1080,setsar=1,fps=30,format=yuv420p","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-shortest",s],check=True)
    files.append(s);L=lv(b);g=-16-LU[b]
    for j,(a,e) in enumerate(SP[b]):
        nxt=SP[b][j+1][0] if j+1<len(SP[b]) else None
        e2=refine_end(L,e,nxt);d=e2-a;o=f"parts/b{b}_{j:02d}.mp4"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",f"{d:.3f}","-i",f"src/b{b}.mov","-vf",VF[b]+",format=yuv420p",
          "-af",f"volume={g:.1f}dB,alimiter=limit=0.95,afade=t=in:d=0.015,afade=t=out:st={d-0.02:.3f}:d=0.02,aresample=48000",
          "-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",o],check=True)
        files.append(o);log.append((b,a,e2,round(d,2)))
open("parts/list.txt","w").write("".join(f"file '{os.path.basename(f)}'\n" for f in files))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","parts/list.txt","-c","copy","-movflags","+faststart","final.mp4"],check=True)
json.dump(log,open("cuts.json","w"),indent=0)
for l in log: print(l)
