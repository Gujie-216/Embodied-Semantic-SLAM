from study17_sim import *
from study17_geo import align
for i in range(3):
    out=R/'ref'/f'm{i}';mem={}
    pts=np.load(out/'cloud.npy')
    for s in [1,-1]:
        f=out/str(s)
        h=json.loads((f/'frame.json').read_text())['heading']
        p=landmark(cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'),s)
        pose,ratio=align(np.load(f/'scan.npy'),pts,i,[5.1,0,h],search=False)
        mem[str(s)]=(pose[:2]+rot(pose[2])@p).tolist()
        print(i,s,pose,ratio,mem[str(s)])
    (out/'memory.json').write_text(json.dumps(mem))
