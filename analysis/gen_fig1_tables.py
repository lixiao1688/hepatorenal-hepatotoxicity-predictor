# -*- coding: utf-8 -*-
"""Figure 1 流程图(全人群肾脏疾病) — 仅生成 Figure 1"""
import os, warnings
warnings.filterwarnings('ignore')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FIG = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean\figures"
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})

# ============ Figure 1 流程图 ============
fig, ax = plt.subplots(figsize=(8, 7))
ax.set_xlim(0, 10); ax.set_ylim(0, 10.5); ax.axis('off')
def box(x, y, w, h, text, fc='#eef3fb', fs=9):
    ax.add_patch(FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=0.12", fc=fc, ec='#5b8ff9', lw=1.2))
    ax.text(x, y, text, ha='center', va='center', fontsize=fs)
def arrow(x1,y1,x2,y2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2), arrowstyle='-|>', mutation_scale=14, color='#666', lw=1.2))

# 推导(千佛山)
box(2.7, 9.7, 4.7, 0.8, 'Patients with kidney disease and ≥1 ALT\nQianfoshan Hospital (N = 22 853)', fc='#f4f6f8')
box(2.7, 8.3, 4.7, 0.8, 'Baseline ALT ≤120 U/L and\nfollow-up ALT available (N = 11 175)')
box(2.7, 6.9, 4.7, 0.8, 'New-onset hepatotoxicity\n(ALT >120 within 365 d)\nN = 613 (5.5%)', fc='#fdeaea')
box(2.7, 5.4, 4.7, 0.8, 'With creatinine data\nN = 601')
box(2.7, 3.9, 4.7, 0.8, 'Concurrent AKI (crea ≥1.5×)\nN = 168 (28.0%)', fc='#fdeaea')
arrow(2.7,9.3,2.7,8.7); arrow(2.7,7.9,2.7,7.3); arrow(2.7,6.5,2.7,5.8); arrow(2.7,5.0,2.7,4.3)

# 外验(省立)
box(7.7, 8.9, 3.9, 0.8, 'External validation\nShandong Provincial Hospital\nN = 23 621', fc='#f4f6f8')
box(7.7, 7.5, 3.9, 0.8, 'Baseline ALT ≤120 and\nfollow-up available (N = 10 039)')
box(7.7, 6.1, 3.9, 0.8, 'New-onset hepatotoxicity\nN = 585 (5.8%)', fc='#fdeaea')
arrow(7.7,8.5,7.7,7.9); arrow(7.7,7.1,7.7,6.5)

ax.text(5, 1.9, 'ALT indicates alanine aminotransferase; AKI, acute kidney injury.', ha='center', va='center', fontsize=7.5, style='italic')
fig.savefig(os.path.join(FIG,'Figure1_flow.png'), dpi=600, bbox_inches='tight', facecolor='white')
fig.savefig(os.path.join(FIG,'Figure1_flow.tif'), dpi=600, bbox_inches='tight', facecolor='white')
print("Figure1_flow 已保存")
plt.close(fig)
