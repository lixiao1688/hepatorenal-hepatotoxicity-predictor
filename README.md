# Hepatorenal Co-Toxicity Mortality Risk Prediction

Predicts all-cause mortality among patients with hepatotoxicity and kidney disease.

**Model**: random forest (Platt-calibrated)
**External validation AUC**: 0.860 | **Negative predictive value**: 97.9%

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Inputs
Age, sex, ALT, AST, total bilirubin, WBC, eGFR, comorbidities (diabetes, CAD, AF, heart failure, liver disease, COPD, anemia), concurrent AKI and stage, pre-event ICU admission and sepsis.

## Reference
This tool accompanies the manuscript "Association of Concurrent Acute Kidney Injury With Mortality Among Patients With Kidney Disease and Hepatotoxicity" (target journal: JAMA Network Open).
