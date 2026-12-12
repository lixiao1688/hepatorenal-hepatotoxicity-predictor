# -*- coding: utf-8 -*-
"""Hepatorenal co-toxicity hepatotoxicity risk prediction tool (weighted ensemble)
Bilingual (EN/中文) Streamlit web app
"""
import streamlit as st
import joblib
import numpy as np
import pandas as pd
import os

st.set_page_config(page_title="Hepatorenal Co-Toxicity Hepatotoxicity Risk Prediction", page_icon="🩺", layout="wide")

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

# ===== 双语文案 =====
T = {
    'en': {
        'title': 'Hepatorenal Co-Toxicity Hepatotoxicity Risk Prediction',
        'caption': 'Weighted ensemble (CatBoost + XGBoost + LightGBM + HistGradientBoosting), external validation AUC 0.73, negative predictive value 98.8%',
        'patient': 'Patient characteristics',
        'age': 'Age (years)',
        'sex': 'Sex',
        'sex_m': 'Male', 'sex_f': 'Female',
        'liver': 'Liver function',
        'alt': 'ALT (U/L)', 'ast': 'AST (U/L)', 'ggt': 'GGT (U/L)', 'tbil': 'Total bilirubin (μmol/L)',
        'cbc': 'Complete blood count',
        'wbc': 'White blood cells (×10⁹/L)', 'neut': 'Neutrophil percentage (%)', 'rbc': 'Red blood cells (×10¹²/L)',
        'kidney': 'Kidney function',
        'crea': 'Creatinine (μmol/L)', 'egfr': 'eGFR (mL/min/1.73m²)', 'glu': 'Glucose (mmol/L)',
        'comorb': 'Comorbidities',
        'diabetes': 'Diabetes', 'hypertension': 'Hypertension', 'hf': 'Heart failure', 'liver_dz': 'Liver disease',
        'meds': 'Medications',
        'amiodarone': 'Amiodarone', 'statin': 'Statin', 'nsaid': 'NSAIDs',
        'prob': 'Hepatotoxicity risk probability',
        'level': 'Risk level',
        'low': 'Low risk', 'med': 'Medium risk', 'high': 'High risk',
        'advice_low': 'Routine liver function monitoring.',
        'advice_med': 'Consider intensified liver function monitoring and caution with high-risk drugs.',
        'advice_high': 'Close liver function monitoring and reassessment of potentially hepatotoxic drugs (e.g., amiodarone).',
        'disc': 'This tool is for research and clinical decision support only and does not replace clinical judgment. The model was developed on kidney disease cohorts from Qianfoshan Hospital and Shandong Provincial Hospital, China.',
    },
    'zh': {
        'title': '肾脏疾病患者新发肝毒性风险预测',
        'caption': '加权集成模型（CatBoost + XGBoost + LightGBM + HistGradientBoosting），外部验证 AUC 0.73，阴性预测值 98.8%',
        'patient': '患者特征',
        'age': '年龄（岁）',
        'sex': '性别',
        'sex_m': '男', 'sex_f': '女',
        'liver': '肝功能',
        'alt': 'ALT (U/L)', 'ast': 'AST (U/L)', 'ggt': 'GGT (U/L)', 'tbil': '总胆红素 (μmol/L)',
        'cbc': '血常规',
        'wbc': '白细胞 (×10⁹/L)', 'neut': '中性粒细胞百分比 (%)', 'rbc': '红细胞 (×10¹²/L)',
        'kidney': '肾功能',
        'crea': '肌酐 (μmol/L)', 'egfr': 'eGFR (mL/min/1.73m²)', 'glu': '血糖 (mmol/L)',
        'comorb': '合并症',
        'diabetes': '糖尿病', 'hypertension': '高血压', 'hf': '心力衰竭', 'liver_dz': '肝病',
        'meds': '用药',
        'amiodarone': '胺碘酮', 'statin': '他汀类', 'nsaid': 'NSAIDs',
        'prob': '新发肝毒性风险概率',
        'level': '风险分层',
        'low': '低风险', 'med': '中风险', 'high': '高风险',
        'advice_low': '常规监测肝功能即可。',
        'advice_med': '建议加强肝功能监测，警惕高风险药物。',
        'advice_high': '建议密切监测肝功能，评估并调整潜在肝毒性药物（如胺碘酮）。',
        'disc': '本工具仅供科研与临床决策参考，不能替代临床医师判断。模型基于山东省千佛山医院与山东省立医院肾脏疾病队列开发。',
    },
}

# ===== 语言切换 =====
if 'lang' not in st.session_state:
    st.session_state.lang = 'en'  # 默认英文（面向国际审稿人）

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
    alt = st.number_input(t['alt'], 0.0, 1000.0, 20.0)
    ast = st.number_input(t['ast'], 0.0, 1000.0, 20.0)
    ggt = st.number_input(t['ggt'], 0.0, 1000.0, 30.0)
    tbil = st.number_input(t['tbil'], 0.0, 200.0, 10.0)
    st.markdown(f"**{t['cbc']}**")
    wbc = st.number_input(t['wbc'], 0.0, 100.0, 6.0)
    neut_pct = st.number_input(t['neut'], 0.0, 100.0, 60.0)
    rbc = st.number_input(t['rbc'], 0.0, 10.0, 4.0)
    st.markdown(f"**{t['kidney']}**")
    crea = st.number_input(t['crea'], 10.0, 1000.0, 80.0)
    egfr = st.number_input(t['egfr'], 1.0, 200.0, 87.0)
    glu = st.number_input(t['glu'], 0.0, 50.0, 5.5)
    st.markdown(f"**{t['comorb']}**")
    diabetes = st.checkbox(t['diabetes'])
    hypertension = st.checkbox(t['hypertension'])
    hf = st.checkbox(t['hf'])
    liver = st.checkbox(t['liver_dz'])
    st.markdown(f"**{t['meds']}**")
    amiodarone = st.checkbox(t['amiodarone'])
    statin = st.checkbox(t['statin'])
    nsaid = st.checkbox(t['nsaid'])

# 构建输入向量(未输入特征用中位数)
x = {}
for f in FEATURES:
    x[f] = MED[f]
x['age'] = age; x['sex_male'] = 1 if sex == t['sex_m'] else 0
x['alt'] = alt; x['ast'] = ast; x['ggt'] = ggt; x['tbil'] = tbil
x['wbc'] = wbc; x['neut_pct'] = neut_pct; x['rbc'] = rbc
x['crea'] = crea; x['egfr'] = egfr; x['glu'] = glu
x['diabetes'] = int(diabetes); x['hypertension'] = int(hypertension)
x['hf_hist'] = int(hf); x['liver'] = int(liver)
x['amiodarone'] = int(amiodarone); x['statin'] = int(statin); x['nsaid'] = int(nsaid)

X = pd.DataFrame([[x[f] for f in FEATURES]], columns=FEATURES)

p = (W['catboost']*cat.predict_proba(X)[0,1] + W['xgboost']*xgb.predict_proba(X)[0,1]
     + W['lightgbm']*lgb.predict_proba(X)[0,1] + W['histgb']*hgb.predict_proba(X)[0,1])
risk = float(p)

col1, col2 = st.columns(2)
with col1:
    st.metric(t['prob'], f"{risk*100:.1f}%")
with col2:
    if risk < 0.05:
        level, advice = t['low'], t['advice_low']
    elif risk < 0.15:
        level, advice = t['med'], t['advice_med']
    else:
        level, advice = t['high'], t['advice_high']
    st.metric(t['level'], level)
st.info(advice)

st.markdown("---")
st.caption(t['disc'])
