"""Frozen evaluation matrix. Test starts 0..23, pilot 24 excluded."""
import random,sys
groups={'clean':['legacy','dual'],'common':['legacy','front','dual'],
        'beam':['front','dual'],'occluded':['once','dual'],
        'split':['dual'],'noisy':['dual'],'outage':['dual'],
        'pair':['dual'],'all':['dual'],'door':['dual'],'posts':['dual'],'skew':['dual']}
def starts(c):return range(12 if c in ['door','posts','skew'] else 24)
def matrix():
    return [(i,c,p) for c,policies in groups.items() for p in policies for i in starts(c)]
def order():
    rows=matrix()
    random.Random(33001).shuffle(rows)
    return rows
if __name__=='__main__':
    j,n=map(int,sys.argv[1:3])
    for trial in order()[j::n]:print(*trial)
