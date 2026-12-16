# -*- coding: utf-8 -*-
"""升级包 D: 预测肝毒患者死亡 (换模型目标)
千佛山训练+内部CV, 省立外验; 全算法对比 + 加权集成 + Platt校准 + 决策曲线"""
import pandas as pd, numpy as np, os, warnings, pickle
warnings.filterwarnings('ignore')
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier
import statsmodels.api as sm

DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")

# ============ 数据准备 ============
def load(tag):
    df = pd.read_csv(os.path.join(FIG, f'hepatorenal_allpop_{tag}_v4.csv'), encoding='utf-8-sig')
    df['aki_stage'] = 0
    df.loc[df['ratio']>=1.5, 'aki_stage'] = 1
    df.loc[df['ratio']>=2.0, 'aki_stage'] = 2
    df.loc[df['ratio']>=3.0, 'aki_stage'] = 3
    return df

feats = ['age','sex_male','egfr','alt','ast','tbil','wbc','diabetes','cad','af','hf_hist','liver','copd','anemia',
         'K','aki_stage','pre_icu','pre_sepsis']

dfq = load('千佛山'); dfs = load('省立')
def prep(d):
    X = d[[f for f in feats if f in d.columns]].copy()
    for c in X.columns: X[c] = pd.to_numeric(X[c], errors='coerce')
    return X.fillna(X.median()).values, d['dead'].values
Xq, yq = prep(dfq); Xs, ys = prep(dfs)
print(f"千佛山 N={len(Xq)} 死亡 {yq.sum()}; 省立 N={len(Xs)} 死亡 {ys.sum()}")

# ============ 算法定义 ============
def get_models(seed=42):
    return {
        'Logistic': LogisticRegression(max_iter=3000),
        'RandomForest': RandomForestClassifier(n_estimators=500, random_state=seed),
        'GradientBoosting': GradientBoostingClassifier(n_estimators=300, random_state=seed),
        'XGBoost': XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4, subsample=0.8, random_state=seed, eval_metric='logloss'),
        'LightGBM': LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, random_state=seed, verbose=-1),
        'CatBoost': CatBoostClassifier(iterations=300, learning_rate=0.05, depth=5, random_seed=seed, verbose=0),
        'HistGB': HistGradientBoostingClassifier(max_iter=300, random_state=seed),
        'MLP': MLPClassifier(hidden_layer_sizes=(64,32), max_iter=800, random_state=seed),
    }

# ============ 嵌套 CV (内部5折) + 外验 ============
results = {}
oof = np.zeros((len(Xq), len(get_models())))
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

for mi, (name, clf) in enumerate(get_models().items()):
    for tr, va in skf.split(Xq, yq):
        m = get_models()[name]
        m.fit(Xq[tr], yq[tr])
        oof[va, mi] = m.predict_proba(Xq[va])[:,1]
    auc_cv = roc_auc_score(yq, oof[:,mi])
    # 全量训练 + 外验
    m = get_models()[name]
    m.fit(Xq, yq)
    ext = m.predict_proba(Xs)[:,1]
    auc_ext = roc_auc_score(ys, ext)
    results[name] = dict(cv=auc_cv, ext=auc_ext, ext_pred=ext)
    print(f"{name:18s}: 内部CV AUC={auc_cv:.3f}, 省立外验 AUC={auc_ext:.3f}")

# ============ 加权集成 (内部CV权重) ============
names = list(results.keys())
from sklearn.metrics import log_loss
# 用各模型 OOF 的 AUC 作为权重
w = np.array([results[n]['cv'] for n in names])
w = np.maximum(w - 0.5, 0.01)  # 减去0.5(随机)作为权重
w = w / w.sum()
print(f"\n集成权重: " + ", ".join(f"{n}={wi:.3f}" for n, wi in zip(names, w)))
ens_oof = (oof * w).sum(axis=1)
ens_auc_cv = roc_auc_score(yq, ens_oof)
# 外验集成（各模型外验预测的加权平均）
ens_ext = np.zeros(len(Xs))
for n, wi in zip(names, w):
    ens_ext += wi * results[n]['ext_pred']
ens_auc_ext = roc_auc_score(ys, ens_ext)
print(f"\n加权集成: 内部CV AUC={ens_auc_cv:.3f}, 省立外验 AUC={ens_auc_ext:.3f}")

# ============ Platt 校准 (集成) ============
def platt_fit(p, y):
    eps = 1e-6
    lp = np.log(np.clip(p, eps, 1-eps)/(1-np.clip(p, eps, 1-eps)))
    X = sm.add_constant(lp)
    m = sm.Logit(y, X).fit(disp=0)
    return m.params[0], m.params[1]

def platt_apply(p, a, b):
    eps = 1e-6
    lp = np.log(np.clip(p, eps, 1-eps)/(1-np.clip(p, eps, 1-eps)))
    return 1/(1+np.exp(-(a + b*lp)))

a, b = platt_fit(ens_oof, yq)
ens_ext_cal = platt_apply(ens_ext, a, b)
# 校准后模型的校准斜率
a2, b2 = platt_fit(ens_ext_cal, ys)
brier = brier_score_loss(ys, ens_ext_cal)
print(f"\n=== 校准 (Platt) ===")
print(f"Platt 参数: a={a:.3f}, b={b:.3f}")
print(f"校准后外验校准斜率 = {b2:.3f} (接近1为良好)")
print(f"外验 Brier = {brier:.4f}")

# ============ 阈值指标 (Youden) ============
fpr, tpr, thr = roc_curve(ys, ens_ext_cal)
j = tpr - fpr
th_best = thr[np.argmax(j)]
pred = (ens_ext_cal >= th_best).astype(int)
tn, fp, fn, tp = ((pred==0)&(ys==0)).sum(), ((pred==1)&(ys==0)).sum(), ((pred==0)&(ys==1)).sum(), ((pred==1)&(ys==1)).sum()
npv = tn/(tn+fn); ppv = tp/(tp+fp); sens = tp/(tp+fn); spec = tn/(tn+fp)
print(f"\n=== Youden 阈值 {th_best:.3f} ===")
print(f"NPV={npv:.3f}, PPV={ppv:.3f}, Sens={sens:.3f}, Spec={spec:.3f}")

# ============ 决策曲线 (DCA) ============
def net_benefit(y, p, th):
    pred = (p >= th).astype(int)
    tp = ((pred==1)&(y==1)).sum(); fp = ((pred==1)&(y==0)).sum()
    n = len(y)
    return tp/n - fp/n * (th/(1-th))

ths = np.arange(0.05, 0.51, 0.05)
dca = []
for th in ths:
    nb_model = net_benefit(ys, ens_ext_cal, th)
    nb_all = net_benefit(ys, np.ones(len(ys)), th)  # 全部治疗
    nb_none = 0
    dca.append((round(th,2), round(nb_model,4), round(nb_all,4), round(nb_none,4)))
print(f"\n=== 决策曲线 (省立外验) ===")
print(f"{'阈值':>6} {'模型净收益':>10} {'全治疗净收益':>12} {'全不治净收益':>12}")
for th, m, al, no in dca:
    print(f"{th:>6.2f} {m:>10.4f} {al:>12.4f} {no:>12.4f}")

# ============ 保存 ============
np.savez(os.path.join(FIG, 'death_model_data.npz'),
         ens_auc_cv=ens_auc_cv, ens_auc_ext=ens_auc_ext,
         ext_cal=ens_ext_cal, ys=ys, thr_best=th_best,
         npv=npv, ppv=ppv, brier=brier, cal_slope=b2,
         fpr=fpr, tpr=tpr, thr=thr, dca=np.array(dca))
# 保存权重 + 各模型外验 AUC
with open(os.path.join(FIG, 'death_model_weights.csv'), 'w', encoding='utf-8-sig') as f:
    f.write("model,cv_auc,ext_auc,weight\n")
    for n in names:
        f.write(f"{n},{results[n]['cv']:.4f},{results[n]['ext']:.4f},{w[names.index(n)]:.4f}\n")
print("\n已保存 death_model_data.npz + death_model_weights.csv")
