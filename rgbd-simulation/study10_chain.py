"""One new process per revisit, with a transactionally linked observation history."""
import os
os.environ['STUDY09_V2']='1'
from study10_core import *
import xml.etree.ElementTree as ET
from study08_world import box
steps=['same','hidden','move','hold','covered','absent','return']
starts=[(.55,.06,.025),(1.35,-.08,-.04),(2.2,.12,.05),
        (3.95,-.1,.04),(4.65,.15,-.06),(5.3,-.14,.06)]

def setup(out,idx,k):
    variant=steps[k]
    truth=scene(out,1,'learn')
    tree=ET.parse(out/'scene.world')
    w=tree.find('world')
    def model(n):return w.find(f"model[@name='{n}']")
    x,y,a=starts[(idx+k)%len(starts)]
    model('car').find('pose').text=f'{x} {y} .201 0 0 {a}'
    ty=.26 if 2<=k<=5 else -.12
    model('red0').find('pose').text=f'9.92 {ty} .5 0 0 0'
    if variant=='absent':w.remove(model('red0'))
    if variant in ('hidden','covered'):
        w.append(ET.fromstring(box('screen',8.4,ty*.55,.57,'.05 .66 1.14','.01 .06 .95')))
    tree.write(out/'scene.world')
    return dict(x=9.92,y=ty,start=[x,y,a],condition=variant)

def run(root,idx,k):
    folder=root/f'chain{idx}'
    out=folder/f'{k+1}_{steps[k]}'
    out.mkdir(parents=True)
    db=folder/'history.sqlite'
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS history(seq INTEGER PRIMARY KEY,id TEXT,x REAL,y REAL,state TEXT)')
        if k==0:
            p=json.loads((root/'map/result.json').read_text())['point']
            con.execute("INSERT INTO history VALUES(0,'red_box_01',?,?,'learned')",p)
        prev=con.execute('SELECT seq,x,y FROM history ORDER BY seq DESC LIMIT 1').fetchone()
        assert prev[0]==k
    con.close()
    prior=np.array(prev[1:])
    truth=setup(out,idx,k)
    (out/'restore').touch()
    (out/'config.yaml').write_text(Path('study09.yaml').read_text()+f'\nSystem.LoadAtlasFromFile: "{root}/atlas"\n')
    tr=Tracker(out);bot=Navigator(out);log=[]
    env=gazebo_environment(out)
    with (out/'server.log').open('w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=fp,stderr=fp)
        try:
            try:result=bot.navigate(tr,prior,log)
            except RuntimeError as exc:
                if tr.proc.poll() is None and 'orb.log' not in str(exc):raise
                result=dict(status='tracking_failure',point=None,reason=str(exc))
        finally:
            bot.send();sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=5)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            np.savetxt(out/'trajectory.csv',log,delimiter=',')
            np.savetxt(out/'truth.csv',bot.truth,delimiter=',')
            tr.close();bot.destroy_node()
    result.update(truth=truth,prior=prior.tolist(),seq=k+1,chain=idx)
    new=result.get('point') or prior.tolist()
    with sqlite3.connect(db) as con:
        con.execute("INSERT INTO history VALUES(?,'red_box_01',?,?,?)",(k+1,*new,result['status']))
    con.close()
    (out/'result.json').write_text(json.dumps(result,indent=2))
    print(idx,k,truth,result['status'],new,len(log),flush=True)
if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    run(Path(sys.argv[1]),int(sys.argv[3]),int(sys.argv[4]))
    rclpy.shutdown()
