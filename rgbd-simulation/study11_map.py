from study10_core import *
root=Path(sys.argv[1])
out=root/'map'
out.mkdir(parents=True)
assert not root.is_absolute()
from study11_scene import build
truth=build(out,int(sys.argv[3]))
(out/'config.yaml').write_text(Path('study09.yaml').read_text()+f'\nSystem.SaveAtlasToFile: "{root}/atlas"\n')
os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
rclpy.init()
tracker=Tracker(out);bot=Navigator(out);log=[]
env=gazebo_environment(out)
with (out/'server.log').open('w') as fp:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=fp,stderr=fp)
    try:
        result=bot.navigate(tracker,None,log)
        result.update(truth=truth)
        (out/'result.json').write_text(json.dumps(result,indent=2))
        print(result)
    finally:
        bot.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'trajectory.csv',log,delimiter=',')
        np.savetxt(out/'truth.csv',bot.truth,delimiter=',')
        time.sleep(.7);tracker.close();bot.destroy_node()
rclpy.shutdown()
assert (root/'atlas.osa').stat().st_size>10000 and result['status']=='learned'
