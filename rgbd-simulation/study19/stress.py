from evaluate import save,load,Path,np
# Synthetic revisit streams sampled from measured target positions.
trials=[]
for seed in range(30):
    rng=np.random.default_rng(1900+seed)
    pool=[[],[]]
    for d in sorted(Path('data').glob(f'm{seed%3}r*/1')):
        pool[int(d.parent.name[-1])%2].append(load(d,'online')['obj'])
    frames=[];state=0
    for visit in range(60):
        if rng.random()<.35:state=1-state
        burst=rng.choice([0,1,2,3],p=[.65,.15,.13,.07])
        for j in range(6):
            true=np.array([8.125,[-.0+.28,-.34][state]])
            pos=np.array(pool[state][rng.integers(2)])+rng.normal(0,.012,2)
            if j<burst:pos+=np.array([0,.42])
            # Separate noisy range cue, with misses and false alarms.
            corroborated=np.linalg.norm(pos-true+rng.normal(0,.11,2))<.22
            frames.append((true,pos,corroborated))
    for mode in ['1','2','3','adaptive']:
        value=np.array([8.125,.28]);n=wrong=bad=updates=0
        for truth,x,support in frames:
            if np.linalg.norm(value-x)<.12:n=0
            else:
                n=n+1 if n and np.linalg.norm(last-x)<.10 else 1
                last=x
                k=(2 if support else 3) if mode=='adaptive' else int(mode)
                if n>=k:
                    value=x;n=0;updates+=1
                    bad+=int(np.linalg.norm(value-truth)>.12)
            wrong+=int(np.linalg.norm(value-truth)>.12)
        trials.append(dict(seed=seed,mode=mode,good=1-wrong/len(frames),
                           bad=bad,writes=updates))
save('long',trials)
for m in ['1','2','3','adaptive']:
    a=[v for v in trials if v['mode']==m]
    print(m,np.mean([v['good'] for v in a]),np.std([v['good'] for v in a],ddof=1),
          np.mean([v['bad'] for v in a]))
