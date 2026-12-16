# -*- coding: utf-8 -*-
"""训练死亡预测集成模型 + 保存 pkl 到 deployment (升级包 D)"""
import pandas as pd, numpy as np, os, warnings, joblib
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")
DEP = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\deployment"

feats = ['age','sex_male','egfr','alt','ast','tbil','wbc','diabetes','cad','af','hf_hist','liver','copd','anemia',
         'K','aki_stage','pre_icu','pre_sepsis']

def load(tag):
    df = pd.read_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v4.csv'), encoding='utf-8-sig')
    df['aki_stage'] = 0
    df.loc[df['ratio']>=1.5,'aki_stage']=1
    df.loc[df['ratio']>=2.0,'aki_stage']=2
    df.loc[df['ratio']>=3.0,'aki_stage']=3
    return df

dfq = load('千佛山'); dfs = load('省立')
def prep(d):
    X = d[[f for f in feats if f in d.columns]].copy()
    for c in X.columns: X[c]=pd.to_numeric(X[c],errors='coerce')
    return X, d['dead'].values
Xq, yq = prep(dfq); Xs, ys = prep(dfs)
med = Xq.median()
Xq_f = Xq.fillna(med); Xs_f = Xs.fillna(med)

def get_models():
    return {
        'catboost': CatBoostClassifier(iterations=300, learning_rate=0.05, depth=5, random_seed=42, verbose=0),
        'xgboost': XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4, subsample=0.8, random_state=42, eval_metric='logloss'),
        'lightgbm': LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, random_state=42, verbose=-1),
        'histgb': HistGradientBoostingClassifier(max_iter=300, random_state=42),
    }

# CV 权重
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
names = list(get_models().keys())
oof = {n: np.zeros(len(Xq_f)) for n in names}
for n, clf in get_models().items():
    for tr, va in skf.split(Xq_f, yq):
        m = get_models()[n]
        m.fit(Xq_f.iloc[tr], yq[tr])
        oof[n][va] = m.predict_proba(Xq_f.iloc[va])[:,1]
cv_aucs = {n: roc_auc_score(yq, oof[n]) for n in names}
w = np.array([cv_aucs[n] for n in names])
w = np.maximum(w - 0.5, 0.01); w = w / w.sum()
weights = dict(zip(names, w))
print("CV AUC:", {n: round(cv_aucs[n],3) for n in names})
print("权重:", {n: round(weights[n],3) for n in names})

# 全量训练 + 外验
models = {}
for n in names:
    m = get_models()[n]
    m.fit(Xq_f, yq)
    models[n] = m
    joblib.dump(m, os.path.join(DEP, f"model_{n}.pkl"))

# 集成外验
ens_ext = np.zeros(len(Xs_f))
for n in names:
    ens_ext += weights[n] * models[n].predict_proba(Xs_f)[:,1]
ens_auc = roc_auc_score(ys, ens_ext)
print(f"\n集成外验 AUC = {ens_auc:.3f}")

# 保存 meta
meta = {'features': feats, 'median': med.to_dict(), 'weights': weights,
        'auc_cv': {n: float(cv_aucs[n]) for n in names}, 'auc_ext': float(ens_auc)}
joblib.dump(meta, os.path.join(DEP, "ensemble_meta.pkl"))
print("已保存模型 pkl + ensemble_meta.pkl 到 deployment")
print(f"特征: {feats}")
