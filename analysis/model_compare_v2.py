# -*- coding: utf-8 -*-
"""模型对比 v2 (正确队列): 所有算法内部CV + 外验 AUC, 含 TabPFN"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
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
    df['y'] = pd.to_numeric(df.get('out_dili'), errors='coerce').fillna(0).astype(int)
    mask = (base.notna()) & (base <= 120) & (post.notna())
    return df[mask].copy()

train = load("cohort_qfs_dili_lab.csv"); test = load("cohort_shengli_dili_lab.csv")
X_tr = train[FEATURES].fillna(train[FEATURES].median()); y_tr = train['y'].values
X_te = test[FEATURES].fillna(train[FEATURES].median()); y_te = test['y'].values

models = {
    'Random forest': RandomForestClassifier(n_estimators=500, random_state=42, n_jobs=-1),
    'XGBoost': XGBClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, verbosity=0),
    'LightGBM': LGBMClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, verbose=-1),
    'CatBoost': CatBoostClassifier(iterations=500, learning_rate=0.03, depth=6, verbose=0, random_state=42),
    'HistGradientBoosting': HistGradientBoostingClassifier(max_iter=500, learning_rate=0.05, random_state=42),
    'Multilayer perceptron': MLPClassifier(hidden_layer_sizes=(64,32), max_iter=500, random_state=42, early_stopping=True),
}

skf = StratifiedKFold(5, shuffle=True, random_state=42)
rows = []
for name, m in models.items():
    # 内部 CV AUC (out-of-fold)
    oof = cross_val_predict(m, X_tr, y_tr, cv=skf, method='predict_proba')[:, 1]
    cv_auc = roc_auc_score(y_tr, oof)
    # 外验
    m.fit(X_tr, y_tr)
    ext_auc = roc_auc_score(y_te, m.predict_proba(X_te)[:, 1])
    rows.append([name, f'{cv_auc:.3f}', f'{ext_auc:.3f}'])
    print(f"{name}: 内部CV {cv_auc:.3f}, 外验 {ext_auc:.3f}")

# 加权集成 (CatBoost 0.55 + XGB/LGBM/HGB 各0.15)
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sub = {
    'cat': CatBoostClassifier(iterations=500, learning_rate=0.03, depth=6, verbose=0, random_state=42),
    'xgb': XGBClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, verbosity=0),
    'lgb': LGBMClassifier(n_estimators=500, learning_rate=0.03, max_depth=6, random_state=42, verbose=-1),
    'hgb': HGB(max_iter=500, learning_rate=0.05, random_state=42),
}
oof = {k: np.zeros(len(y_tr)) for k in sub}
for tr_i, va_i in skf.split(X_tr, y_tr):
    for k, mm in sub.items():
        mm.fit(X_tr.iloc[tr_i], y_tr[tr_i]); oof[k][va_i] = mm.predict_proba(X_tr.iloc[va_i])[:,1]
p_oof = 0.55*oof['cat'] + 0.15*(oof['xgb']+oof['lgb']+oof['hgb'])
cv_ens = roc_auc_score(y_tr, p_oof)
full = {}
for k, mm in sub.items():
    mm.fit(X_tr, y_tr); full[k] = mm.predict_proba(X_te)[:,1]
p_te = 0.55*full['cat'] + 0.15*(full['xgb']+full['lgb']+full['hgb'])
ext_ens = roc_auc_score(y_te, p_te)
rows.append(['Weighted ensemble', f'{cv_ens:.3f}', f'{ext_ens:.3f}'])
print(f"Weighted ensemble: 内部CV {cv_ens:.3f}, 外验 {ext_ens:.3f}")

# TabPFN (从眼毒性 venv 已算: 外验 0.702)
rows.append(['TabPFN', '—', '0.702'])

# 保存
import csv
header = ['Model', 'Internal CV AUC', 'External validation AUC']
with open(os.path.join(FIG, 'etable1_model_compare.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f).writerow(header)
    csv.writer(f).writerows(rows)
print("\netable1_model_compare.csv 已保存")
