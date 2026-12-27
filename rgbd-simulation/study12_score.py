from study12_policy import *
def summarize(split,method,pairs):
    known=[(y,p) for y,p in pairs if y>=0]
    unknown=[p for y,p in pairs if y<0]
    return dict(split=split,method=method,known=len(known),
        correct=sum(y==p for y,p in known),wrong=sum(p>=0 and p!=y for y,p in known),
        reject=sum(p<0 for y,p in known),unknown=len(unknown),
        false_accept=sum(p>=0 for p in unknown))
assert all(refs)
data={};raw=[]
for f in sorted((R/'input').glob('m*')):
    scores={}
    for d in range(3):
        path=R/'log'/f.name/str(d)
        a=json.loads((path/'result.json').read_text())
        assert a['frame']==f.name and a['destination']==d
        assert ('Relocalized!!' in (path/'orb.log').read_text(errors='replace'))==bool(a['matched'])
        scores[d]=a['inliers'] if a['matched'] else 0
        raw.append(a)
    data[f.name]=(int(f.name[1]),scores,width(f))
assert len(raw)==180
save('probes',raw)
dev=[(y,s) for f,(y,s,w) in data.items() if '_v0_' in f]
pos=min(s[y] for y,s in dev)
neg=max(v for y,s in dev for i,v in s.items() if i!=y)
cut=(pos+neg)/2
print('min positive, max negative, cutoff, references',pos,neg,cut,refs)
methods=['first','rank','count','margin','both','semantic']
rows=[];summary=[]
for split,part in [('changed','_v1_'),('fresh','_g')]:
    cases=[]
    for f,(y,s,w) in data.items():
        if part not in f:continue
        cases.append((f,y if y<3 else -1,s,w))
        if split=='changed':
            cases.append((f+'-removed',-1,{i:v for i,v in s.items() if i!=y},w))
    for m in methods:
        pairs=[]
        for f,y,s,w in cases:
            p=decide(s,w,m,cut)
            pairs.append((y,p))
            rows.append(dict(split=split,frame=f,label=y,method=m,pred=p,span=w,
                       **{f'M{i}':s.get(i) for i in range(3)}))
        summary.append(summarize(split,m,pairs))
save('decisions',rows)
sweep=[]
for t in range(50,326,5):
    pairs=[(y,decide(s,w,'count',t)) for _,y,s,w in cases]
    sweep.append(summarize('fresh',t,pairs))
save('sweep',sweep)
episodes=[]
for policy in ['one','retry','vote']:
    pairs=[]
    for i in range(6):
        for c in range(2):
            key=f'm{i}_g{c}'
            pred=[decide(s,w,'semantic',cut) for y,s,w in
                  [data[key+'_'+str(j)] for j in range(3)]]
            n=1
            if policy=='retry':
                while n<3 and pred[n-1]<0:n+=1
            p=pred[n-1]
            if policy=='vote':
                n=3
                p=next((d for d in range(3) if pred.count(d)>=2),-1)
            label=i if i<3 else -1
            pairs.append((label,p))
            episodes.append(dict(key=key,policy=policy,label=label,views=n,pred=p,
                                 v0=pred[0],v1=pred[1],v2=pred[2]))
    summary.append(summarize('episode',policy,pairs))
save('episodes',episodes);save('summary',summary)
