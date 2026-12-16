# -*- coding: utf-8 -*-
"""升级包 C: 事件前严重度校正 (移出 over-adjustment 的事件后变量)
事件前 ICU(出院时间<T_H) + 事件前脓毒症(诊断时间<T_H)"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
import statsmodels.api as sm

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

def or_ci(a,b,c,d):
    if min(a,b,c,d)==0: a+=.5;b+=.5;c+=.5;d+=.5
    o=(a*d)/(b*c); se=np.sqrt(1/a+1/b+1/c+1/d)
    return o, np.exp(np.log(o)-1.96*se), np.exp(np.log(o)+1.96*se)

def run(raw, tag):
    df = pd.read_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v2.csv'), encoding='utf-8-sig')
    df['T_H'] = pd.to_datetime(df['T_H'])

    # 事件前 ICU: 病案首页 ICU 就诊, 出院时间 < T_H
    sy = pd.read_csv(os.path.join(raw, '病案首页.csv'), encoding='gbk', low_memory=False,
                     usecols=['patient_SN','入院时间（病案首页）','出院时间（病案首页）','入院科室（病案首页）','出院科室（病案首页）'])
    sy['入院'] = pd.to_datetime(sy['入院时间（病案首页）'], errors='coerce')
    sy['出院'] = pd.to_datetime(sy['出院时间（病案首页）'], errors='coerce')
    sy['icu'] = sy['入院科室（病案首页）'].str.contains('ICU|重症|监护', na=False) | sy['出院科室（病案首页）'].str.contains('ICU|重症|监护', na=False)
    sy_m = sy.merge(df[['patient_SN','T_H']], on='patient_SN')
    pre_icu = sy_m[sy_m['icu'] & (sy_m['出院'] < sy_m['T_H'])]
    df['pre_icu'] = df['patient_SN'].isin(pre_icu['patient_SN'].unique()).astype(int)

    # 事件前脓毒症: A40/A41, 诊断时间 < T_H
    zd = pd.read_csv(os.path.join(raw, '诊断.csv'), encoding='gbk', low_memory=False, usecols=['patient_SN','ICD10编码','诊断时间'])
    zd['诊断时间'] = pd.to_datetime(zd['诊断时间'], errors='coerce')
    zd = zd[zd['ICD10编码'].str.contains('A40|A41', na=False) & zd['诊断时间'].notna()]
    sepsis = zd.merge(df[['patient_SN','T_H']], on='patient_SN')
    sepsis = sepsis[sepsis['诊断时间'] < sepsis['T_H']]
    df['pre_sepsis'] = df['patient_SN'].isin(sepsis['patient_SN'].unique()).astype(int)

    print(f"\n{'='*55}\n{tag} (N={len(df)})")
    print(f"事件前 ICU: {df['pre_icu'].sum()} ({df['pre_icu'].mean()*100:.1f}%)")
    print(f"事件前脓毒症: {df['pre_sepsis'].sum()} ({df['pre_sepsis'].mean()*100:.1f}%)")
    hk = df[df['K']==1]; ha = df[df['K']==0]
    for v in ['pre_icu','pre_sepsis']:
        print(f"  {v}: H+K {hk[v].mean()*100:.1f}% vs H alone {ha[v].mean()*100:.1f}%")

    def adj(covs, label):
        cs = [c for c in covs if c in df.columns]
        X = sm.add_constant(df[['K']+cs].fillna(df[['K']+cs].median()))
        m = sm.Logit(df['dead'].values, X).fit(disp=0, maxiter=3000)
        ci = m.conf_int().loc['K']
        print(f"  {label}: OR={np.exp(m.params['K']):.2f}({np.exp(ci[0]):.2f}-{np.exp(ci[1]):.2f}) p={m.pvalues['K']:.2e}")

    covs12 = ['age','sex_male','alt','egfr','wbc','diabetes','hf_hist','liver','cad','af','diuretic','statin']
    print(f"\n=== {tag} 校正模型对比 ===")
    adj(covs12, "12变量(基线)")
    adj(covs12+['pre_icu','pre_sepsis'], "14变量(基线+事件前ICU/脓毒症)")
    df.to_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v4.csv'), index=False, encoding='utf-8-sig')
    return df

run(os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1"), "千佛山")
run(os.path.join(BASE, "_unpack_shengli"), "省立")
