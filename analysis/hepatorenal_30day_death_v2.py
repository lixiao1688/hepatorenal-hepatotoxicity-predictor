# -*- coding: utf-8 -*-
"""升级包 B v2: 30天死亡分析 (死亡日期=出院时间, 保守处理边界)
time<=0 的死亡(院外死亡,时间未知)保守设 T_H+365; 敏感性设 T_H+1"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from lifelines import CoxPHFitter, KaplanMeierFitter

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW_Q = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
RAW_S = os.path.join(BASE, "_unpack_shengli")
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

def build(raw, tag):
    df = pd.read_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v2.csv'), encoding='utf-8-sig')
    df['T_H'] = pd.to_datetime(df['T_H'])
    sy = pd.read_csv(os.path.join(raw, '病案首页.csv'), encoding='gbk', low_memory=False,
                     usecols=['patient_SN','出院时间（病案首页）'])
    sy['出院'] = pd.to_datetime(sy['出院时间（病案首页）'], errors='coerce')
    last = sy.groupby('patient_SN')['出院'].max().rename('last').reset_index()
    df = df.merge(last, on='patient_SN', how='left')
    df['raw_time'] = (df['last'] - df['T_H']).dt.days
    # 存活患者末次随访天数
    censor_time = np.minimum(df['last'].fillna(df['T_H']+pd.Timedelta(days=365)), df['T_H']+pd.Timedelta(days=365))
    censor_days = (censor_time - df['T_H']).dt.days
    # 死亡患者: 出院时间>0 用出院时间; <=0(院外死亡) 保守 365天
    df['time_cons'] = np.where(df['dead']==1,
        np.where(df['raw_time']>0, df['raw_time'], 365.0),
        censor_days)
    # 无出院时间的死亡排除
    df = df[~((df['dead']==1) & (df['raw_time'].isna()))].copy()
    df['event'] = df['dead'].astype(int)
    df['death30'] = ((df['event']==1) & (df['time_cons']<=30)).astype(int)
    df['death90'] = ((df['event']==1) & (df['time_cons']<=90)).astype(int)
    return df

for raw, tag in [(RAW_Q, '千佛山'), (RAW_S, '省立')]:
    df = build(raw, tag)
    hk = df[df['K']==1]; ha = df[df['K']==0]
    print(f"\n{'='*55}\n{tag} (N={len(df)}, 死亡 {df['event'].sum()}, 30天死亡 {df['death30'].sum()})")
    print(f"30天死亡: H+K {hk['death30'].sum()}/{len(hk)}({hk['death30'].mean()*100:.1f}%) vs H alone {ha['death30'].sum()}/{len(ha)}({ha['death30'].mean()*100:.1f}%)")
    print(f"90天死亡: H+K {hk['death90'].sum()}/{len(hk)}({hk['death90'].mean()*100:.1f}%) vs H alone {ha['death90'].sum()}/{len(ha)}({ha['death90'].mean()*100:.1f}%)")

    # Cox
    covs = [c for c in ['K','age','sex_male','alt','egfr','wbc','diabetes','hf_hist','liver','cad','af','diuretic','statin'] if c in df.columns]
    cdf = df[['time_cons','event']+covs].copy()
    for c in covs: cdf[c] = pd.to_numeric(cdf[c], errors='coerce')
    cdf = cdf.fillna(cdf.median())
    cph = CoxPHFitter()
    try:
        cph.fit(cdf, duration_col='time_cons', event_col='event')
        hr = float(cph.hazard_ratios_['K'])
        lo, hi = cph.confidence_intervals_.loc['K', ['coef lower 95%','coef upper 95%']]
        lo, hi = np.exp(lo), np.exp(hi)
        p = float(cph.summary.loc['K','p'])
        print(f"Cox HR(K vs no K) = {hr:.2f} (95% CI {lo:.2f}-{hi:.2f}), p={p:.2e}")
    except Exception as e:
        print(f"Cox 失败: {e}")

    df.to_csv(os.path.join(FIG, f'hepatorenal_30day_{tag}.csv'), index=False, encoding='utf-8-sig')

# KM 曲线数据 (千佛山)
df = pd.read_csv(os.path.join(FIG, 'hepatorenal_30day_千佛山.csv'), encoding='utf-8-sig')
kmf = KaplanMeierFitter()
for k, label in [(1,'H+K'),(0,'H alone')]:
    sub = df[df['K']==k]
    kmf.fit(sub['time_cons'], sub['event'], label=label)
    for t in [30, 90, 365]:
        surv = kmf.survival_function_at_times(t).values[0]
        print(f"  {label} {t}天累积死亡率: {(1-surv)*100:.1f}%")
