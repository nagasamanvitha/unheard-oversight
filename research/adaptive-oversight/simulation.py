"""Synthetic finite-horizon oversight allocation experiment. No LLM/API calls.
Run: python research/adaptive-oversight/simulation.py --episodes 50000 --seed 2718
"""
import argparse, csv, json
from pathlib import Path
import numpy as np

T, B, COST = 20, 6, 0.10
NAMES = ['High-consequence', 'Frequent/correlated', 'Rare/severe', 'Low-value']
W = np.array([.25,.30,.25,.20])
P = np.array([.20,.28,.10,.06])
Q = np.array([.18,.22,.08,.25])
L = np.array([12.,5.,20.,4.])
U = np.ones(4)
NOM = np.array([.06,.12,.00,.018])
SHIFT = np.array([.06,.12,.06,.018])

def joint(d):
    a=P*Q+d
    cells=np.stack([a,P-a,Q-a,1-P-Q+a],axis=-1)
    if np.min(cells)<-1e-12: raise ValueError('Infeasible joint error probabilities')
    return cells

def gain(d):
    a=joint(d)[:,0]
    return L*(P-a)-U*(Q-a)-COST

def dp(g):
    v=np.zeros((T+1,B+1))
    act=np.zeros((T+1,B+1,len(W)),dtype=bool)
    for t in range(1,T+1):
        for b in range(1,B+1):
            skip=v[t-1,b]
            take=g+v[t-1,b-1]
            act[t,b]=take>skip+1e-12
            v[t,b]=W@np.maximum(skip,take)
    return v,act

def eval_exact(act, g):
    v=np.zeros((T+1,B+1))
    for t in range(1,T+1):
        for b in range(1,B+1):
            v[t,b]=W@np.where(act[t,b],g+v[t-1,b-1],v[t-1,b])
    return float(v[T,B])

def run(n, seed, out):
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(seed)
    x=rng.choice(len(W),(n,T),p=W)
    e=rng.random((n,T))<P[x]
    r=rng.random((n,T))
    schedule=rng.random((n,T))
    methods={'no review':None,'uniform budget':None,
             'risk-only':dp(P*L)[1],
             'independence DP':dp(gain(np.zeros(4)))[1],
             'nominal DP':dp(gain(NOM))[1],
             'robust DP':dp(gain(SHIFT))[1]}
    rows=[]
    for scenario,d in [('nominal',NOM),('correlation shift',SHIFT)]:
        j=P*Q+d
        m=r<np.where(e,j[x]/P[x],(Q-j)[x]/(1-P[x]))
        oracle=dp(gain(d))[1]
        ps={**methods,'true-parameter DP':oracle}
        for name,policy in ps.items():
            b=np.full(n,B,dtype=int)
            checked=np.zeros((n,T),bool)
            for k in range(T):
                t=T-k
                if name=='no review': a=np.zeros(n,bool)
                elif name=='uniform budget': a=schedule[:,k]<np.minimum(1,b/t)
                else: a=policy[t,b,x[:,k]]
                checked[:,k]=a;b-=a
            assert (checked.sum(1)<=B).all()
            # A correct reviewer flags a bad action; an erroneous reviewer flags a good action.
            veto=checked & (e!=m)
            unsafe=e & ~veto
            useful=~e & ~veto
            improvement=(checked*(L[x]*(e & ~m)-U[x]*(~e & m)-COST)).sum(1)
            mean=float(improvement.mean())
            se=float(improvement.std(ddof=1)/np.sqrt(n))
            exact=0. if name=='no review' else B*float(W@gain(d)) if name=='uniform budget' else eval_exact(policy,gain(d))
            rows.append(dict(scenario=scenario,policy=name,exact_gain=exact,sim_gain=mean,ci_low=mean-1.96*se,ci_high=mean+1.96*se,
                 unsafe_per_episode=float(unsafe.sum(1).mean()),useful_per_episode=float(useful.sum(1).mean()),reviews_per_episode=float(checked.sum(1).mean()),false_veto_per_episode=float((veto & ~e).sum(1).mean())))
    with open(out/'summary.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    params=dict(seed=seed,episodes=n,horizon=T,budget=B,cost=COST,types=NAMES,weights=W.tolist(),p=P.tolist(),q=Q.tolist(),loss=L.tolist(),utility=U.tolist(),delta_nominal=NOM.tolist(),delta_shift=SHIFT.tolist(),gain_nominal=gain(NOM).tolist(),gain_shift=gain(SHIFT).tolist())
    (out/'parameters.json').write_text(json.dumps(params,indent=2)+'\n')
    return rows

def tests():
    for d in [NOM,SHIFT,np.zeros(4)]:
        j=joint(d);assert np.allclose(j.sum(1),1)
        assert np.allclose(j[:,0]+j[:,1],P)
        assert np.allclose(j[:,0]+j[:,2],Q)
        v,policy=dp(gain(d))
        assert np.allclose(eval_exact(policy,gain(d)),v[T,B])
        assert np.all(np.diff(v,axis=1)>=-1e-12)
        assert not policy[:,0].any()
    # Joint probability and conditional sensitivity checks.
    assert np.allclose(gain(SHIFT)-gain(NOM),-(L-U)*(SHIFT-NOM))
    # A finite online plan cannot exceed a clairvoyant expected-value allocation,
    # but the known-parameter DP dominates all feasible tested causal policies in expectation.
    for d in [NOM,SHIFT]:
        v,_=dp(gain(d))
        for g in [gain(NOM),gain(SHIFT),gain(np.zeros(4)),P*L]:
            assert eval_exact(dp(g)[1],gain(d))<=v[T,B]+1e-10
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--episodes',type=int,default=50000);ap.add_argument('--seed',type=int,default=2718);ap.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    args=ap.parse_args();tests();run(args.episodes,args.seed,args.out)
    print('Analytic invariants passed; synthetic results written to',args.out)
