import cv2,numpy as np,sys
R=[[cv2.imdecode(np.fromfile(f'v/{i}/folha.jpg',np.uint8),1) for i in g.split('+')] for g in sys.argv[1:]]
L=[np.hstack([cv2.copyMakeBorder(x,0,max(0,max(z.shape[0] for z in r)-x.shape[0]),0,8,0) for x in r]) for r in R]; W=max(x.shape[1] for x in L); cv2.imencode('.jpg',np.vstack([cv2.copyMakeBorder(x,0,6,0,W-x.shape[1],0) for x in L]))[1].tofile('folha.jpg')
