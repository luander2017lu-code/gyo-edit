# uso: pisca.py <video.mp4> (60 q/s). Sem saída = nenhuma piscada.
# acha piscadas: quadro(s) que diferem dos vizinhos enquanto os vizinhos se parecem entre si
import subprocess,sys,numpy as np
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","scale=54:96","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout,np.uint8).reshape(-1,96,54).astype(np.float32)
d=lambda i,j:np.sort(np.abs(a[i]-a[j]).ravel())[-260:].mean()
for i in range(1,len(a)-4):
    for k in (1,2,3):
        v=d(i-1,i+k);x=min(d(i-1,i),d(i+k-1,i+k))
        if x>9 and x>2.2*v: print(f"{i/60:.3f}s {k}q pico {x:.0f} vizinhos {v:.0f}")
