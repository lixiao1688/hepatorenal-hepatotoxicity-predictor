# -*- coding: utf-8 -*-
"""肝肾共毒肝毒性风险预测工具 (加权集成模型)
Streamlit web 应用 — 用于肾脏疾病患者新发肝毒性风险预测
"""
import streamlit as st
import joblib
import numpy as np
import pandas as pd
import os

st.set_page_config(page_title="肝毒性风险预测", page_icon="🩺", layout="wide")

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

st.title("肾脏疾病患者新发肝毒性风险预测")
st.caption("加权集成模型（CatBoost + XGBoost + LightGBM + HistGradientBoosting），外部验证 AUC 0.73，阴性预测值 98.8%")

st.sidebar.header("患者特征")

with st.sidebar:
    age = st.number_input("年龄（岁）", 18, 100, 60)
    sex = st.radio("性别", ["女", "男"], horizontal=True)
    st.markdown("**肝功能**")
    alt = st.number_input("ALT (U/L)", 0.0, 1000.0, 20.0)
    ast = st.number_input("AST (U/L)", 0.0, 1000.0, 20.0)
    ggt = st.number_input("GGT (U/L)", 0.0, 1000.0, 30.0)
    tbil = st.number_input("总胆红素 (μmol/L)", 0.0, 200.0, 10.0)
    st.markdown("**血常规**")
    wbc = st.number_input("白细胞 (×10⁹/L)", 0.0, 100.0, 6.0)
    neut_pct = st.number_input("中性粒细胞百分比 (%)", 0.0, 100.0, 60.0)
    rbc = st.number_input("红细胞 (×10¹²/L)", 0.0, 10.0, 4.0)
    st.markdown("**肾功能**")
    crea = st.number_input("肌酐 (μmol/L)", 10.0, 1000.0, 80.0)
    egfr = st.number_input("eGFR (mL/min/1.73m²)", 1.0, 200.0, 87.0)
    glu = st.number_input("血糖 (mmol/L)", 0.0, 50.0, 5.5)
    st.markdown("**合并症**")
    diabetes = st.checkbox("糖尿病")
    hypertension = st.checkbox("高血压")
    hf = st.checkbox("心力衰竭")
    liver = st.checkbox("肝病")
    st.markdown("**用药**")
    amiodarone = st.checkbox("胺碘酮")
    statin = st.checkbox("他汀类")
    nsaid = st.checkbox("NSAIDs")

# 构建输入向量(未输入特征用中位数)
x = {}
for f in FEATURES:
    x[f] = MED[f]
x['age'] = age; x['sex_male'] = 1 if sex == "男" else 0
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
    st.metric("新发肝毒性风险概率", f"{risk*100:.1f}%")
with col2:
    if risk < 0.05:
        level, advice = "低风险", "常规监测肝功能即可。"
    elif risk < 0.15:
        level, advice = "中风险", "建议加强肝功能监测，警惕高风险药物。"
    else:
        level, advice = "高风险", "建议密切监测肝功能，评估并调整潜在肝毒性药物（如胺碘酮）。"
    st.metric("风险分层", level)
st.info(advice)

st.markdown("---")
st.caption("本工具仅供科研与临床决策参考，不能替代临床医师判断。模型基于山东省千佛山医院与山东省立医院肾脏疾病队列开发。")
