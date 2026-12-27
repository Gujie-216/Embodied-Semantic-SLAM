"""Bounded, in-place search in an empty launch area. Truth is used after stopping."""
from study10_angles import *

def search(root,angle):
    out=root/'search'/str(angle)
    out.mkdir(parents=True)
    scene(out,1,'learn')
    tree=ET.parse(out/'scene.world')
    tree.find(".//model[@name='car']/pose").text=f'1.35 -.08 .201 0 0 {np.radians(angle)}'
    tree.write(out/'scene.world')
    node=Navigator(out);node.smooth=True
    rows=[]
    with (out/'server.log').open('w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
        try:
            node.wait(lambda:node.enc and node.frame and node.truth and node.pub.get_subscription_count())
            start=node.enc[-1][0]
            for i in range(7):
                if i:node.move(turn=-np.pi/6)
                folder=out/f'try{i}'
                folder.mkdir()
                (folder/'restore').touch()
                (folder/'config.yaml').write_text(Path('study09.yaml').read_text()+f'\nSystem.LoadAtlasFromFile: "{root}/atlas"\n')
                tracker=Tracker(folder)
                try:
                    node.pause(.65)
                    t,rgb,z=node.frame
                    cv2.imwrite(str(folder/'view.png'),rgb)
                    np.save(folder/'depth.npy',z)
                    try:p=tracker.track(t,rgb,z).tolist()
                    except (RuntimeError,TimeoutError):p=None
                finally:tracker.close()
                row=dict(attempt=i,t=t-start,estimate=p,truth=node.truth[-1][1:],exit_code=tracker.proc.returncode)
                rows.append(row)
                (out/'search.json').write_text(json.dumps(rows,indent=2))
                print(angle,row,flush=True)
                if p and p[0]==2 and 'Relocalized!!' in (folder/'orb.log').read_text():break
        finally:
            node.send();sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=5)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            np.savetxt(out/'truth.csv',node.truth,delimiter=',')
            np.savetxt(out/'encoder.csv',node.enc,delimiter=',')
            node.destroy_node()
if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    search(Path(sys.argv[1]),int(sys.argv[3]))
    rclpy.shutdown()
