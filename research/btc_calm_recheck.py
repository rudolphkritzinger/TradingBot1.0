"""Second opinion on the calm-market finding, sharing no code with btc_certainty_dial.py.

Takes the saved backtest trades (overnight fee included) and rebuilds the calm label from the raw 1-minute file.
Usage, from the repo root: python research/btc_calm_recheck.py /folder/BTCUSDm_M1_201802091000_202612151232.csv
"""
import json
import sys

import numpy as np
import pandas as pd

d=pd.read_csv(sys.argv[1],sep='\t',usecols=[0,1,3,4,5]); d.columns=['d','t','h','l','c']
d=d[d.d<'2026.01.01']; hh=d.t.str[:2].astype(int)//4
g=d.groupby([d.d,hh],sort=True).agg(h=('h','max'),l=('l','min'),c=('c','last')); 
ts=[pd.Timestamp(a.replace('.','-'))+pd.Timedelta(hours=4*b) for a,b in g.index]
H,Lo,C=g.h.values,g.l.values,g.c.values
tr=np.array([(max(H[i],C[i-1] if i else C[i])-min(Lo[i],C[i-1] if i else C[i]))/C[i] for i in range(len(C))])
W=np.array([tr[i-83:i+1].mean() if i>=83 else np.nan for i in range(len(C))])
pos={t:i for i,t in enumerate(ts)}
run=json.load(open('results/runs/2026-12-15_BTC_TRENDH4_v1b.json'))
v=[x for x in run['variations'] if x['id']=='n20_k4_sma200'][0]['trades']
print(v[0])
R,Q,Y,S=[],[],[],[]
for t in v:
    i=pos[pd.Timestamp(t[0])+pd.Timedelta(minutes=t[2])]-1
    p=W[max(0,i-2189):i+1]; p=p[~np.isnan(p)]
    if len(p)<360: continue
    R.append(t[3]);Q.append((p<=W[i]).mean());Y.append(int(t[0][:4]));S.append(t[1])
R,Q,Y,S=map(np.array,(R,Q,Y,S))
for n,m in (('calm third',Q<=1/3),('mid',(Q>1/3)&(Q<=2/3)),('wild third',Q>2/3),('calm tenth',Q<=.1)):
    x=np.sort(R[m]); print(n,len(x),'avg',x.mean().round(3),'no best5',x[:-5].mean().round(3),'win',(x>0).mean().round(3),'long',R[m&(S>0)].mean().round(2),'short',R[m&(S<0)].mean().round(2),{y:(int((m&(Y==y)).sum()),R[m&(Y==y)].mean().round(2)) for y in range(2018,2026)})
