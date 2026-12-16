# -*- coding: utf-8 -*-
"""TRIPOD+AI 报告清单 (docx)"""
import os
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

OUT = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\1-JAMA network open-20261215"

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Times New Roman'; style.font.size = Pt(10)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

doc.add_heading('TRIPOD+AI Checklist', level=1)
doc.add_paragraph('Association of Concurrent Acute Kidney Injury With Mortality Among Patients With Kidney Disease and Hepatotoxicity')

items = [
    ("TITLE", "1", "Identify the study as developing and/or validating a multivariable prediction model, the target population, and the outcome to be predicted.", "Title identifies the study as developing and externally validating a random forest model predicting mortality among patients with kidney disease and hepatotoxicity."),
    ("ABSTRACT", "2", "Provide a summary of objectives, study design, setting, participants, sample size, predictors, outcome, statistical analysis, results, and conclusions.", "Structured abstract reports the derivation (Qianfoshan) and external validation (Shandong Provincial) cohorts, 21,214 patients, random forest predicting mortality among patients with hepatotoxicity (AUC 0.790 internal / 0.860 external; NPV 97.9%)."),
    ("INTRODUCTION", "3a", "Explain the medical context and rationale for developing or validating the model, including whether it is for diagnosis or prognosis.", "Rationale: hepatotoxicity in patients with kidney disease is common and under-recognized; concurrent AKI markedly worsens prognosis. Model is prognostic (predicts mortality among patients who develop hepatotoxicity)."),
    ("INTRODUCTION", "3b", "Describe the target population and the intended use of the model (e.g., individual risk, risk stratification).", "Target population: patients with kidney disease. Intended use: risk stratification at baseline to guide monitoring intensity."),
    ("INTRODUCTION", "3c", "Describe the target users (clinicians, patients, researchers) and the setting.", "Clinicians (nephrology and hepatology) in tertiary hospitals."),
    ("METHODS", "4a", "Describe the study design or source of data (e.g., randomized trial, cohort, registry), separately for development and validation.", "Multicenter retrospective cohort (two tertiary hospitals in Shandong, China)."),
    ("METHODS", "4b", "Specify key study dates, including start and end of accrual, end of follow-up.", "Data extracted July 2020 to June 2022; follow-up censored at 365 days from index."),
    ("METHODS", "5a", "Specify key elements of the setting (number and type of centers, geographic location).", "Two tertiary hospitals (Qianfoshan Hospital of Shandong First Medical University; Shandong Provincial Hospital)."),
    ("METHODS", "5b", "Describe eligibility criteria for participants.", "Patients with kidney-related disease diagnoses and at least one ALT measurement at baseline."),
    ("METHODS", "5c", "Give details of treatments received, if relevant.", "Medication classes (amiodarone, statins, NSAIDs, etc.) captured as predictors; drug-specific signal assessed via self-controlled case series."),
    ("METHODS", "6a", "Clearly define the outcome and how and when it was assessed.", "New-onset hepatotoxicity: follow-up ALT >3× ULN (120 U/L) among patients with baseline ALT ≤120 U/L, within 365 days."),
    ("METHODS", "6b", "Report any actions to blind assessment of the outcome.", "Outcome derived from laboratory values; objective and not subject to assessment bias."),
    ("METHODS", "7a", "Clearly define all predictors used in developing or validating the model, including how and when they were measured.", "18 predictors: demographics, liver biochemistry, complete blood count, kidney function, comorbidities, concurrent AKI and stage, pre-event ICU admission and sepsis."),
    ("METHODS", "7b", "Define any imaging or genomic predictors, if applicable.", "Not applicable (tabular clinical data only)."),
    ("METHODS", "8", "Explain how the study size was arrived at.", "All eligible patients in both centers during the study period were included (no a priori power calculation; events per variable approximately 9 [158 events / 18 predictors])."),
    ("METHODS", "9", "Describe how missing data were handled.", "Median imputation for missing predictors in the model; patients without baseline ALT or follow-up creatinine were excluded per outcome definition."),
    ("METHODS", "10a", "Describe how predictors were handled in the analyses (transformations, coding).", "Continuous variables used as-is; binary comorbidities/drugs coded 0/1."),
    ("METHODS", "10b", "Specify the type of model, all model-building procedures (feature selection, hyperparameter tuning), and the internal validation method.", "Random forest (500 trees); eight alternative models compared (eTable 7); hyperparameters held fixed to avoid optimism."),
    ("METHODS", "10c", "For ML models: describe the complexity and degree of interpretability.", "Tree-based models; SHAP values used for global interpretability (top predictors include age, white blood cell count, eGFR, ALT, AST, and total bilirubin)."),
    ("METHODS", "11", "Describe how the model's discrimination and calibration were assessed.", "AUC (internal CV and external), Brier score after Platt recalibration, NPV and sensitivity at Youden threshold, calibration slope and intercept."),
    ("METHODS", "12", "Describe any external validation of the model.", "Temporal/external validation in an independent center (Shandong Provincial Hospital)."),
    ("RESULTS", "13a", "Describe the flow of participants, including a diagram if possible.", "Figure 1 (flow diagram); derivation 11,175 and validation 10,039 eligible patients."),
    ("RESULTS", "13b", "Describe the characteristics of participants (baseline demographics, clinical features, available predictors).", "Table 1 (baseline characteristics stratified by concurrent AKI)."),
    ("RESULTS", "13c", "For validation: report a comparison of the distribution of important variables between development and validation.", "Baseline distributions compared across centers (Table 1)."),
    ("RESULTS", "14", "Report model performance with confidence intervals.", "External AUC 0.860; Brier 0.071; NPV 97.9%; sensitivity 84.3%; specificity 71.6%; calibration slope 1.20; calibration intercept -0.59."),
    ("RESULTS", "15", "Report any calibration plot or recalibration, and the calibration metric.", "Platt recalibration; calibration curve in Figure 3; Brier score 0.071."),
    ("DISCUSSION", "16", "Discuss the limitations of the study, including non-representativeness and overfitting/optimism.", "Retrospective design; enzyme-based outcome (mitigated by Hy's Law sensitivity analysis); death dates approximated by discharge dates (may misclassify out-of-hospital deaths); model optimism addressed by external validation."),
    ("OPEN SCIENCE", "17a", "Provide information on availability of data, code, and a web-based calculator.", "Prediction tool deployed as a Streamlit app (GitHub); analysis code available in supplementary material; patient-level data available on reasonable request."),
    ("OPEN SCIENCE", "17b", "Report funding and competing interests.", "Supported by the Natural Science Foundation of Shandong Province (ZR2026MS1411), the National Health Commission's Special Project for Post-Marketing Clinical Research of Innovative Drugs (WKZX2024CX501220), the Clinical Research Pioneering Program of Shandong First Medical University & Shandong Academy of Medical Sciences (604D25004), and the Research Project of Disease Treatment and Rational Use of Drugs of Shandong Pharmaceutical Association (DRM2022007). No conflicts of interest were reported."),
]

for part, num, question, answer in items:
    p = doc.add_paragraph()
    r = p.add_run(f"{part} {num} — {question}")
    r.bold = True; r.font.size = Pt(10)
    a = doc.add_paragraph(f"    {answer}")
    a.runs[0].font.size = Pt(10)

cp = doc.core_properties; cp.author = 'Lixiao'; cp.last_modified_by = 'Lixiao'
doc.save(os.path.join(OUT, 'TRIPOD_AI_Checklist.docx'))
print("TRIPOD_AI_Checklist.docx 已保存")
