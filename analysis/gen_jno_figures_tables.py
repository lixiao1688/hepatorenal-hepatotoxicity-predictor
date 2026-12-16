# -*- coding: utf-8 -*-
"""按 JNO 要求整理: 正文图表(Table1-2 + Figure1-3) 与 补充材料(eTable1-7 + eFigure1-2) 分开"""
import os, csv, warnings
warnings.filterwarnings('ignore')
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

FIG = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\data_clean\figures"
OUT = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\1-JAMA network open-20261215"

def read_csv(fn):
    with open(os.path.join(FIG, fn), encoding='utf-8-sig') as f:
        return list(csv.reader(f))

def new_doc():
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'; style.font.size = Pt(10)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return doc

def add_table(doc, title, data):
    doc.add_heading(title, level=1)
    t = doc.add_table(rows=1, cols=len(data[0]))
    t.style = 'Table Grid'
    for j, h in enumerate(data[0]):
        t.rows[0].cells[j].text = h
        for p in t.rows[0].cells[j].paragraphs:
            for r in p.runs: r.font.bold = True; r.font.size = Pt(9)
    for row in data[1:]:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = v
            for p in cells[j].paragraphs:
                for r in p.runs: r.font.size = Pt(9)
    doc.add_paragraph()

def fmt_p(p):
    try: p = float(p)
    except: return p
    if p < 0.001: return '<.001'
    if p < 0.01: return f'{p:.3f}'
    return f'{p:.2f}'

# ============ 正文 Tables (Table 1-2) ============
doc_main = new_doc()
t1 = read_csv('table1_baseline_ckd.csv')
t1 = [[r[0], r[1], r[2], fmt_p(r[3])] for r in t1]
t1[0] = ['Characteristic', 'H+K (n = 168)', 'H alone (n = 433)', 'P value']
add_table(doc_main, 'Table 1. Baseline Characteristics of Patients With New-Onset Hepatotoxicity, Stratified by Concurrent AKI', t1)
t2 = read_csv('table2_results.csv')
add_table(doc_main, 'Table 2. Association of Concurrent AKI With Mortality, Overall and by eGFR Stratum', t2)
note2 = doc_main.add_paragraph()
r2 = note2.add_run('Note: Three patients with missing eGFR were excluded from the eGFR-stratum-specific analyses (2 with concurrent AKI and 1 with hepatotoxicity alone).')
r2.font.size = Pt(8); r2.italic = True
cp = doc_main.core_properties; cp.author = 'Lixiao'; cp.last_modified_by = 'Lixiao'
doc_main.save(os.path.join(OUT, 'Tables_JNO.docx'))
print("Tables_JNO.docx (正文 Table 1-2) 已保存")

# ============ 补充 eTables (eTable 1-9，按文中首次出现次序编号) ============
doc_sup = new_doc()
# eTable 1 编码明细（方法段研究人群）
et8 = [
    ['ICD-10 code', 'Diagnosis category', 'Qianfoshan, n', 'Shengli, n'],
    ['Unspecified', 'Diagnosis label references the kidney (code missing)', '24,333', '29,939'],
    ['N28', 'Renal cyst / other disorders of kidney and ureter', '10,726', '5,615'],
    ['N18', 'Chronic kidney disease', '4,597', '5,569'],
    ['N20', 'Calculus of kidney and ureter', '2,872', '4,229'],
    ['N19', 'Unspecified kidney failure', '2,087', '4,028'],
    ['N13', 'Hydronephrosis', '1,690', '4,663'],
    ['E11', 'Type 2 diabetes with renal complications', '1,368', '281'],
    ['N39', 'Urinary tract infection', '1,346', '960'],
    ['E27', 'Adrenal gland disorders', '1,304', '1,632'],
    ['Z94', 'Kidney transplant status', '950', '300'],
    ['N17', 'Acute kidney failure', '844', '515'],
    ['N04', 'Nephrotic syndrome', '623', '3,989'],
    ['N03', 'Chronic nephritic syndrome', '484', '2,425'],
    ['C64', 'Malignant neoplasm of kidney', '411', '2,410'],
    ['Q61', 'Polycystic kidney disease', '246', '777'],
    ['N05', 'Unspecified nephritic syndrome (incl. membranous)', '233', '1,256'],
    ['N02', 'IgA nephropathy', '202', '1,072'],
    ['I12', 'Hypertensive kidney disease', '273', '239'],
    ['M32', 'Lupus nephritis', '213', '703'],
    ['D69', 'Henoch-Schönlein purpura nephritis', '—', '1,210'],
]
add_table(doc_sup, 'eTable 1. Kidney-Related Disease Diagnosis Codes Identified in Each Center', et8)
note = doc_sup.add_paragraph()
r = note.add_run('Note: This table lists the kidney-related disease diagnosis codes used to identify the cohort. '
                 'Patients may carry multiple codes (codes are not mutually exclusive), so the per-code patient counts do not sum to the analytic cohort size. '
                 'Codes for malignant neoplasms (category C) and adrenal disorders (e.g., E27) were retained in the identification list because their diagnostic labels reference the kidney; '
                 'patients with a prior malignancy diagnosis were subsequently excluded from the analytic cohort per the Methods.')
r.font.size = Pt(8); r.italic = True

# eTable 2 Hy's Law 敏感性
et3 = [
    ['Measure', 'Value'],
    ['Hy\'s Law events (ALT>3×ULN and TBil>2×ULN), n', '185'],
    ['Concurrent AKI, n (%)', '66 (36.7%)'],
    ['Mortality, H+K vs H alone', '58% vs 26%'],
    ['Crude OR (95% CI)', '3.80 (2.00-7.22)'],
    ['Adjusted OR (95% CI)', '5.01 (2.34-10.74)'],
    ['eGFR ≥90 OR (95% CI)', '6.60 (2.04-21.31)'],
    ['eGFR 60-89 OR (95% CI)', '1.96 (0.60-6.39)'],
    ['eGFR <60 OR (95% CI)', '4.57 (1.51-13.87)'],
]
add_table(doc_sup, 'eTable 2. Sensitivity Analysis Using Hy\'s Law Outcome', et3)

# eTable 3 AKI 分级剂量-反应
et4 = [
    ['AKI severity', 'Deaths/Total (%)', 'OR (95% CI)'],
    ['No AKI', '80/433 (18.5%)', '1.00 (reference)'],
    ['Stage 1', '25/75 (33.3%)', '2.21 (1.29-3.78)'],
    ['Stage 2', '29/49 (59.2%)', '6.40 (3.44-11.88)'],
    ['Stage 3', '24/44 (54.5%)', '5.29 (2.79-10.05)'],
]
add_table(doc_sup, 'eTable 3. Mortality by AKI Stage', et4)

# eTable 4 阴性对照
et5 = [
    ['Outcome', 'Amiodarone, n/N (%)', 'Statin, n/N (%)', 'RR'],
    ['Hepatotoxicity (ALT>3×ULN)', '112/609 (18.4%)', '65/609 (10.7%)', '1.72'],
    ['AKI (creatinine ≥1.5× baseline)', '221/638 (34.6%)', '132/638 (20.7%)', '1.67'],
]
add_table(doc_sup, 'eTable 4. Negative-Control Outcome (Amiodarone vs Statin, 1:1 matched)', et5)

# eTable 5 亚组分析
et6 = [
    ['Subgroup', 'N', 'Concurrent AKI (%)', 'Mortality H+K', 'Mortality H alone', 'OR (95% CI)', 'Interaction P'],
    ['Diabetes', '102', '33%', '47%', '35%', '1.63 (0.71-3.76)', '.06'],
    ['Non-diabetes', '499', '27%', '46%', '15%', '4.75 (3.05-7.40)', ''],
    ['Kidney transplant', '79', '20%', '12%', '13%', '0.98 (0.19-5.15)', '.06'],
    ['Non-transplant', '522', '29%', '50%', '19%', '4.14 (2.75-6.23)', ''],
]
add_table(doc_sup, 'eTable 5. Subgroup Analyses (Diabetes, Kidney Transplant)', et6)

# eTable 6 中心医院编码口径复现
et9 = [
    ['Measure', 'Hepatorenal co-toxicity (K71+N17)', 'Hepatotoxicity alone (K71)', 'OR (95% CI)', 'P'],
    ['Patients, n', '13', '223', '—', '—'],
    ['Mortality, n (%)', '4 (30.8)', '43 (19.3)', '1.86 (0.55-6.33)', '.30'],
]
add_table(doc_sup, 'eTable 6. Diagnostic-Code–Based Replication in the Central Hospital', et9)
note9 = doc_sup.add_paragraph()
r9 = note9.add_run('Note: The central hospital lacked serum biochemistry data, so hepatotoxicity and acute kidney injury were defined by diagnostic codes (K71 for drug-induced liver injury; N17 for acute kidney injury) rather than laboratory criteria. Only 13 patients carried both codes, precluding statistical inference; this analysis is descriptive and directionally consistent with the primary analysis.')
r9.font.size = Pt(8); r9.italic = True

# eTable 7 算法对比
et1 = read_csv('etable1_model_compare.csv')
add_table(doc_sup, 'eTable 7. Model Comparison (Internal CV and External Validation AUC)', et1)

# eTable 8 模型性能详表
et2 = [
    ['Measure', 'Value'],
    ['Random forest internal CV AUC', '0.790'],
    ['Random forest external validation AUC', '0.860'],
    ['Parsimonious model (age, sex, eGFR, ALT) external AUC', '0.662'],
    ['Brier score (after Platt recalibration)', '0.071'],
    ['Calibration slope', '1.20'],
    ['Calibration intercept', '-0.59'],
    ['Youden threshold', '0.172'],
    ['Negative predictive value (Youden)', '97.9%'],
    ['Sensitivity (Youden)', '84.3%'],
    ['Specificity (Youden)', '71.6%'],
]
add_table(doc_sup, 'eTable 8. Detailed Prediction Model Performance (Mortality)', et2)

# eTable 9 药物信号
et7 = [
    ['Signal', 'Design', 'Estimate (95% CI)'],
    ['Amiodarone hepatotoxicity', 'Self-controlled case series', 'IRR 5.65 (2.81-11.95)'],
    ['Amiodarone K71-coded DILI', 'Central Hospital, new-user vs statin', 'RR 5.70 (4.58% vs 0.80%)'],
    ['Azole antifungal hepatotoxicity', 'Self-controlled case series', 'IRR 2.07 (1.15-3.82)'],
]
add_table(doc_sup, 'eTable 9. Drug-Specific Hepatotoxicity Signals (SCCS and Triangulation)', et7)

cp = doc_sup.core_properties; cp.author = 'Lixiao'; cp.last_modified_by = 'Lixiao'
doc_sup.save(os.path.join(OUT, 'eTables_JNO.docx'))

# ============ 正文 Figures + 补充 eFigures ============
from pptx import Presentation
from pptx.util import Inches
from PIL import Image

def make_pptx(items, outname):
    prs = Presentation()
    prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)
    for name, title in items:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        img = os.path.join(FIG, name + '.png')
        w_px, h_px = Image.open(img).size
        w_in, h_in = w_px/600.0, h_px/600.0  # 600dpi -> 英寸
        max_w, max_h = 12.0, 6.5
        ratio = min(max_w/w_in, max_h/h_in, 1.0)
        slide.shapes.add_picture(img, Inches((13.33-w_in*ratio)/2), Inches((7.5-h_in*ratio)/2),
                                 width=Inches(w_in*ratio), height=Inches(h_in*ratio))
    prs.save(os.path.join(OUT, outname))
    print(f"{outname} 已保存 ({len(items)} 图)")

make_pptx([('Figure1_flow','Figure 1'), ('Figure2_forest','Figure 2'), ('Figure3_death_model','Figure 3')], 'Figures_JNO.pptx')
make_pptx([('eFigure_SHAP','eFigure 1. SHAP Feature Importance for Mortality Prediction'), ('eFigure_KM','eFigure 2. Kaplan-Meier Survival Curves by Co-Toxicity Status')], 'eFigures_JNO.pptx')
