# -*- coding: utf-8 -*-
"""AKI 背景率: 全队列(有随访)在随访期内的肌酐升高比例 (1.5× 索引基线)"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW_Q = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"

def rd(raw, fn, cols=None):
    return pd.read_csv(os.path.join(raw, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)
def m2(a,b): return pd.to_numeric(a,errors='coerce').fillna(pd.to_numeric(b,errors='coerce'))

qfs = pd.read_csv(os.path.join(DILI, "cohort_qfs_dili_lab.csv"), encoding='utf-8-sig')
qfs['idx_t'] = pd.to_datetime(qfs['idx_t'])
base_alt = pd.to_numeric(qfs.get('base_alt'), errors='coerce')
post_alt = pd.to_numeric(qfs.get('post_alt'), errors='coerce')
crea_idx = pd.to_numeric(qfs.get('crea'), errors='coerce')
# 正确队列: 有基线 ALT≤120 且 有随访
valid = (base_alt.notna()) & (base_alt <= 120) & (post_alt.notna())
idx = qfs[valid][['patient_SN','idx_t','crea']].copy()
idx['crea'] = pd.to_numeric(idx['crea'], errors='coerce')
idx = idx[idx['crea'].notna()]
print(f"有肌酐基线的有随访队列: {len(idx)} 人")

lab = rd(RAW_Q, '检验.csv', ['patient_SN','检验时间','肌酐(Crea)-静脉血','肌酐(Crea)-静脉血.1'])
lab['t'] = pd.to_datetime(lab['检验时间'], errors='coerce')
lab['CREA'] = m2(lab['肌酐(Crea)-静脉血'], lab['肌酐(Crea)-静脉血.1'])
lab = lab.dropna(subset=['t','CREA'])

# 随访期内(索引后 365 天)的最大肌酐
fu = lab.merge(idx[['patient_SN','idx_t']], on='patient_SN')
fu = fu[(fu['t'] > fu['idx_t']) & (fu['t'] <= fu['idx_t'] + pd.Timedelta(days=365))]
mx = fu.groupby('patient_SN')['CREA'].max().rename('crea_max').reset_index()

df = idx.merge(mx, on='patient_SN')
df['ratio'] = df['crea_max'] / df['crea']
df['AKI_ever'] = (df['ratio'] >= 1.5).astype(int)
print(f"\n=== 千佛山 全队列 AKI 背景率 (随访 365 天内肌酐≥1.5×索引基线) ===")
print(f"全队列(有肌酐+有随访): {len(df)} 人")
print(f"背景 AKI 率: {df['AKI_ever'].sum()}/{len(df)} ({df['AKI_ever'].mean()*100:.1f}%)")

# 对比: 肝毒性患者里的并发 AKI 28.0%
print(f"\n对照: 新发肝毒性患者的并发 AKI 率(事件±7天窗口) = 28.0% (168/601)")
print(f"背景 AKI 率(随访365天滚动窗口) = {df['AKI_ever'].mean()*100:.1f}%")
