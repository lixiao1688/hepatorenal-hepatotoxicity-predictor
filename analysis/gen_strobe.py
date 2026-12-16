# -*- coding: utf-8 -*-
"""STROBE 报告清单 (docx) —— 队列研究"""
import os
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

OUT = r"C:\Users\Lixiao\Desktop\未完成课题与投稿件\☆CKD肝肾共毒课题\1-JAMA network open-20261215"

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Times New Roman'; style.font.size = Pt(10)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

doc.add_heading('STROBE Statement Checklist', level=1)
doc.add_paragraph('Association of Concurrent Acute Kidney Injury With Mortality Among Patients With Kidney Disease and Hepatotoxicity: A Multicenter Retrospective Cohort Study')

items = [
    ("Title and abstract", "1a", "Indicate the study's design with a commonly used term in the title or the abstract.",
     "Design (multicenter retrospective cohort study) is stated in the abstract."),
    ("Title and abstract", "1b", "Provide an informative and balanced summary of what was done and found.",
     "Structured abstract reports objectives, design, setting, participants, outcomes, results, and conclusions."),
    ("Introduction", "2", "Explain the scientific background and rationale for the investigation.",
     "Hepatotoxicity burden and concurrent-AKI prognosis in patients with kidney disease are unquantified; kidney function may modify this risk."),
    ("Introduction", "3", "State specific objectives, including any prespecified hypotheses.",
     "To quantify hepatotoxicity, characterize concurrent AKI and its prognostic importance, and develop/externally validate a risk-stratification model."),
    ("Methods", "4", "Present key elements of study design early in the paper.",
     "Multicenter retrospective cohort study with a derivation cohort and an external validation cohort; a third hospital used for diagnostic-code replication."),
    ("Methods", "5", "Describe the setting, locations, and relevant dates.",
     "Two tertiary hospitals in Shandong, China; patients with ALT measurement July 1, 2020, to June 30, 2022; data analyzed September 2025 to October 2026."),
    ("Methods", "6", "Give eligibility criteria, and sources and methods of selection.",
     "Patients with kidney-related disease diagnoses and at least one ALT measurement; prior malignancy excluded; full diagnostic code list in the Supplement."),
    ("Methods", "7", "Clearly define all outcomes, exposures, predictors, potential confounders, and effect modifiers.",
     "New-onset hepatotoxicity (ALT >3× ULN); concurrent AKI (serum creatinine ≥1.5× baseline within 7 days); all-cause mortality; 18 predictors (demographics, laboratory values, comorbidities, concurrent AKI and stage, pre-event ICU admission and sepsis); confounders adjusted in multivariable models."),
    ("Methods", "8", "For each variable, give sources of data and details of methods of assessment.",
     "Electronic health records; laboratory values, diagnostic codes, and medication records extracted from a deidentified data platform."),
    ("Methods", "9", "Describe any efforts to address potential sources of bias.",
     "Retrospective design; indication bias addressed by a negative control and self-controlled case series; outcome based on objective laboratory values."),
    ("Methods", "10", "Explain how the study size was arrived at.",
     "All eligible patients during the study period were included (21,214 patients); no a priori power calculation."),
    ("Methods", "11", "Explain how quantitative variables were handled in the analyses.",
     "Continuous variables summarized as median (IQR); categorical variables as counts and percentages."),
    ("Methods", "12", "Describe all statistical methods, including those used to control for confounding.",
     "Multivariable logistic regression adjusting for 12 baseline covariates plus pre-event ICU admission and sepsis (14 covariates); Cox proportional hazards regression for 30-day and 90-day mortality; random forest prediction model with external validation."),
    ("Results", "13", "Report numbers of individuals at each stage of the study.",
     "Figure 1 flow diagram; derivation 11,175 and external validation 10,039 eligible patients."),
    ("Results", "14", "Give characteristics of study participants and information on exposures and potential confounders.",
     "Table 1 (baseline characteristics stratified by concurrent AKI)."),
    ("Results", "15", "Report numbers of outcome events or summary measures.",
     "Hepatotoxicity in 613 (5.5%) derivation and 585 (5.8%) validation patients; concurrent AKI in 168 (28.0%) of 601 with creatinine data."),
    ("Results", "16", "Give unadjusted estimates and, if applicable, confounder-adjusted estimates and their precision.",
     "Mortality 46.4% vs 18.5% (crude OR, 3.82; adjusted OR, 3.21; severity-adjusted OR, 3.02; 30-day Cox HR, 2.50); external validation adjusted OR, 3.12 (95% CI, 1.44-6.75)."),
    ("Results", "17", "Report other analyses done.",
     "Hy's Law and AKI-stage sensitivity analyses; negative control; diabetes and kidney-transplant subgroup analyses; self-controlled case series for amiodarone and azole antifungals."),
    ("Discussion", "18", "Summarise key results with reference to study objectives.",
     "Hepatorenal co-toxicity is common and strongly associated with mortality; the relative effect was greatest with normal kidney function and the absolute risk did not increase with CKD stage, "),
    ("Discussion", "19", "Discuss limitations of the study.",
     "Death dates approximated by discharge dates (may misclassify out-of-hospital deaths); AKI defined by serum creatinine only; enzyme-based hepatotoxicity; Central Hospital lacked serum chemistry; heterogeneous kidney disease spectrum."),
    ("Discussion", "20", "Give a cautious overall interpretation of results.",
     "The event-driven pattern (greatest relative effect with normal kidney function, similar absolute mortality across eGFR strata) suggests monitoring triggered by the co-toxicity event; the association persisted after adjustment for pre-event severity."),
    ("Discussion", "21", "Discuss the generalizability of the study results.",
     "Findings derive from two Chinese tertiary hospitals; generalizability to other populations requires confirmation."),
    ("Other information", "22", "Give the source of funding and the role of the funders.",
     "Four funding sources declared in the manuscript Declarations; funders had no role in design, analysis, or reporting."),
]

for sec, num, question, answer in items:
    p = doc.add_paragraph()
    r = p.add_run(f"{sec} {num} — {question}")
    r.bold = True; r.font.size = Pt(10)
    a = doc.add_paragraph(f"    {answer}")
    a.runs[0].font.size = Pt(10)

cp = doc.core_properties; cp.author = 'Lixiao'; cp.last_modified_by = 'Lixiao'
doc.save(os.path.join(OUT, 'STROBE_Checklist.docx'))
print("STROBE_Checklist.docx 已保存")
