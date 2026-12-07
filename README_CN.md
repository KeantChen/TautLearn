# TautLearn：基于混合半经验 Δ-学习（`HS²-Taut`）与分层筛选的水相互变异构平衡比例预测框架

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue.svg?logo=github)](https://github.com/MoitessierLab/TautLearn)
[![ChemRxiv](https://img.shields.io/badge/ChemRxiv-10.26434%2Fchemrxiv.15013430%2Fv1-B31B1B.svg)](https://chemrxiv.org/doi/full/10.26434/chemrxiv.15013430/v1)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Languages / 语言版本 / Langues** : [English](README.md) | [中文 (Chinese)](README_CN.md) | [Français (French)](README_FR.md)

<p align="center">
  <img src="TOC_TautLearn.png" alt="TautLearn TOC 摘要图" width="780"/>
</p>

**TautLearn** 是一个面向水相互变异构平衡预测的物理信息机器学习开源框架（底层多塔神经架构为 **`HS²-Taut`**），用于预测水相相对自由能差（**$\Delta G_{\text{aq}}$**）、平衡常数（**$K_{\text{eq}}$**）与玻尔兹曼优势比例分布，并可作为上游异构体调节模块直接耦合 [**pKaLearn**](https://github.com/MoitessierLab/pKaLearn)。

$$
\Delta G_{\text{aq}} = -RT \ln K_{\text{eq}}, \quad K_{\text{eq}} = \frac{[\text{Tautomer B}]}{[\text{Tautomer A}]}
$$

框架包含四大核心组件：
1. **`HS²-Taut` 多塔 PaiNN 等变架构**：分别针对 GFN2-xTB（Tower A）、g-xTB（Tower B）与双基线混合融合（Tower C）学习相对 DFT 的电子能量残差。
2. **电荷感知半经验物理基线**：支持中性及带电分子（自动提取净电荷并向 GFN2-xTB/ALPB 传递 `--chrg q`），并可选拼接气相 g-xTB 全局描述符。
3. **2D 拓扑适用域事前分诊**：基于芳香性守恒与 Raghavachari 连通性层次（CBH）规则实现毫秒级可靠性分层。
4. **下游 `pKaLearn` 耦合模块**（`pkalearn_coupling/`）：消除启发式互变异构规范化导致的特征崩溃，并恢复微扰/带电药物的盲测 $\text{p}K_a$ 精度。

---

## ⚡ Google Colab 一键云端运行（免本地安装）

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)

* **互变异构体对预测**：输入两个 SMILES，绘制 2D 结构并计算 $\Delta G_{\text{aq}}$、$K_{\text{eq}}$ 与玻尔兹曼占比。
* **单分子枚举与水相排序**：传入单个 SMILES 自动枚举并按热力学优势排序（`rank_tautomers`）。
* **批量 CSV 处理**：支持上传 CSV 进行批量计算。

---

## 🎯 适用域分诊与外部基准表现

在零微调的 **TautoBase-539** 全集上，**TautLearn** 取得总 MAE = **2.55 kcal/mol**；在 **DFT-460** 对齐子集上取得 **2.21 kcal/mol**（与多构象高阶 DFT 的 **2.20 kcal/mol** 持平）：

### 1. 舒适区 (Comfort Zone, $|\Delta N_{\text{aro}}| = 0$，占 TautoBase-539 的 79.4%，428 对 —— MAE = **1.87 kcal/mol**)
* **CBH-Taut Subset**（占 11.3%，61 对）：
  * **判据**：重原子杂化状态（$H_i$）与共价键连接类型（$B_{ij}$）在异构体间严格守恒。
  * **结果**：TautoBase-539 MAE = **1.29 kcal/mol**（中位数 1.15，RMSE = 1.76）；DFT-460 MAE = **1.38 kcal/mol**（DFT 参考 1.56）；sPhysNet-Taut-100 MAE = **1.02 kcal/mol**。
* **Normal Subset**（占 68.1%，367 对）：
  * **判据**：芳香性守恒（$|\Delta N_{\text{aro}}| = 0$），伴随局域键/杂化重排。
  * **结果**：TautoBase-539 MAE = **1.97 kcal/mol**（中位数 1.53，RMSE = 2.56，方向准确率 88.3%）；DFT-460 MAE = **1.78 kcal/mol**（DFT 参考 1.82）；sPhysNet-Taut-100 MAE = **1.82 kcal/mol**。

### 2. 风险区 (Risk Zone, $|\Delta N_{\text{aro}}| > 0$，占 TautoBase-539 的 20.6%，111 对)
伴随芳香环生成或破坏的转化（例如苯酚 $\leftrightarrow$ 2,4-环己二烯酮）。
* **结果**：TautoBase-539 MAE = **5.14 kcal/mol**（中位数 4.06，RMSE = 6.73）；DFT-460 MAE = **4.38 kcal/mol**（DFT 参考 4.07）。*(Update is coming soon)*

| 层级 (Tier) | 子集 / 适用域 | 判据 | 预期 MAE |
| :---: | :--- | :--- | :---: |
| **Tier 1** | **CBH-Taut Subset** | $\|\Delta N_\text{aro}\| = 0$，等键等杂化守恒 | **1.29 kcal/mol** |
| **Tier 2** | **Normal Subset** | $\|\Delta N_\text{aro}\| = 0$，芳香性守恒 | **1.97 kcal/mol** |
| **Tier 3** | **Risk Zone** | $\|\Delta N_\text{aro}\| > 0$，芳香性破坏与重构 | **5.14 kcal/mol** *(Update is coming soon)* |

---

## 🔗 与 pKaLearn 的下游联用

在无先验电离位点索引的盲测模式（blind `pH = 7.4`，`model_4-4.pth`）下将 **TautLearn** 耦合至 [**pKaLearn**](https://github.com/MoitessierLab/pKaLearn)（Genzling et al., *Commun. Chem.* **2026**, 9, 181）：

* **零泄漏 OOD 基准（`test_set_noC`，$N = 2,100$，与训练集 `0.0%` 重合）**：1,962 个非分歧分子保持零副作用（MAE = `1.488`）；138 个中性分歧分子盲测 MAE 从 `1.213` 降至 **`1.127`**（扰动测试从 `1.405` 恢复至 **`1.122`**）且 **`0` 崩溃**，彻底消除 RDKit Canonical 造成的 **29 例（21.0%）** 特征识别崩溃。
* **大分子带电药物扰动压力测试（`Novartis`，$N = 171$ 可扰动，含 `65.5%` `+1` 阳离子，中位重原子数 `27`）**：E1 + 电荷感知 `TautLearn` 将扰动 MAE 从 `2.989` 恢复至 **`1.893`**（全场最低 RMSE **`3.406`**，大误差异常 $\ge 2$ 从 `96` 降至 `47`），显著优于会破坏带电酰胺的中性 SMIRKS 规则（`MAE = 2.204–2.288`）。
* **跨异构体一致性（`TautoBase-885`）**：将 $|\Delta \text{p}K_a| \ge 1.0$ 漂移比例从 **`61.8%` 降至 `3.8%`**。

详见 [`pkalearn_coupling/README.md`](pkalearn_coupling/README.md) 与 [`pkalearn_coupling/benchmarks/`](pkalearn_coupling/benchmarks/)。

---

## 💻 本地安装与自检

```bash
git clone https://github.com/MoitessierLab/TautLearn.git
cd TautLearn
pip install -r requirements.txt
python verify_installation.py
```

---

## 🚀 命令行（CLI）与 Python API

```bash
# 1. 2D 拓扑分流初筛
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --triage_only

# 2. 单对互变异构预测 (xTB Tower-A)
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --mode xtb_only

# 3. 单分子 SMILES 枚举与水相排序
python predict.py --rank "O=C1CCCC(=O)C1"

# 4. 多塔联合预测 (Towers A, B, and C; 需配置 g-xTB)
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --mode three_towers

# 5. pKaLearn 上游预处理 / 联用盲测
python pkalearn_coupling/tautlearn_pkalearn.py --smiles "O=C1CCCC(=O)C1" --precondition_only
```

```python
from tautomer_predictor import TautomerPredictor

predictor = TautomerPredictor()
res = predictor.predict("OC1=CC=CC=N1", "O=C1NC=CC=C1", mode="xtb_only")
predictor.print_report(res)

ranked = predictor.rank_tautomers("O=C1CCCC(=O)C1")
print("Dominant:", ranked["dominant_smiles"])
```

---

## 📁 目录结构

```text
TautLearn/
├── data_curation/                 # DMP 数据整理与可重复性流水线
├── pkalearn_coupling/             # 下游 pKaLearn 联用模块与基准表
├── notebooks/
│   └── TautLearn_Quickstart.ipynb # Google Colab 在线运行笔记本
├── bin/                           # Windows 预编译 xTB 6.7.1 与引擎配置说明
├── models/
│   ├── hs2_taut_best.pth          # HS²-Taut 多塔神经网络权重
│   └── scalers/                   # 特征归一化参数
├── examples/                      # 跨三层适用域验证示例
├── tautomer_predictor.py          # TautLearn / HS²-Taut 核心预测引擎
├── predict.py                     # 命令行推理入口
├── verify_installation.py         # 6 步安装与电荷/耦合自检脚本
└── CASE_STUDIES_CN.md             # 典型验证案例与下游救援解析
```

---

## 📖 引用 (Citation)

如果您在研究中使用了 **TautLearn**，请引用我们的 ChemRxiv 预印本：

> Chen, C.; Liang, J.; Moitessier, N. *TautLearn: Fast Aqueous Tautomer Prediction Combining Semi-Empirical Quantum Chemistry and Machine Learning*. **ChemRxiv** **2026**, DOI: [10.26434/chemrxiv.15013430/v1](https://chemrxiv.org/doi/full/10.26434/chemrxiv.15013430/v1).

```bibtex
@article{chen2026tautlearn,
  title     = {TautLearn: Fast Aqueous Tautomer Prediction Combining Semi-Empirical Quantum Chemistry and Machine Learning},
  author    = {Chen, Cheng and Liang, James and Moitessier, Nicolas},
  journal   = {ChemRxiv},
  year      = {2026},
  doi       = {10.26434/chemrxiv.15013430/v1},
  url       = {https://chemrxiv.org/doi/full/10.26434/chemrxiv.15013430/v1}
}
```

---

## 📄 许可证 (License)
本项目基于 MIT License 开源 - 详见 [LICENSE](LICENSE) 文件。
