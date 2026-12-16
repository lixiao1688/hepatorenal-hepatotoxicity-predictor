# -*- coding: utf-8 -*-
"""
信号检测正式建模: 胺碘酮 vs 他汀 新用药者 PSM + E-value (向量化)
新用药者: 首用 + 基线ALT(首用前30天)<=120 + 首用后90天随访ALT
结局: 首用后90天新发 ALT>3×ULN
"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
OUT = os.path.join(BASE, "analysis-CKD DILI Risk Prediction", "data_clean")
os.makedirs(OUT, exist_ok=True)

def rd(fn, cols=None):
    return pd.read_csv(os.path.join(RAW, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)

print("=== 1. 读数据 ===")
med = rd('用药.csv', ['patient_SN','药品名称','给药开始时间'])
med['nm']=med['药品名称'].fillna(''); med['st']=pd.to_datetime(med['给药开始时间'], errors='coerce')
med = med.dropna(subset=['st'])

lab = rd('检验.csv', ['patient_SN','检验时间','丙氨酸氨基转移酶(ALT)-静脉血','丙氨酸氨基转移酶(ALT)-静脉血.1','估算肾小球滤过率(eGFR)-静脉血','估算肾小球滤过率(eGFR)-静脉血.1'])
lab['t']=pd.to_datetime(lab['检验时间'], errors='coerce')
lab['ALT']=pd.to_numeric(lab['丙氨酸氨基转移酶(ALT)-静脉血'],errors='coerce').fillna(pd.to_numeric(lab['丙氨酸氨基转移酶(ALT)-静脉血.1'],errors='coerce'))
lab['EGFR']=pd.to_numeric(lab['估算肾小球滤过率(eGFR)-静脉血'],errors='coerce').fillna(pd.to_numeric(lab['估算肾小球滤过率(eGFR)-静脉血.1'],errors='coerce'))
lab = lab.dropna(subset=['t'])

pat = rd('患者.csv', ['patient_SN','出生日期','年龄'])
diag = rd('诊断.csv', ['patient_SN','诊断名称','ICD10编码','诊断时间'])
diag['nm']=diag['诊断名称'].fillna(''); diag['ic']=diag['ICD10编码'].fillna(''); diag['t']=pd.to_datetime(diag['诊断时间'], errors='coerce')
diag = diag.dropna(subset=['t'])

print("=== 2. 新用药者(向量化) ===")
def new_user_cohort(kw, label):
    d = med[med['nm'].str.contains(kw, na=False)]
    first = d.groupby('patient_SN')['st'].min().rename('fu').reset_index()
    # baseline [fu-30, fu), follow-up [fu, fu+90]
    m = lab.merge(first, on='patient_SN', how='inner')
    base = m[(m['t']<m['fu']) & (m['t']>=m['fu']-pd.Timedelta(days=30))].sort_values('t')
    base_first = base.groupby('patient_SN')[['ALT','EGFR']].first().rename(columns={'ALT':'base_alt','EGFR':'base_egfr'})
    post = m[(m['t']>=m['fu']) & (m['t']<=m['fu']+pd.Timedelta(days=90))]
    post_max = post.groupby('patient_SN')['ALT'].max().rename('post_alt')
    df = first.set_index('patient_SN').join(base_first).join(post_max).reset_index()
    df = df[df['base_alt'].notna() & (df['base_alt']<=120.0) & df['post_alt'].notna()]
    df['event'] = (df['post_alt']>120.0).astype(int)
    df['drug'] = label
    return df

print("胺碘酮新用药者构建中...")
df_amd = new_user_cohort('胺碘酮', 'amiodarone')
print("他汀新用药者构建中...")
df_stat = new_user_cohort('阿托伐他汀|辛伐他汀|瑞舒伐他汀|普伐他汀|氟伐他汀|匹伐他汀|洛伐他汀', 'statin')

print(f"\n队列: 胺碘酮 {len(df_amd)} (事件 {df_amd['event'].sum()}, {df_amd['event'].mean()*100:.1f}%) | 他汀 {len(df_stat)} (事件 {df_stat['event'].sum()}, {df_stat['event'].mean()*100:.1f}%)")

# 人口学
pat['age_num']=pd.to_numeric(pat['年龄'], errors='coerce')
pat = pat.set_index('patient_SN')
def get_age(r):
    sn, fu = r['patient_SN'], r['fu']
    if sn not in pat.index: return np.nan
    b = str(pat.loc[sn,'出生日期'] or '')
    a = pat.loc[sn,'age_num']
    try:
        if len(b)>=4: return int(str(fu)[:4])-int(b[:4])
    except: pass
    return a

df = pd.concat([df_amd, df_stat], ignore_index=True)
df['age'] = df.apply(get_age, axis=1)

# 合并症(向量化, 首用前)
comorb_map = {'hypertension':('高血压','I10'),'diabetes':('糖尿病','E1'),'cad':('冠心病','I25'),
              'af':('房颤','I48'),'hf':('心衰|心力衰竭','I50'),'anemia':('贫血','D5')}
fu_map = df.set_index('patient_SN')['fu']
diag_m = diag.merge(df[['patient_SN','fu']], on='patient_SN', how='inner')
diag_m = diag_m[diag_m['t'] <= diag_m['fu']]
for k,(kw,icd) in comorb_map.items():
    m = diag_m['nm'].str.contains(kw, na=False) | diag_m['ic'].str.startswith(icd, na=False)
    df[k] = df['patient_SN'].isin(set(diag_m[m]['patient_SN'])).astype(int)

df.to_csv(os.path.join(OUT,'newuser_amd_vs_statin.csv'), index=False, encoding='utf-8-sig')

print("\n=== 3. PSM 匹配 ===")
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors
covs = ['age','base_alt','base_egfr','hypertension','diabetes','cad','af','hf','anemia']
X = df[covs].fillna(df[covs].median())
treat = (df['drug']=='amiodarone').astype(int).values
ps_score = LogisticRegression(max_iter=2000).fit(X, treat).predict_proba(X)[:,1]

amd_idx = np.where(treat==1)[0]; stat_idx = np.where(treat==0)[0]
nn = NearestNeighbors(n_neighbors=1).fit(ps_score[stat_idx].reshape(-1,1))
_, idx = nn.kneighbors(ps_score[amd_idx].reshape(-1,1))
matched_stat = stat_idx[idx.flatten()]
matched = np.concatenate([amd_idx, matched_stat])
df_m = df.iloc[matched].copy()
print(f"匹配后: 胺碘酮 {(df_m['drug']=='amiodarone').sum()} / 他汀 {(df_m['drug']=='statin').sum()}")

def smd(g1,g2):
    return (g1.mean()-g2.mean())/np.sqrt((g1.var()+g2.var())/2)
print("\n匹配后协变量 SMD:")
for c in covs:
    g1 = df_m[df_m['drug']=='amiodarone'][c].astype(float); g2 = df_m[df_m['drug']=='statin'][c].astype(float)
    print(f"  {c:14s} SMD={smd(g1,g2):.3f}")

print("\n=== 4. 匹配后效应 + E-value ===")
a = df_m[df_m['drug']=='amiodarone']['event'].sum(); n_a = (df_m['drug']=='amiodarone').sum()
b = df_m[df_m['drug']=='statin']['event'].sum(); n_b = (df_m['drug']=='statin').sum()
rr = (a/n_a)/(b/n_b)
or_ = (a*(n_b-b))/(b*(n_a-a)) if b*(n_a-a)>0 else np.inf
def evalue(rr):
    r = rr if rr>=1 else 1/rr
    return r + np.sqrt(r*(r-1))
print(f"胺碘酮 {a}/{n_a} ({a/n_a*100:.1f}%) vs 他汀 {b}/{n_b} ({b/n_b*100:.1f}%)")
print(f"粗 RR = {rr:.2f}   OR = {or_:.2f}")
print(f"E-value (RR) = {evalue(rr):.2f}")
