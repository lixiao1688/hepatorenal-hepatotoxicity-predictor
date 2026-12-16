# -*- coding: utf-8 -*-
"""亚组分析: 糖尿病 vs 非糖尿病 + 肾移植 vs 非肾移植 (全人群肝肾共毒)"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from scipy.stats import fisher_exact
import statsmodels.api as sm

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW_Q = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

def rd(raw, fn, cols=None):
    return pd.read_csv(os.path.join(raw, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)

def or_ci(a,b,c,d):
    if min(a,b,c,d)==0: a+=.5;b+=.5;c+=.5;d+=.5
    o=(a*d)/(b*c); se=np.sqrt(1/a+1/b+1/c+1/d)
    return o, np.exp(np.log(o)-1.96*se), np.exp(np.log(o)+1.96*se)

df = pd.read_csv(os.path.join(FIG, "hepatorenal_allpop_千佛山_v2.csv"), encoding='utf-8-sig')
df['dead']=pd.to_numeric(df['dead'],errors='coerce').fillna(0).astype(int)
df['K']=pd.to_numeric(df['K'],errors='coerce').fillna(0).astype(int)
df['diabetes']=pd.to_numeric(df['diabetes'],errors='coerce').fillna(0).astype(int)
df['egfr']=pd.to_numeric(df['egfr'],errors='coerce')

# 肾移植: 从诊断.csv 提取
diag = rd(RAW_Q, '诊断.csv', ['patient_SN','诊断名称','诊断编码'])
transplant = diag[diag['诊断名称'].fillna('').str.contains('移植肾|肾移植|移植术后|Z94', na=False) | diag['诊断编码'].fillna('').str.contains('Z94.0|T86', na=False)]
tx_patients = set(transplant['patient_SN'])
df['transplant'] = df['patient_SN'].isin(tx_patients).astype(int)
print(f"肾移植患者: {df['transplant'].sum()}/{len(df)} ({df['transplant'].mean()*100:.1f}%)")

def subgroup(df, group_col, name):
    print(f"\n{'='*60}\n{name} 亚组分析")
    for gname, gval in [(f"{name}=1", 1), (f"{name}=0", 0)]:
        s = df[df[group_col]==gval]
        hk=s[s['K']==1]; ha=s[s['K']==0]
        a=hk['dead'].sum(); na=len(hk); b=ha['dead'].sum(); nb=len(ha)
        if na==0 or nb==0: print(f"  {gname}: N={len(s)}, 样本不足"); continue
        o,lo,hi=or_ci(a,na-a,b,nb-b)
        print(f"  {gname}: N={len(s)}, 并发AKI {s['K'].sum()}({s['K'].mean()*100:.0f}%), H+K {a}/{na}({a/na*100:.0f}%) vs {b}/{nb}({b/nb*100:.0f}%), OR={o:.2f}({lo:.2f}-{hi:.2f})")
    # 交互检验
    df['g'] = df[group_col]
    X = sm.add_constant(df[['K','g','age','sex_male']])
    X['K_g'] = df['K']*df['g']
    m = sm.Logit(df['dead'].values, X).fit(disp=0, maxiter=3000)
    print(f"  交互检验(K×{name}): 交互OR={np.exp(m.params['K_g']):.2f} p={m.pvalues['K_g']:.3f}")

subgroup(df, 'diabetes', '糖尿病')
subgroup(df, 'transplant', '肾移植')
