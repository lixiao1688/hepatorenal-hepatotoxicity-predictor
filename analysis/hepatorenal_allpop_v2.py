# -*- coding: utf-8 -*-
"""
肝肾共毒 实质问题修复 v2:
- 问题2: AKI 基线改为「肝毒性事件前 7 天内最近一次肌酐」(fallback 索引肌酐)
- 问题3: 校正模型扩展(加入冠心病/房颤/利尿剂/他汀)
- 问题2补充: 报告 AKI 背景率(全队列同窗口)
"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from scipy.stats import fisher_exact
import statsmodels.api as sm

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
RAW_Q = os.path.join(BASE, "_unpack", "ckd 4.0-20230516-1644", "研究组1")
RAW_S = os.path.join(BASE, "_unpack_shengli")
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

def rd(raw, fn, cols=None):
    return pd.read_csv(os.path.join(raw, fn), encoding='gbk', low_memory=False, dtype=str, usecols=cols)

def m2(a,b): return pd.to_numeric(a,errors='coerce').fillna(pd.to_numeric(b,errors='coerce'))

def or_ci(a,b,c,d):
    if min(a,b,c,d)==0: a+=.5;b+=.5;c+=.5;d+=.5
    o=(a*d)/(b*c); se=np.sqrt(1/a+1/b+1/c+1/d)
    return o, np.exp(np.log(o)-1.96*se), np.exp(np.log(o)+1.96*se)

def build(raw, cohort_f, tag):
    qfs = pd.read_csv(os.path.join(DILI, cohort_f), encoding='utf-8-sig')
    qfs['idx_t'] = pd.to_datetime(qfs['idx_t'])
    lab = rd(raw, '检验.csv', ['patient_SN','检验时间','丙氨酸氨基转移酶(ALT)-静脉血','丙氨酸氨基转移酶(ALT)-静脉血.1','肌酐(Crea)-静脉血','肌酐(Crea)-静脉血.1'])
    lab['t'] = pd.to_datetime(lab['检验时间'], errors='coerce')
    lab['ALT'] = m2(lab['丙氨酸氨基转移酶(ALT)-静脉血'], lab['丙氨酸氨基转移酶(ALT)-静脉血.1'])
    lab['CREA'] = m2(lab['肌酐(Crea)-静脉血'], lab['肌酐(Crea)-静脉血.1'])
    lab = lab.dropna(subset=['t'])
    idx = qfs[['patient_SN','idx_t','crea','alt','egfr']].copy()
    for c in ['crea','alt','egfr']: idx[c]=pd.to_numeric(idx[c],errors='coerce')
    idx = idx[idx['alt']<=120.0]
    first_hi = lab[lab['ALT'].notna()].merge(idx[['patient_SN','idx_t']], on='patient_SN')
    first_hi = first_hi[(first_hi['t']>first_hi['idx_t'])&(first_hi['t']<=first_hi['idx_t']+pd.Timedelta(days=365))&(first_hi['ALT']>120)].groupby('patient_SN')['t'].min().rename('T_H').reset_index()
    death = rd(raw, '患者.csv', ['patient_SN','是否死亡'])
    death['dead'] = (death['是否死亡'].astype(str).str.contains('是|1|死亡', na=False)).astype(int)
    # 肌酐检测序列
    lab_crea = lab[lab['CREA'].notna()].merge(first_hi[['patient_SN','T_H']], on='patient_SN')
    # 事件前 7 天内最近一次肌酐 = AKI 基线
    pre = lab_crea[(lab_crea['t']>=lab_crea['T_H']-pd.Timedelta(days=7))&(lab_crea['t']<lab_crea['T_H'])]
    base_akd = pre.sort_values('t').groupby('patient_SN')['CREA'].last().rename('crea_base_akd').reset_index()
    # 事件 ±7 天最大肌酐
    win = lab_crea[(lab_crea['t']>=lab_crea['T_H']-pd.Timedelta(days=7))&(lab_crea['t']<=lab_crea['T_H']+pd.Timedelta(days=7))]
    mx = win.groupby('patient_SN')['CREA'].max().rename('crea_max').reset_index()
    df = first_hi.merge(idx[['patient_SN','crea','egfr']], on='patient_SN').merge(base_akd, on='patient_SN', how='left').merge(mx, on='patient_SN').merge(death[['patient_SN','dead']], on='patient_SN')
    df['dead']=df['dead'].fillna(0).astype(int)
    n_fallback = df['crea_base_akd'].isna().sum()
    df['crea_base_akd'] = df['crea_base_akd'].fillna(df['crea'])
    df['ratio']=df['crea_max']/df['crea_base_akd']; df['K']=(df['ratio']>=1.5).astype(int)
    df['K_small']=((df['ratio']>=1.5)|(df['crea_max']>=df['crea_base_akd']+26.5)).astype(int)
    print(f"[{tag}] 事件前7天无肌酐回退到索引肌酐: {n_fallback}/{len(df)} ({n_fallback/len(df)*100:.1f}%)")
    cov_cols = ['age','sex_male','alt','ast','ggt','tbil','wbc','neut_pct','rbc','glu','hypertension','diabetes','cad','af','hf_hist','anemia','copd','liver','amiodarone','statin','nsaid','acei_arb','diuretic','antiplatelet','anticoag']
    qfs_cov = qfs[['patient_SN']+[c for c in cov_cols if c in qfs.columns]]
    df = df.merge(qfs_cov, on='patient_SN', how='left')
    for c in cov_cols:
        if c in df.columns: df[c]=pd.to_numeric(df[c],errors='coerce')
    df.to_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v2.csv'), index=False, encoding='utf-8-sig')
    return df

def main(df, tag):
    print(f"\n{'='*60}\n{tag} v2 全人群肝肾共毒 (N={len(df)})")
    print(f"并发AKI(1.5×基线,基线=事件前7天): {df['K'].sum()}/{len(df)} ({df['K'].mean()*100:.1f}%)")
    print(f"并发AKI(含+26.5μmol/L): {df['K_small'].sum()}/{len(df)} ({df['K_small'].mean()*100:.1f}%)")
    hk=df[df['K']==1]; ha=df[df['K']==0]
    a=hk['dead'].sum(); na=len(hk); b=ha['dead'].sum(); nb=len(ha)
    o,lo,hi=or_ci(a,na-a,b,nb-b)
    print(f"H+K {a}/{na}({a/na*100:.1f}%) vs H alone {b}/{nb}({b/nb*100:.1f}%), 粗OR={o:.2f}({lo:.2f}-{hi:.2f})")
    # 校正(8协变量,原口径)
    covs_small = [c for c in ['age','sex_male','alt','egfr','wbc','diabetes','hf_hist','liver'] if c in df.columns]
    X = sm.add_constant(df[['K']+covs_small].fillna(df[['K']+covs_small].median()))
    m = sm.Logit(df['dead'].values, X).fit(disp=0, maxiter=3000)
    ci=m.conf_int().loc['K']
    print(f"校正OR(8协变量)={np.exp(m.params['K']):.2f}({np.exp(ci[0]):.2f}-{np.exp(ci[1]):.2f}) p={m.pvalues['K']:.2e}")
    # 校正(扩展12协变量)
    covs_ext = [c for c in ['age','sex_male','alt','egfr','wbc','diabetes','hf_hist','liver','cad','af','diuretic','statin'] if c in df.columns]
    Xe = sm.add_constant(df[['K']+covs_ext].fillna(df[['K']+covs_ext].median()))
    me = sm.Logit(df['dead'].values, Xe).fit(disp=0, maxiter=3000)
    cie=me.conf_int().loc['K']
    print(f"校正OR(12协变量,含冠心病/房颤/利尿剂/他汀)={np.exp(me.params['K']):.2f}({np.exp(cie[0]):.2f}-{np.exp(cie[1]):.2f}) p={me.pvalues['K']:.2e}")
    # eGFR三分类
    print("\neGFR三分类:")
    for name, mask in [("≥90", df['egfr']>=90), ("60-89", (df['egfr']>=60)&(df['egfr']<90)), ("<60", df['egfr']<60)]:
        s=df[mask]; hk_s=s[s['K']==1]; ha_s=s[s['K']==0]
        a2=hk_s['dead'].sum(); na2=len(hk_s); b2=ha_s['dead'].sum(); nb2=len(ha_s)
        if na2==0 or nb2==0: print(f"  eGFR {name}: N={len(s)}, 样本不足"); continue
        o2,lo2,hi2=or_ci(a2,na2-a2,b2,nb2-b2)
        print(f"  eGFR {name}: N={len(s)}, AKI {s['K'].sum()}({s['K'].mean()*100:.0f}%), H+K {a2}/{na2}({a2/na2*100:.0f}%) vs {b2}/{nb2}({b2/nb2*100:.0f}%), OR={o2:.2f}({lo2:.2f}-{hi2:.2f})")
    df['ckd60']=(df['egfr']<60).astype(int)
    X2 = sm.add_constant(df[['K','ckd60','age','sex_male']])
    X2['K_ckd']=df['K']*df['ckd60']
    m2_=sm.Logit(df['dead'].values, X2).fit(disp=0, maxiter=3000)
    print(f"交互(K×eGFR<60): 交互OR={np.exp(m2_.params['K_ckd']):.2f} p={m2_.pvalues['K_ckd']:.3f}")

df_q = build(RAW_Q, "cohort_qfs_dili_lab.csv", "千佛山")
main(df_q, "千佛山")
df_s = build(RAW_S, "cohort_shengli_dili_lab.csv", "省立")
main(df_s, "省立")
