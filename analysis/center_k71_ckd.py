# -*- coding: utf-8 -*-
"""
中心医院 K71 三角验证 — 严格 CKD 队列版
新用胺碘酮 vs 新用他汀, 90天内 K71 药物性肝损伤发生率 (诊断编码口径)
"""
import pandas as pd, numpy as np, os, warnings
from scipy.stats import fisher_exact
warnings.filterwarnings('ignore')

ROOT = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据\_unpack\济南市中心医院-CKD项目 一般资料-20231020-1810\研究组1"

diag = pd.read_csv(os.path.join(ROOT, "诊断.csv"), encoding='gbk', low_memory=False, dtype=str,
                   usecols=['patient_SN','诊断名称','ICD10编码','诊断时间'])
diag['t'] = pd.to_datetime(diag['诊断时间'], errors='coerce')
nm = diag['诊断名称'].fillna(''); ic = diag['ICD10编码'].fillna('')

# CKD 患者
CKD_KW = '慢性肾脏病|慢性肾功能不全|慢性肾衰竭|尿毒症|终末期肾病|透析'
ckd = (ic.str.startswith('N18',na=False))|(ic.str.startswith('N19',na=False))|(ic.str.startswith('Z49',na=False))|(nm.str.contains(CKD_KW,na=False))
ckd_sn = set(diag[ckd]['patient_SN'])
print(f"中心医院 CKD 患者: {len(ckd_sn)}")

# K71 诊断(药物性肝损伤)
k71 = ic.str.startswith('K71', na=False)
k71_diag = diag[k71][['patient_SN','t']].dropna(subset=['t'])

med = pd.read_csv(os.path.join(ROOT, "用药.csv"), encoding='gbk', low_memory=False, dtype=str,
                  usecols=['patient_SN','药品名称','给药开始时间','ATC编码'])
med['nm'] = med['药品名称'].fillna(''); med['atc'] = med['ATC编码'].fillna('')
med['st'] = pd.to_datetime(med['给药开始时间'], errors='coerce')
med = med.dropna(subset=['st'])

def new_users(drug_filter, ckd_sn):
    """首次用药者, 排除基线K71(首次用药前), 返回 (sn, 首次用药时间)"""
    d = med[drug_filter].sort_values('st').groupby('patient_SN')['st'].min().reset_index()
    d.columns = ['patient_SN','first_t']
    d = d[d['patient_SN'].isin(ckd_sn)]
    out = []
    for sn, ft in d.itertuples(index=False):
        k = k71_diag[k71_diag['patient_SN']==sn]
        if k[k['t'] < ft].shape[0] == 0:  # 无基线(首次用药前)K71
            out.append((sn, ft))
    return pd.DataFrame(out, columns=['patient_SN','first_t'])

amd = new_users(med['nm'].str.contains('胺碘酮', na=False), ckd_sn)
statin = new_users(med['atc'].str.contains('C10', na=False) | med['nm'].str.contains('他汀|阿托伐|辛伐|瑞舒伐|普伐|氟伐|匹伐', na=False), ckd_sn)
print(f"新用胺碘酮(CKD,无基线K71): {len(amd)}, 新用他汀: {len(statin)}")

def event_within_90d(users):
    n_ev = 0
    for sn, ft in users.itertuples(index=False):
        k = k71_diag[k71_diag['patient_SN']==sn]
        if k[(k['t']>ft)&(k['t']<=ft+pd.Timedelta(days=90))].shape[0] > 0:
            n_ev += 1
    return n_ev

ev_amd = event_within_90d(amd)
ev_stat = event_within_90d(statin)
print(f"\n90天内K71: 胺碘酮 {ev_amd}/{len(amd)} ({ev_amd/len(amd)*100:.2f}%), 他汀 {ev_stat}/{len(statin)} ({ev_stat/len(statin)*100:.2f}%)")

rr = (ev_amd/len(amd))/(ev_stat/len(statin))
tab = [[ev_amd, len(amd)-ev_amd],[ev_stat, len(statin)-ev_stat]]
p = fisher_exact(tab)[1]
odds = (ev_amd*(len(statin)-ev_stat))/((len(amd)-ev_amd)*ev_stat)
print(f"RR = {rr:.2f}, OR = {odds:.2f}, Fisher p = {p:.2e}")
