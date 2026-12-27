"""Search, align, navigate, verify. One fresh process per paired condition."""
import os
os.environ['STUDY09_V2']='1'
if os.getenv('S11_ALIGN')=='1':
    from study11_aligned import *
else:
    from study10_core import *
from study11_scene import build

def plan(index):
    rng=np.random.default_rng(1101)
    events=np.roll(rng.permutation(['same','move','hidden','absent']),index)
    order=np.random.default_rng(1120+index).permutation(4)
    return [(int([0,45,90,180][k]),str(events[k])) for k in order]

def open_tracker(folder,root):
    folder.mkdir(exist_ok=True)
    (folder/'restore').touch()
    (folder/'config.yaml').write_text(Path('study09.yaml').read_text()+f'\nSystem.LoadAtlasFromFile: "{root}/atlas"\n')
    return Tracker(folder)

def trial(root,index,changed,slot):
    root=root/f'm{index}'
    yaw,event=plan(index)[slot]
    out=root/f'v{changed}_{yaw}'
    out.mkdir()
    info=build(out,index,event,yaw,changed)
    prior=np.array(json.loads((root/'map/result.json').read_text())['point'])
    node=Navigator(out);node.smooth=True
    attempts=[];log=[];answer=dict(status='no_match',point=None)
    with (out/'server.log').open('w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
        try:
            node.wait(lambda:node.enc and node.frame and node.pub.get_subscription_count())
            start=node.enc[-1][0]
            # Up to four fixed clockwise steps. No ground truth or angle labels used.
            for i in range(5):
                if i:node.move(turn=-np.pi/3)
                f=out/f'try{i}'
                tr=open_tracker(f,root)
                try:
                    node.pause(.7)
                    t,rgb,z=node.frame
                    cv2.imwrite(str(f/'view.png'),rgb)
                    try:p=tr.track(t,rgb,z).tolist()
                    except (RuntimeError,TimeoutError):p=None
                finally:tr.close()
                found=bool(p and p[0]==2 and 'Relocalized!!' in (f/'orb.log').read_text())
                attempts.append(dict(i=i,time=t,pose=p,found=found,exit=tr.proc.returncode))
                if not found:continue
                if abs(p[3])>.025:node.move(turn=-p[3])
                # Reacquire after a blind wheel turn; a new session avoids a time jump.
                tr=open_tracker(out,root)
                try:
                    node.pause(.7)
                    try:answer=node.navigate(tr,prior,log)
                    except (RuntimeError,TimeoutError) as e:
                        answer=dict(status='nav_failed',point=None,reason=str(e))
                finally:tr.close()
                break
            node.send();node.pause(.25)
            answer.update(info=info,attempts=attempts,prior=prior.tolist(),slot=slot,
                          total=node.enc[-1][0]-start)
            (out/'result.json').write_text(json.dumps(answer,indent=2))
            print(out,event,len(attempts),answer['status'],answer['point'],flush=True)
        finally:
            node.send();sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=5)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            np.savetxt(out/'truth.csv',node.truth,delimiter=',')
            np.savetxt(out/'encoder.csv',node.enc,delimiter=',')
            np.savetxt(out/'trajectory.csv',log,delimiter=',')
            node.destroy_node()
if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    trial(Path(sys.argv[1]),*map(int,sys.argv[3:6]))
    rclpy.shutdown()
