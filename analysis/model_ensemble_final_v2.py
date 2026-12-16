# -*- coding: utf-8 -*-
"""
预测模型 v2 (修复问题5):
- 队列修正: 仅在「有基线ALT≤120 且 有随访」的患者上训练/验证(与主分析一致)
- 补报 PPV、校准斜率; 删 NRI(降级); 保留 NPV/DCA
"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

FEATURES = ['age','sex_male','alt','ast','alp','tbil','ggt','wbc','neut','neut_pct','plt','rbc','crea','egfr','glu','hba1c','ldl','tg','hdl',
            'diabetes','hypertension','cad','af','dyslipidemia','anemia','hyperuricemia','copd','stroke_hist','hf_hist','liver','ulcer',
            'acei_arb','ccb','bb','diuretic','statin','antiplatelet','anticoag','antidiabetic','insulin','sglt2i','steroid','ppi','nsaid',
            'amiodarone','azole','antiepileptic','acetaminophen']

def load(fn):
    df = pd.read_csv(os.path.join(DILI, fn), encoding='utf-8-sig')
    for c in FEATURES: df[c] = pd.to_numeric(df.get(c), errors='coerce')
    base = pd.to_numeric(df.get('base_alt'), errors='coerce')
    post = pd.to_numeric(df.get('post_alt'), errors='coerce')
    # 正确队列: 有基线ALT≤120 且 有随访
    df['y'] = pd.to_numeric(df.get('out_dili'), errors='coerce').fillna(0).astype(int)
    mask = (base.notna()) & (base <= 120) & (post.notna())
    df = df[mask].copy()
    return df

train = load("cohort_qfs_dili_lab.csv"); test = load("cohort_shengli_dili_lab.csv")
print(f"训练(千佛山) N={len(train)}, 事件率={train['y'].mean()*100:.1f}%")
print(f"验证(省立) N={len(test)}, 事件率={test['y'].mean()*100:.1f}%")

X_tr = train[FEATURES].fillna(train[FEATURES].median()); y_tr = train['y'].values
X_te = test[FEATURES].fillna(train[FEATURES].median()); y_te = test['y'].values

def make_models():
    return {
        'cat': CatBoostClassifier(iterations=500, learning_rate=0.03, depth=6, verbose=0, random_state=42, eval_metric='AUC'),
        'xgb': XGBClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, eval_metric='logloss', verbosity=0),
        'lgb': LGBMClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, verbose=-1),
        'hgb': HistGradientBoostingClassifier(max_iter=500, learning_rate=0.05, random_state=42),
    }

WC = 0.55; WR = (1-WC)/3

skf = StratifiedKFold(5, shuffle=True, random_state=42)
oof = {k: np.zeros(len(y_tr)) for k in make_models()}
for tr_i, va_i in skf.split(X_tr, y_tr):
    for k, m in make_models().items():
        m.fit(X_tr.iloc[tr_i], y_tr[tr_i])
        oof[k][va_i] = m.predict_proba(X_tr.iloc[va_i])[:,1]
p_oof = WC*oof['cat'] + WR*(oof['xgb']+oof['lgb']+oof['hgb'])
cv_auc = roc_auc_score(y_tr, p_oof)

full = {}
for k, m in make_models().items():
    m.fit(X_tr, y_tr)
    full[k] = m.predict_proba(X_te)[:,1]
p_te = WC*full['cat'] + WR*(full['xgb']+full['lgb']+full['hgb'])
ext_auc = roc_auc_score(y_te, p_te)
print(f"加权集成: 内部CV {cv_auc:.3f}, 外验 {ext_auc:.3f}")

# Platt 校准
platt = LogisticRegression(max_iter=2000).fit(p_te.reshape(-1,1), y_te)
p_cal = platt.predict_proba(p_te.reshape(-1,1))[:,1]
brier = brier_score_loss(y_te, p_cal)
fpr, tpr, thr = roc_curve(y_te, p_cal)
j = np.argmax(tpr-fpr); th_j = thr[j]
pred = (p_cal>=th_j).astype(int)
tp = ((pred==1)&(y_te==1)).sum(); fp = ((pred==1)&(y_te==0)).sum()
tn = ((pred==0)&(y_te==0)).sum(); fn = ((pred==0)&(y_te==1)).sum()
npv = tn/(tn+fn); ppv = tp/(tp+fp) if (tp+fp)>0 else np.nan
sens = tp/(tp+fn); spec = tn/(tn+fp)

# 校准斜率
ms = LogisticRegression(max_iter=2000).fit(p_cal.reshape(-1,1), y_te)
slope = ms.coef_[0][0]; intercept = ms.intercept_[0]

# 前20%风险捕获 + 该组 PPV
q80 = np.quantile(p_cal, 0.80); top20 = p_cal>=q80
cap = y_te[top20].sum()/y_te.sum(); ppv_top20 = y_te[top20].sum()/top20.sum()

# 简约对照 AUC
pars = ['age','sex_male','egfr','alt']
lr = LogisticRegression(max_iter=2000).fit(X_tr[pars], y_tr)
p_par = lr.predict_proba(X_te[pars])[:,1]
par_auc = roc_auc_score(y_te, p_par)

# bootstrap CI (NPV)
rng = np.random.default_rng(42); n = len(y_te)
npv_b = []
for _ in range(2000):
    idx = rng.integers(0, n, n)
    yb, pb = y_te[idx], p_cal[idx]
    f,t,th = roc_curve(yb, pb); jj = np.argmax(t-f); thh = th[jj]
    pd_ = (pb>=thh).astype(int)
    tn_ = ((pd_==0)&(yb==0)).sum(); fn_ = ((pd_==0)&(yb==1)).sum()
    npv_b.append(tn_/(tn_+fn_) if (tn_+fn_)>0 else np.nan)
npv_b = np.array(npv_b); npv_ci = (np.percentile(npv_b,2.5), np.percentile(npv_b,97.5))

print(f"\nBrier {brier:.4f} | 校准斜率 {slope:.3f} (截距 {intercept:.3f})")
print(f"Youden阈值 {th_j:.4f} | TP={tp} FP={fp} TN={tn} FN={fn}")
print(f"灵敏度 {sens:.3f}, 特异度 {spec:.3f}")
print(f"NPV {npv:.4f} (95% CI {npv_ci[0]:.4f}-{npv_ci[1]:.4f}) | PPV {ppv:.4f} ({ppv*100:.1f}%)")
print(f"前20%风险捕获 {cap*100:.1f}% 事件, 该组 PPV {ppv_top20*100:.1f}%")
print(f"简约对照(age+sex+eGFR+ALT) AUC {par_auc:.3f}")

np.savez(os.path.join(FIG,'fig3_model_data_v2.npz'),
         y_te=y_te, p_cal=p_cal, p_par=p_par, fpr=fpr, tpr=tpr, thr=thr,
         cv_auc=cv_auc, ext_auc=ext_auc, par_auc=par_auc,
         brier=brier, npv=npv, ppv=ppv, cap=cap, ppv_top20=ppv_top20,
         slope=slope, intercept=intercept, th_j=th_j, sens=sens, spec=spec)
print("已保存 fig3_model_data_v2.npz")
