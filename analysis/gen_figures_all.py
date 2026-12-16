# -*- coding: utf-8 -*-
"""
图表生成: Table 1 基线特征 + Figure 1 流程图 + Figure 2 森林图 + Figure 3 模型图
输出 300dpi PNG + TIF 到 figures/
"""
import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
from scipy.stats import fisher_exact, mannwhitneyu
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\CKD数据"
DILI = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean"
FIG = os.path.join(DILI, "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.linewidth':0.8})

def save(fig, name):
    fig.savefig(os.path.join(FIG, name+'.png'), dpi=600, bbox_inches='tight', facecolor='white')
    fig.savefig(os.path.join(FIG, name+'.tif'), dpi=600, bbox_inches='tight', facecolor='white')
    print(f"已保存 {name}.png / {name}.tif")
    plt.close(fig)

# ============ Table 1 基线特征 (CKD队列 322例, H+K 125 vs H alone 197) ============
hk_df = pd.read_csv(os.path.join(FIG, 'hepatorenal_allpop_千佛山_v4.csv'), encoding='utf-8-sig')
cont = ['age','alt','ast','ggt','tbil','egfr','wbc','neut_pct','rbc','glu']
cat = ['sex_male','hypertension','diabetes','cad','af','hf_hist','anemia','copd','liver','amiodarone','statin','nsaid','acei_arb','diuretic','antiplatelet','anticoag','pre_icu','pre_sepsis']
labels = {'age':'Age, median (IQR), y','sex_male':'Male','alt':'ALT, U/L','ast':'AST, U/L','ggt':'GGT, U/L',
 'tbil':'Total bilirubin, μmol/L','egfr':'eGFR, mL/min/1.73 m²','wbc':'WBC, ×10⁹/L','neut_pct':'Neutrophil, %',
 'rbc':'RBC, ×10¹²/L','glu':'Glucose, mmol/L','hypertension':'Hypertension','diabetes':'Diabetes',
 'cad':'Coronary artery disease','af':'Atrial fibrillation','hf_hist':'Heart failure','anemia':'Anemia',
 'copd':'COPD','liver':'Liver disease','amiodarone':'Amiodarone','statin':'Statin','nsaid':'NSAID',
 'acei_arb':'ACEI/ARB','diuretic':'Diuretic','antiplatelet':'Antiplatelet','anticoag':'Anticoagulant','pre_icu':'Pre-event ICU admission','pre_sepsis':'Pre-event sepsis'}
hk = hk_df[hk_df['K']==1]; ha = hk_df[hk_df['K']==0]
rows=[]
for v in cont+cat:
    if v not in hk_df.columns: continue
    if v in cont:
        m1,q1,q3 = hk[v].median(),hk[v].quantile(.25),hk[v].quantile(.75)
        m0,q10,q30 = ha[v].median(),ha[v].quantile(.25),ha[v].quantile(.75)
        p = mannwhitneyu(hk[v].dropna(),ha[v].dropna())[1]
        if v == 'neut_pct':  # 0-1 比例转百分比
            m1,q1,q3 = m1*100,q1*100,q3*100
            m0,q10,q30 = m0*100,q10*100,q30*100
        rows.append(dict(Characteristic=labels[v], HK=f"{m1:.0f} ({q1:.0f}-{q3:.0f})", HA=f"{m0:.0f} ({q10:.0f}-{q30:.0f})", P=p))
    else:
        n1,N1 = hk[v].sum(),hk[v].notna().sum(); n0,N0 = ha[v].sum(),ha[v].notna().sum()
        p = fisher_exact([[n1,N1-n1],[n0,N0-n0]])[1]
        rows.append(dict(Characteristic=labels[v], HK=f"{n1} ({n1/N1*100:.1f})", HA=f"{n0} ({n0/N0*100:.1f})", P=p))
t1 = pd.DataFrame(rows)
t1.to_csv(os.path.join(FIG,'table1_baseline_ckd.csv'), index=False, encoding='utf-8-sig')
print("Table 1 已保存 (table1_baseline_ckd.csv)")

# ============ Figure 2 森林图 ============
forest = [
    ("Overall, crude", 3.82, 2.59, 5.64),
    ("Overall, adjusted (12 covariates)", 3.21, 2.09, 4.95),
    ("Overall, severity-adjusted (14 covariates)", 3.02, 1.95, 4.68),
    ("eGFR ≥90", 10.36, 4.74, 22.66),
    ("eGFR 60-89", 2.02, 0.91, 4.46),
    ("eGFR <60", 2.64, 1.50, 4.65),
    ("External validation, crude", 5.15, 2.70, 9.80),
    ("External validation, adjusted", 3.12, 1.44, 6.75),
]
fig, ax = plt.subplots(figsize=(7, 4.6))
ys = np.arange(len(forest))[::-1]
for i,(name,o,lo,hi) in enumerate(forest):
    y = ys[i]
    ax.plot([lo,hi],[y,y], color='#666', lw=1.2, zorder=2)
    ax.plot(o,y,'o', color='#c0392b', markersize=7, zorder=3)
ax.axvline(1, color='#333', lw=1, ls='--')
ax.set_yticks(ys); ax.set_yticklabels([f[0] for f in forest], fontsize=10)
ax.set_xlabel('Odds ratio for mortality (95% CI)', fontsize=11)
ax.set_xscale('log')
ax.set_xlim(1, 80)
ax.set_xticks([1, 3, 5, 10, 20, 40, 80])
ax.set_xticklabels(['1','3','5','10','20','40','80'])
ax.spines[['top','right']].set_visible(False)
ax.set_title('Concurrent AKI and mortality in kidney disease', fontsize=12, fontweight='bold')
save(fig, 'Figure2_forest')

# ============ Figure 3 模型图 (4面板) ============
d = np.load(os.path.join(FIG,'fig3_model_data_v2.npz'))
y_te, p_cal, p_par = d['y_te'], d['p_cal'], d['p_par']
p_te = p_cal
fpr, tpr = d['fpr'], d['tpr']
ext_auc, par_auc = float(d['ext_auc']), float(d['par_auc'])
imp = pd.read_csv(os.path.join(FIG,'fig3_importance.csv'), index_col=0).iloc[:,0]

fig, axes = plt.subplots(2, 2, figsize=(9, 7.5))
# A: ROC
from sklearn.metrics import roc_curve as rc, roc_auc_score
fpr_p, tpr_p, _ = rc(y_te, p_par)
ax = axes[0,0]
ax.plot(fpr, tpr, color='#c0392b', lw=2, label=f'Weighted ensemble (AUC {ext_auc:.2f})')
ax.plot(fpr_p, tpr_p, color='#888', lw=1.5, ls='--', label=f'Parsimonious (AUC {par_auc:.2f})')
ax.plot([0,1],[0,1], color='#999', lw=1, ls=':')
ax.set_xlabel('1 - Specificity'); ax.set_ylabel('Sensitivity')
ax.set_title('A. External validation ROC', fontsize=11, fontweight='bold')
ax.legend(loc='lower right', fontsize=8); ax.set_xlim(0,1); ax.set_ylim(0,1)

# B: 校准曲线
ax = axes[0,1]
bins = np.quantile(p_cal, np.linspace(0,1,11))
obs=[]; pred=[]
for i in range(10):
    m = (p_cal>=bins[i])&(p_cal<bins[i+1])
    if m.sum()>5:
        obs.append(y_te[m].mean()); pred.append(p_cal[m].mean())
ax.plot([0,max(pred)+0.02],[0,max(pred)+0.02], color='#999', lw=1, ls='--')
ax.plot(pred, obs, 'o-', color='#c0392b', lw=2, markersize=5)
ax.set_xlabel('Predicted probability'); ax.set_ylabel('Observed frequency')
ax.set_title('B. Calibration (after Platt)', fontsize=11, fontweight='bold')

# C: 特征重要性 Top 12
ax = axes[1,0]
top = imp.head(12)[::-1]
ax.barh(range(len(top)), top.values, color='#5b8ff9', height=0.6)
ax.set_yticks(range(len(top))); ax.set_yticklabels(top.index, fontsize=8)
ax.set_xlabel('Feature importance'); ax.set_title('C. Top predictors', fontsize=11, fontweight='bold')
ax.spines[['top','right']].set_visible(False)

# D: 浓缩曲线
ax = axes[1,1]
thr_sorted = np.sort(p_cal)[::-1]
n = len(thr_sorted); n_ev = int(y_te.sum())
cap = []; x = np.linspace(0.05,1,20)
for q in x:
    k = int(n*q); cap.append(y_te[np.argsort(-p_cal)[:k]].sum()/n_ev*100)
ax.plot(x*100, cap, color='#c0392b', lw=2)
ax.plot([0,100],[0,100], color='#999', lw=1, ls='--')
ax.axvline(20, color='#666', lw=1, ls=':')
ax.set_xlabel('Top % of predicted risk'); ax.set_ylabel('Events captured, %')
ax.set_title('D. Concentration of events', fontsize=11, fontweight='bold')
ax.set_xlim(0,100); ax.set_ylim(0,100)
fig.tight_layout()
save(fig, 'Figure3_model')

print("\n图表生成完成。")
