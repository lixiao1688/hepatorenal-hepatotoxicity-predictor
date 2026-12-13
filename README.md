# Hepatorenal Co-Toxicity Mortality Risk Prediction

Predicts all-cause mortality among patients with hepatotoxicity and kidney disease.

**Model**: weighted ensemble (CatBoost + XGBoost + LightGBM + HistGradientBoosting)
**External validation AUC**: 0.82 | **Negative predictive value**: 97.7%

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Inputs
Age, sex, ALT, AST, total bilirubin, WBC, eGFR, comorbidities (diabetes, CAD, AF, heart failure, liver disease, COPD, anemia), concurrent AKI and stage, pre-event ICU admission and sepsis.

## Reference
This tool accompanies the manuscript "Acute Kidney Injury Concurrent With Hepatotoxicity and Mortality in Patients With Kidney Disease" (target journal: JAMA Network Open).
