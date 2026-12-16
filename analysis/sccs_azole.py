# -*- coding: utf-8 -*-
"""SCCS: 唑类抗真菌(氟康唑/伏立康唑/伊曲康唑/酮康唑/泊沙康唑/艾沙康唑) 服药期 vs 停药期 肝毒性率"""
import pandas as pd, numpy as np, os, warnings
from scipy.optimize import minimize_scalar
warnings.filterwarnings('ignore')

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")

def rd(fn, cols=None):
    return pd.read_csv(os.path.join(RAW, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)

print("读数据...")
med = rd('用药.csv', ['patient_SN','药品名称','给药开始时间','给药停止时间'])
med['nm']=med['药品名称'].fillna(''); med['st']=pd.to_datetime(med['给药开始时间'],errors='coerce')
med['sp']=pd.to_datetime(med['给药停止时间'],errors='coerce')

lab = rd('检验.csv', ['patient_SN','检验时间','丙氨酸氨基转移酶(ALT)-静脉血','丙氨酸氨基转移酶(ALT)-静脉血.1'])
lab['t']=pd.to_datetime(lab['检验时间'],errors='coerce')
lab['ALT']=pd.to_numeric(lab['丙氨酸氨基转移酶(ALT)-静脉血'],errors='coerce').fillna(pd.to_numeric(lab['丙氨酸氨基转移酶(ALT)-静脉血.1'],errors='coerce'))
lab=lab.dropna(subset=['t','ALT'])

AZOLES = ['氟康唑','伏立康唑','伊曲康唑','酮康唑','泊沙康唑','艾沙康唑']
azole_med = med[med['nm'].apply(lambda x: any(a in x for a in AZOLES))].dropna(subset=['st'])
azole_users = set(azole_med['patient_SN'])
print(f"唑类抗真菌使用者: {len(azole_users)}")

WASHOUT = pd.Timedelta(days=90)
rows=[]
for sn in azole_users:
    la = lab[lab['patient_SN']==sn].sort_values('t')
    if len(la) < 2: continue
    if la['ALT'].iloc[0] > 120.0: continue
    ev = la[la['ALT']>120.0]
    if len(ev)==0: continue
    ev_t = ev['t'].iloc[0]
    obs0, obs1 = la['t'].iloc[0], la['t'].iloc[-1]
    az = azole_med[azole_med['patient_SN']==sn]
    intervals=[]
    for _, r in az.iterrows():
        s = r['st']; p = r['sp']
        if pd.isna(p): p = s + pd.Timedelta(days=30)
        intervals.append((s, p + WASHOUT))
    intervals.sort(); merged=[]
    for s,p in intervals:
        if merged and s<=merged[-1][1]: merged[-1]=(merged[-1][0], max(merged[-1][1],p))
        else: merged.append((s,p))
    exp_days=0.0
    for s,p in merged:
        lo=max(s,obs0); hi=min(p,obs1)
        if hi>lo: exp_days += (hi-lo).total_seconds()/86400
    in_exp = any(s<=ev_t<=p for s,p in merged)
    obs_days = (obs1-obs0).total_seconds()/86400
    unexp_days = max(obs_days - exp_days, 0.0)
    if obs_days<=0: continue
    rows.append((sn, ev_t, exp_days, unexp_days, in_exp))

df = pd.DataFrame(rows, columns=['sn','ev_t','exp_days','unexp_days','in_exp'])
print(f"SCCS 纳入: {len(df)} 人; 事件在暴露窗口 {df['in_exp'].sum()} vs 非暴露 {(~df['in_exp']).sum()}")

def neg_loglik(beta):
    irr = np.exp(beta); ll=0.0
    for _, r in df.iterrows():
        T1,T0=r['exp_days'],r['unexp_days']
        if r['in_exp']: ll += beta+np.log(T1)-np.log(T1*irr+T0)
        else: ll += np.log(T0)-np.log(T1*irr+T0)
    return -ll

res = minimize_scalar(neg_loglik, bounds=(-5,5), method='bounded')
irr = np.exp(res.x)
print(f"\n唑类 SCCS 条件泊松 IRR = {irr:.3f} (beta={res.x:.4f})")

rng = np.random.default_rng(42); n=len(df); irr_boots=[]
for _ in range(2000):
    idx = rng.integers(0,n,n); db = df.iloc[idx]
    def nll_b(beta):
        irr_=np.exp(beta); ll=0.0
        for _, r in db.iterrows():
            T1,T0=r['exp_days'],r['unexp_days']
            if r['in_exp']: ll+=beta+np.log(T1)-np.log(T1*irr_+T0)
            else: ll+=np.log(T0)-np.log(T1*irr_+T0)
        return -ll
    rb=minimize_scalar(nll_b, bounds=(-5,5), method='bounded'); irr_boots.append(np.exp(rb.x))
irr_boots=np.array(irr_boots); ci_lo,ci_hi=np.percentile(irr_boots,[2.5,97.5])
print(f"95% CI (bootstrap): {ci_lo:.2f} - {ci_hi:.2f}")
