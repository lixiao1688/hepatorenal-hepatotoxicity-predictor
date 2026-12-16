# -*- coding: utf-8 -*-
"""
补充分析 1+2: Hy's Law 结局硬化 + AKI 分级剂量-反应 (全人群)
Hy's Law = 基线ALT<=120 且基线TBil<=34.2 → 随访ALT>120 且随访TBil>34.2
"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from scipy.stats import fisher_exact
import statsmodels.api as sm

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW_Q = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"

def rd(fn, cols=None):
    return pd.read_csv(os.path.join(RAW_Q, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)
def m2(a,b): return pd.to_numeric(a,errors='coerce').fillna(pd.to_numeric(b,errors='coerce'))
def or_ci(a,b,c,d):
    if min(a,b,c,d)==0: a+=.5;b+=.5;c+=.5;d+=.5
    o=(a*d)/(b*c); se=np.sqrt(1/a+1/b+1/c+1/d)
    return o, np.exp(np.log(o)-1.96*se), np.exp(np.log(o)+1.96*se)

qfs = pd.read_csv(os.path.join(DILI, "cohort_qfs_dili_lab.csv"), encoding='utf-8-sig')
qfs['idx_t'] = pd.to_datetime(qfs['idx_t'])
lab = rd('检验.csv', ['patient_SN','检验时间','丙氨酸氨基转移酶(ALT)-静脉血','丙氨酸氨基转移酶(ALT)-静脉血.1',
                      '总胆红素(TBIL)-静脉血','总胆红素(TBIL)-静脉血.1','肌酐(Crea)-静脉血','肌酐(Crea)-静脉血.1'])
lab['t'] = pd.to_datetime(lab['检验时间'], errors='coerce')
lab['ALT'] = m2(lab['丙氨酸氨基转移酶(ALT)-静脉血'], lab['丙氨酸氨基转移酶(ALT)-静脉血.1'])
lab['TBIL'] = m2(lab['总胆红素(TBIL)-静脉血'], lab['总胆红素(TBIL)-静脉血.1'])
lab['CREA'] = m2(lab['肌酐(Crea)-静脉血'], lab['肌酐(Crea)-静脉血.1'])
lab = lab.dropna(subset=['t'])

idx = qfs[['patient_SN','idx_t','crea','alt','tbil','egfr']].copy()
for c in ['crea','alt','tbil','egfr']: idx[c]=pd.to_numeric(idx[c],errors='coerce')
idx = idx[(idx['alt']<=120.0)&(idx['tbil']<=34.2)]  # 基线ALT和TBil正常

# 首次 ALT>120 (事件时间)
first_hi = lab[lab['ALT'].notna()].merge(idx[['patient_SN','idx_t']], on='patient_SN')
first_hi = first_hi[(first_hi['t']>first_hi['idx_t'])&(first_hi['t']<=first_hi['idx_t']+pd.Timedelta(days=365))&(first_hi['ALT']>120)].groupby('patient_SN')['t'].min().rename('T_H').reset_index()

# 随访 TBil 峰值
fu_tbil = lab[lab['TBIL'].notna()].merge(idx[['patient_SN','idx_t']], on='patient_SN')
fu_tbil = fu_tbil[(fu_tbil['t']>fu_tbil['idx_t'])&(fu_tbil['t']<=fu_tbil['idx_t']+pd.Timedelta(days=365))]
tbil_max = fu_tbil.groupby('patient_SN')['TBIL'].max().rename('tbil_max').reset_index()

# Hy's Law 结局: 随访ALT>120 且 随访TBil>34.2
hyslaw = first_hi.merge(tbil_max, on='patient_SN')
hyslaw = hyslaw[hyslaw['tbil_max']>34.2]
print(f"Hy's Law 事件(ALT>120 且 TBil>34.2): {len(hyslaw)} 人")

# 并发 AKI (±7天)
death = rd('患者.csv', ['patient_SN','是否死亡'])
death['dead'] = (death['是否死亡'].astype(str).str.contains('是|1|死亡', na=False)).astype(int)
lab_crea = lab[lab['CREA'].notna()].merge(hyslaw[['patient_SN','T_H']], on='patient_SN')
pre = lab_crea[(lab_crea['t']>=lab_crea['T_H']-pd.Timedelta(days=7))&(lab_crea['t']<lab_crea['T_H'])]
base_akd = pre.sort_values('t').groupby('patient_SN')['CREA'].last().rename('crea_base_akd').reset_index()
win = lab_crea[(lab_crea['t']>=lab_crea['T_H']-pd.Timedelta(days=7))&(lab_crea['t']<=lab_crea['T_H']+pd.Timedelta(days=7))]
mx = win.groupby('patient_SN')['CREA'].max().rename('crea_max').reset_index()
df = hyslaw.merge(idx[['patient_SN','crea','egfr']], on='patient_SN').merge(base_akd, on='patient_SN', how='left').merge(mx, on='patient_SN').merge(death[['patient_SN','dead']], on='patient_SN')
df['dead']=df['dead'].fillna(0).astype(int)
df['crea_base_akd'] = df['crea_base_akd'].fillna(df['crea'])
df['ratio']=df['crea_max']/df['crea_base_akd']; df['K']=(df['ratio']>=1.5).astype(int)
df['stage'] = np.where(df['ratio']<1.5, 0, np.where(df['ratio']<2.0, 1, np.where(df['ratio']<3.0, 2, 3)))

print(f"\n=== Hy's Law 肝肾共毒 (N={len(df)}) ===")
print(f"并发AKI: {df['K'].sum()}/{len(df)} ({df['K'].mean()*100:.1f}%)")
hk=df[df['K']==1]; ha=df[df['K']==0]
if len(hk)>0 and len(ha)>0:
    a=hk['dead'].sum(); na=len(hk); b=ha['dead'].sum(); nb=len(ha)
    o,lo,hi=or_ci(a,na-a,b,nb-b)
    print(f"H+K {a}/{na}({a/na*100:.0f}%) vs H alone {b}/{nb}({b/nb*100:.0f}%), 粗OR={o:.2f}({lo:.2f}-{hi:.2f}) p={fisher_exact([[a,na-a],[b,nb-b]])[1]:.2e}")
    # 校正
    covs=['age','sex_male','alt','egfr','wbc','diabetes','hf_hist','liver']
    qfs_cov = qfs[['patient_SN']+[c for c in covs if c in qfs.columns and c != 'egfr']]  # egfr 已从 idx 合并
    df2 = df.merge(qfs_cov, on='patient_SN', how='left')
    df2['egfr'] = df2['egfr']  # 保留 idx 合并的 egfr
    for c in covs:
        if c in df2.columns: df2[c]=pd.to_numeric(df2[c],errors='coerce')
    X = sm.add_constant(df2[['K']+[c for c in covs if c in df2.columns]].fillna(0))
    m = sm.Logit(df2['dead'].values, X).fit(disp=0, maxiter=3000)
    ci=m.conf_int().loc['K']
    print(f"校正OR={np.exp(m.params['K']):.2f}({np.exp(ci[0]):.2f}-{np.exp(ci[1]):.2f})")
    # eGFR分层
    for name, mask in [("≥90",df2['egfr']>=90),("60-89",(df2['egfr']>=60)&(df2['egfr']<90)),("<60",df2['egfr']<60)]:
        s=df2[mask]; hk_s=s[s['K']==1]; ha_s=s[s['K']==0]
        if len(hk_s)==0 or len(ha_s)==0: continue
        a2=hk_s['dead'].sum(); na2=len(hk_s); b2=ha_s['dead'].sum(); nb2=len(ha_s)
        o2,lo2,hi2=or_ci(a2,na2-a2,b2,nb2-b2)
        print(f"  eGFR{name}: H+K {a2}/{na2}({a2/na2*100:.0f}%) vs {b2}/{nb2}({b2/nb2*100:.0f}%), OR={o2:.2f}({lo2:.2f}-{hi2:.2f})")

# ============ 第2项: AKI 分级剂量-反应 (用 ALT>3ULN 结局, 全人群) ============
print(f"\n{'='*60}\nAKI 分级剂量-反应 (ALT>3ULN 结局, 全人群)")
# 复用 hepatorenal_allpop_qfs.csv (已保存的全人群肝肾共毒队列)
hq = pd.read_csv(os.path.join(DILI, "figures", "hepatorenal_allpop_千佛山_v2.csv"), encoding='utf-8-sig')
hq['stage'] = np.where(hq['ratio']<1.5, 0, np.where(hq['ratio']<2.0, 1, np.where(hq['ratio']<3.0, 2, 3)))
base = hq[hq['stage']==0]; bd=base['dead'].sum(); bn=len(base)
print(f"无AKI: {bd}/{bn} ({bd/bn*100:.1f}%)")
for name, s_val in [("stage1",1),("stage2",2),("stage3",3)]:
    g = hq[hq['stage']==s_val]
    d=g['dead'].sum(); n=len(g)
    if n<10: continue
    o,lo,hi=or_ci(d,n-d,bd,bn-bd)
    print(f"{name}: {d}/{n} ({d/n*100:.1f}%), OR={o:.2f}({lo:.2f}-{hi:.2f})")
