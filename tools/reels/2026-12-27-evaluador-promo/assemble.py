import subprocess,os,sys,json
A=os.path.expanduser('~/reels/2026-12-22-icloud/src/IMG_6428_large.mov'); B=os.path.expanduser('~/reels/2026-12-20-efectos/raw.mp4')
P={
 "p1":[(A,294.35,309.98),(A,323.0,343.95),(A,357.0,376.6)],
 "p2":[(A,386.65,390.65),(A,404.3,417.62),(A,436.5,453.25),(A,469.5,478.9),(A,539.2,545.3),(A,553.05,559.5)],
 "p3":[(A,501.6,538.95),(A,642.7,666.0)],
 "p4":[(A,946.63,951.35),(B,130.45,154.95),(A,755.25,770.75)],
}
for name,spans in [(k,v) for k,v in P.items() if k in __import__("sys").argv[1:] or len(__import__("sys").argv)==1]:
    os.makedirs(name,exist_ok=True); parts=[]
    for j,(src,a,b) in enumerate(spans):
        o=f"{name}/part{j}.mp4"; d=b-a
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",f"{d:.3f}","-i",src,"-vf","scale=1080:1920,setsar=1,fps=30",
          "-af",f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03",
          "-c:v","libx264","-preset","veryfast","-crf","16","-g","30","-c:a","aac","-b:a","256k","-ac","2",o],check=True)
        parts.append(os.path.basename(o))
    open(f"{name}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{name}/list.txt","-c","copy",f"{name}/raw.mp4"],check=True)
    print(name, subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{name}/raw.mp4"],capture_output=True,text=True).stdout.strip())
