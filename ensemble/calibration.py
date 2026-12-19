"""Exploratory sensitivity to a small number of labelled LiPS configurations."""
import csv,itertools,math
import numpy as np
from hybrid import W
rng=np.random.default_rng(2718)
def weight(moments):
    a,b,c=moments.T
    return np.clip((b-c)/(a+b-2*c),0,1)
def error(moments,w):
    a,b,c=moments.T
    return a*w*w+b*(1-w)**2+2*c*w*(1-w)
def splits(x,k):
    n=len(x)
    if math.comb(n,k)<=100000:
        idx=np.array(list(itertools.combinations(range(n),k)))
    else:
        idx=rng.random((20000,n)).argsort(axis=1)[:,:k]
    train=x[idx].sum(1)
    test=(x.sum(0)-train)/(n-k)
    return train/k,test
rows=list(csv.DictReader(open('transfer_frames.csv')))
def data(group):
    r=[i for i in rows if i['scope']=='Li' and i['group']==group]
    x=np.array([[float(i['mpa'])**2,float(i['dp'])**2,float(i['cross'])] for i in r])
    assert np.allclose(np.sqrt(error(x,W)),[float(i['mix']) for i in r])
    return x,np.array([int(i['count']) for i in r])
def result(label,train,test):
    w=weight(train)
    calibrated=error(test,w)
    single=error(test,(train[:,0]<train[:,1]).astype(float))
    measures=[test[:,0],test[:,1],error(test,W),single,calibrated]
    return [label,len(w),*np.percentile(w,[10,50,90]),*np.sqrt(np.mean(measures,axis=1)),np.mean(calibrated<test[:,0])]
a,n=data('Li3PS4')
b,_=data('Li48P16S63')
out=[]
for group,x in [('Li3PS4',a),('Li48P16S63',b)]:
    for k in [1,5,10]:
        out.append(result(f'{group}_{k}',*splits(x,k)))
for name,train,test in [('small_to_large',a[n==6],a[n==12]),('crystal_to_defect',a,b),('defect_to_crystal',b,a)]:
    out.append(result(name,train.mean(0,keepdims=True),test.mean(0,keepdims=True)))
with open('calibration.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('split trials mpa_p10 mpa_median mpa_p90 mpa dp frozen selected calibrated fraction_beating_mpa'.split())
    w.writerows(out)
