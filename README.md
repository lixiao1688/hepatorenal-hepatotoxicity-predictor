# 肾脏疾病患者新发肝毒性风险预测工具

基于山东省千佛山医院与山东省立医院肾脏疾病人群队列（N = 21,214）开发的肝毒性风险预测模型。

## 模型

加权集成模型（内部交叉验证选权）：
- CatBoost（权重 0.55）
- XGBoost（权重 0.15）
- LightGBM（权重 0.15）
- HistGradientBoosting（权重 0.15）

**性能**：内部交叉验证 AUC 0.792，外部验证 AUC 0.733，阴性预测值 98.8%（95% CI 98.5%–99.0%）。

## 使用方法

```bash
pip install -r requirements.txt
streamlit run app.py
```

在侧边栏输入患者特征（肝功能、血常规、肾功能、合并症、用药），未输入的字段自动以队列中位数填充。

## 文件说明

- `app.py` — Streamlit 应用
- `deployment/` — 模型权重与集成元信息（`model_*.pkl`、`ensemble_meta.pkl`）
- `requirements.txt` — 依赖

## 数据与代码可用性

本模型对应论文《Hepatorenal Co-Toxicity and Mortality in Patients With Kidney Disease》（投稿中）。原始数据包含受保护的患者信息，可按合理请求向通讯作者获取；分析代码见论文补充材料。

## 免责声明

本工具仅供科研与临床决策参考，不构成医疗建议，不能替代临床医师判断。
