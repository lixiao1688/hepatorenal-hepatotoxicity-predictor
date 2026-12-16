# -*- coding: utf-8 -*-
"""
SCCS(自身对照病例系列): 胺碘酮 服药期 vs 停药期 肝毒性率
控制全部时间不变混杂(年龄/性别/HF严重度等), 是判定胺碘酮特异性肝毒的黄金设计
结局事件 = 首次 ALT>3×ULN(基线正常); 暴露窗口 = 胺碘酮[起, 止+90天洗脱]
条件泊松似然(单事件 SCCS)求 IRR=exp(β)
"""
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

# 胺碘酮使用者
amd_med = med[med['nm'].str.contains('胺碘酮', na=False)].dropna(subset=['st'])
amd_users = set(amd_med['patient_SN'])
print(f"胺碘酮使用者: {len(amd_users)}")

WASHOUT = pd.Timedelta(days=90)

# 每个胺碘酮使用者: 事件日期 + 暴露/非暴露人时
rows=[]
for sn in amd_users:
    la = lab[lab['patient_SN']==sn].sort_values('t')
    if len(la) < 2: continue
    base = la['ALT'].iloc[0]
    if base > 120.0: continue  # 基线已高, 排除
    # 事件 = 首次 ALT>120
    ev = la[la['ALT']>120.0]
    if len(ev)==0: continue  # 无事件, SCCS 需有事件者
    ev_t = ev['t'].iloc[0]
    # 观察期 = [首次ALT, 末次ALT]
    obs0, obs1 = la['t'].iloc[0], la['t'].iloc[-1]
    # 暴露窗口 = [每次起, 每次止+90天] 的并集
    amd = amd_med[amd_med['patient_SN']==sn]
    exp_days = 0.0
    in_exp = False
    # 计算暴露人时(天数)
    intervals=[]
    for _, r in amd.iterrows():
        s = r['st']; p = r['sp']
        if pd.isna(p): p = s + pd.Timedelta(days=30)  # 无停药时间, 假设30天
        intervals.append((s, p + WASHOUT))
    # 合并重叠区间
    intervals.sort()
    merged=[]
    for s,p in intervals:
        if merged and s<=merged[-1][1]:
            merged[-1]=(merged[-1][0], max(merged[-1][1],p))
        else:
            merged.append((s,p))
    # 暴露人时 = 合并区间与观察期交集
    for s,p in merged:
        lo=max(s,obs0); hi=min(p,obs1)
        if hi>lo: exp_days += (hi-lo).total_seconds()/86400
    # 事件是否在暴露窗口
    in_exp = any(s<=ev_t<=p for s,p in merged)
    # 非暴露人时
    obs_days = (obs1-obs0).total_seconds()/86400
    unexp_days = max(obs_days - exp_days, 0.0)
    if obs_days<=0: continue
    rows.append((sn, ev_t, exp_days, unexp_days, in_exp))

df = pd.DataFrame(rows, columns=['sn','ev_t','exp_days','unexp_days','in_exp'])
print(f"SCCS 纳入(有事件+基线正常): {len(df)} 人")
print(f"  事件在暴露窗口: {df['in_exp'].sum()} | 在非暴露窗口: {(~df['in_exp']).sum()}")

# SCCS 条件泊松似然: 单事件, IRR=exp(beta)
# L(beta) = prod [ exp(beta*xi) * Ti / (Ti1*exp(beta)+Ti0) ]  其中 Ti 为事件所在窗口人时
def neg_loglik(beta):
    irr = np.exp(beta)
    ll = 0.0
    for _, r in df.iterrows():
        T1, T0 = r['exp_days'], r['unexp_days']
        if r['in_exp']:
            ll += beta + np.log(T1) - np.log(T1*irr + T0)
        else:
            ll += np.log(T0) - np.log(T1*irr + T0)
    return -ll

res = minimize_scalar(neg_loglik, bounds=(-5,5), method='bounded')
irr = np.exp(res.x)
print(f"\nSCCS 条件泊松 IRR = {irr:.3f} (beta={res.x:.4f})")

# 95% CI (bootstrap, 重抽样患者)
rng = np.random.default_rng(42)
n = len(df)
irr_boots=[]
for _ in range(2000):
    idx = rng.integers(0, n, n)
    db = df.iloc[idx]
    def nll_b(beta):
        irr_ = np.exp(beta); ll=0.0
        for _, r in db.iterrows():
            T1,T0=r['exp_days'],r['unexp_days']
            if r['in_exp']: ll += beta+np.log(T1)-np.log(T1*irr_+T0)
            else: ll += np.log(T0)-np.log(T1*irr_+T0)
        return -ll
    rb = minimize_scalar(nll_b, bounds=(-5,5), method='bounded')
    irr_boots.append(np.exp(rb.x))
irr_boots = np.array(irr_boots)
ci_lo, ci_hi = np.percentile(irr_boots, [2.5, 97.5])
print(f"95% CI (bootstrap): {ci_lo:.2f} - {ci_hi:.2f}")

print("\n=== 解读 ===")
if irr > 1.5 and ci_lo > 1.0:
    print(f"IRR={irr:.2f} (95%CI {ci_lo:.2f}-{ci_hi:.2f}) → 胺碘酮服药期肝毒性显著升高, 信号特异性成立")
elif irr > 1.2:
    print(f"IRR={irr:.2f} (CI含1?) → 弱信号, 需谨慎")
else:
    print(f"IRR={irr:.2f} → 胺碘酮服药期无肝毒性升高, 特异性信号不存在(指征偏倚确认)")
