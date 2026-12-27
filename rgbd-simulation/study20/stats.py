from common import *
from scipy.stats import binomtest
def records(n):return list(csv.DictReader(open(D/(n+'.csv'))))
def avg(a,k):return np.mean([float(x[k]) for x in a])
def total(a,k):return sum(int(x[k]) for x in a)
for g in ['data','extra']:
    s=[x for x in records('sessions') if x['group']==g and x['k']!='0']
    active=[x for x in s if int(x['active'])]
    print(g,'motion',len(active),avg(active,'travel'),avg(active,'closure'))
    for k in ['1','2']:
        part=[x for x in s if x['k']==k]
        print(k,total(part,'joint'),avg(part,'obj'),avg(part,'votes'))
    if g=='data':
        print('replay',sum(float(x['split_error'])<.12 for x in s),avg(s,'split_error'))
        wins=sum(all(float(x['split_error'])<.12 for x in s if x['run']==r)
                 and any(not int(x['joint']) for x in s if x['run']==r)
                 for r in set(x['run'] for x in s))
        print('wins',wins)
a=records('long')
for k in ['accept','bad','ok']:print(k,total(a,k))
rates=[sum(int(r['accept'])-int(r['bad']) for r in a if int(r['seed'])==j)/20
       for j in range(30)]
print('mean,sd',np.mean(rates),np.std(rates,ddof=1))
