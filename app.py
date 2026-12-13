# -*- coding: utf-8 -*-
"""Mortality risk prediction among patients with hepatotoxicity (weighted ensemble)
Bilingual (EN/中文) Streamlit web app — 升级包 D
"""
import streamlit as st
import joblib
import numpy as np
import pandas as pd
import os

st.set_page_config(page_title="Hepatorenal Co-Toxicity Mortality Risk Prediction", page_icon="🩺", layout="wide")

@st.cache_resource
def load_models():
    DEP = os.path.dirname(os.path.abspath(__file__))
    cat = joblib.load(os.path.join(DEP, "model_catboost.pkl"))
    xgb = joblib.load(os.path.join(DEP, "model_xgboost.pkl"))
    lgb = joblib.load(os.path.join(DEP, "model_lightgbm.pkl"))
    hgb = joblib.load(os.path.join(DEP, "model_histgb.pkl"))
    meta = joblib.load(os.path.join(DEP, "ensemble_meta.pkl"))
    return cat, xgb, lgb, hgb, meta

cat, xgb, lgb, hgb, meta = load_models()
FEATURES = meta['features']
MED = meta['median']
W = meta['weights']

T = {
    'en': {
        'title': 'Mortality Risk Prediction in Patients With Hepatotoxicity and Kidney Disease',
        'caption': 'Weighted ensemble (CatBoost + XGBoost + LightGBM + HistGradientBoosting), external validation AUC 0.82, negative predictive value 97.7%',
        'patient': 'Patient characteristics',
        'age': 'Age (years)', 'sex': 'Sex', 'sex_m': 'Male', 'sex_f': 'Female',
        'liver': 'Liver function',
        'alt': 'ALT (U/L)', 'ast': 'AST (U/L)', 'tbil': 'Total bilirubin (μmol/L)',
        'cbc': 'Complete blood count', 'wbc': 'White blood cells (×10⁹/L)',
        'kidney': 'Kidney function', 'egfr': 'eGFR (mL/min/1.73m²)',
        'comorb': 'Comorbidities',
        'diabetes': 'Diabetes', 'cad': 'Coronary artery disease', 'af': 'Atrial fibrillation',
        'hf': 'Heart failure', 'liver_dz': 'Liver disease', 'copd': 'COPD', 'anemia': 'Anemia',
        'event': 'Hepatorenal co-toxicity event',
        'K': 'Concurrent AKI', 'aki_stage': 'AKI stage (0–3)',
        'pre_icu': 'Pre-event ICU admission', 'pre_sepsis': 'Pre-event sepsis',
        'prob': 'Predicted mortality probability',
        'level': 'Risk level', 'low': 'Low risk', 'med': 'Intermediate risk', 'high': 'High risk',
        'advice_low': 'Routine monitoring.',
        'advice_med': 'Intensified monitoring and early intervention.',
        'advice_high': 'Close monitoring; consider critical-care consultation and escalation of care.',
        'disc': 'This tool is for research and clinical decision support only and does not replace clinical judgment. The model predicts all-cause mortality among patients who developed hepatotoxicity, and was developed on kidney disease cohorts from Qianfoshan Hospital (derivation) and Shandong Provincial Hospital (external validation), China.',
    },
    'zh': {
        'title': '肝毒性合并肾脏疾病患者的死亡风险预测',
        'caption': '加权集成模型（CatBoost + XGBoost + LightGBM + HistGradientBoosting），外部验证 AUC 0.82，阴性预测值 97.7%',
        'patient': '患者特征',
        'age': '年龄（岁）', 'sex': '性别', 'sex_m': '男', 'sex_f': '女',
        'liver': '肝功能',
        'alt': 'ALT (U/L)', 'ast': 'AST (U/L)', 'tbil': '总胆红素 (μmol/L)',
        'cbc': '血常规', 'wbc': '白细胞 (×10⁹/L)',
        'kidney': '肾功能', 'egfr': 'eGFR (mL/min/1.73m²)',
        'comorb': '合并症',
        'diabetes': '糖尿病', 'cad': '冠心病', 'af': '房颤',
        'hf': '心力衰竭', 'liver_dz': '肝病', 'copd': '慢阻肺', 'anemia': '贫血',
        'event': '肝肾共毒事件',
        'K': '并发急性肾损伤', 'aki_stage': 'AKI 分期（0–3）',
        'pre_icu': '事件前 ICU 入住', 'pre_sepsis': '事件前脓毒症',
        'prob': '预测死亡概率',
        'level': '风险分层', 'low': '低风险', 'med': '中风险', 'high': '高风险',
        'advice_low': '常规监测。',
        'advice_med': '加强监测，早期干预。',
        'advice_high': '密切监测，考虑重症会诊与升级治疗。',
        'disc': '本工具仅供科研与临床决策参考，不能替代临床医师判断。模型预测发生肝毒性患者的全因死亡风险，基于山东省千佛山医院（推导）与山东省立医院（外部验证）肾脏疾病队列开发。',
    },
}

if 'lang' not in st.session_state:
    st.session_state.lang = 'en'
st.sidebar.markdown('### 🌐 Language / 语言')
lang = st.sidebar.radio('', ['English', '中文'], index=0 if st.session_state.lang == 'en' else 1, label_visibility='collapsed')
st.session_state.lang = 'en' if lang == 'English' else 'zh'
t = T[st.session_state.lang]

st.title(t['title'])
st.caption(t['caption'])

st.sidebar.header(t['patient'])
with st.sidebar:
    age = st.number_input(t['age'], 18, 100, 60)
    sex = st.radio(t['sex'], [t['sex_m'], t['sex_f']], horizontal=True)
    st.markdown(f"**{t['liver']}**")
    alt = st.number_input(t['alt'], 0.0, 2000.0, 200.0)
    ast = st.number_input(t['ast'], 0.0, 2000.0, 150.0)
    tbil = st.number_input(t['tbil'], 0.0, 500.0, 25.0)
    st.markdown(f"**{t['cbc']}**")
    wbc = st.number_input(t['wbc'], 0.0, 100.0, 8.0)
    st.markdown(f"**{t['kidney']}**")
    egfr = st.number_input(t['egfr'], 1.0, 200.0, 60.0)
    st.markdown(f"**{t['comorb']}**")
    diabetes = st.checkbox(t['diabetes'])
    cad = st.checkbox(t['cad'])
    af = st.checkbox(t['af'])
    hf = st.checkbox(t['hf'])
    liver = st.checkbox(t['liver_dz'])
    copd = st.checkbox(t['copd'])
    anemia = st.checkbox(t['anemia'])
    st.markdown(f"**{t['event']}**")
    K = st.checkbox(t['K'])
    aki_stage = st.slider(t['aki_stage'], 0, 3, 1 if K else 0)
    pre_icu = st.checkbox(t['pre_icu'])
    pre_sepsis = st.checkbox(t['pre_sepsis'])

x = {f: MED[f] for f in FEATURES}
x['age'] = age; x['sex_male'] = 1 if sex == t['sex_m'] else 0
x['alt'] = alt; x['ast'] = ast; x['tbil'] = tbil; x['wbc'] = wbc; x['egfr'] = egfr
x['diabetes'] = int(diabetes); x['cad'] = int(cad); x['af'] = int(af)
x['hf_hist'] = int(hf); x['liver'] = int(liver); x['copd'] = int(copd); x['anemia'] = int(anemia)
x['K'] = int(K); x['aki_stage'] = aki_stage
x['pre_icu'] = int(pre_icu); x['pre_sepsis'] = int(pre_sepsis)

X = pd.DataFrame([[x[f] for f in FEATURES]], columns=FEATURES)
p = (W['catboost']*cat.predict_proba(X)[0,1] + W['xgboost']*xgb.predict_proba(X)[0,1]
     + W['lightgbm']*lgb.predict_proba(X)[0,1] + W['histgb']*hgb.predict_proba(X)[0,1])
risk = float(p)

col1, col2 = st.columns(2)
with col1:
    st.metric(t['prob'], f"{risk*100:.1f}%")
with col2:
    if risk < 0.10:
        level, advice = t['low'], t['advice_low']
    elif risk < 0.30:
        level, advice = t['med'], t['advice_med']
    else:
        level, advice = t['high'], t['advice_high']
    st.metric(t['level'], level)
st.info(advice)

st.markdown("---")
st.caption(t['disc'])
