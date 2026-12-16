# Analysis Scripts

These scripts reproduce the key analyses reported in the manuscript:

> **Association of Concurrent Acute Kidney Injury With Mortality in Kidney Disease and Hepatotoxicity**

## Scripts and the results they reproduce

| Script | Reproduces |
|---|---|
| `hepatorenal_allpop_v2.py` | Cohort construction, hepatotoxicity burden (5.5% / 5.8%), background AKI rate |
| `severity_pre.py` | Severity-adjusted association (adjusted OR, 3.02; 95% CI, 1.95-4.68) |
| `hepatorenal_30day_death_v2.py` | 30-day mortality (Cox hazard ratio, 2.50; 95% CI, 1.79-3.49) |
| `model_death_prediction.py` | Mortality prediction model (random forest, external validation AUC 0.860) |
| `train_death_model.py` | Model training and Platt calibration |
| `model_compare_v2.py` | Algorithm comparison — RF / XGBoost / LightGBM / CatBoost / MLP (eTable 7) |
| `model_ensemble_final_v2.py` | Ensemble model comparison |
| `subgroup_analysis.py` | Subgroup analyses by diabetes and transplant status (eTable 5) |
| `supplement_hyslaw_stage.py` | Hy's Law outcome and AKI stage (eTable 2, eTable 3) |
| `background_aki.py` | Background creatinine-rise rates and negative controls (eTable 4) |
| `sccs_amiodarone.py` | Self-controlled case series — amiodarone (IRR, 5.65) |
| `sccs_azole.py` | Self-controlled case series — azole antifungals (IRR, 2.07; eTable 9) |
| `signal_detection_amd_statin.py` | Amiodarone vs statin new-user comparison |
| `center_k71_ckd.py` | Central Hospital diagnostic-code replication (eTable 6) |
| `gen_fig1_tables.py` | Figure 1 and Table 1 |
| `gen_figures_all.py` | Forest plot (Figure 2) and other figures |
| `gen_jno_figures_tables.py` | Journal figures and tables (Figure 3, eTables) |
| `gen_strobe.py` | STROBE checklist |
| `gen_tripod.py` | TRIPOD+AI checklist |

## Data availability

The scripts reference local data files containing protected health information and are therefore not included in this repository. Deidentified participant data and the data dictionary are available on reasonable request to the corresponding author:

**Xiao Li, PhD — lixiao1688@163.com**

## Environment

Python 3.11 with the following packages:

- pandas, numpy, scipy
- statsmodels, scikit-learn
- matplotlib, seaborn
- lightgbm, xgboost, catboost (for model comparison)

## Deployment

The mortality prediction tool is deployed as an interactive Streamlit app: https://hepa-renal-predictor.streamlit.app
