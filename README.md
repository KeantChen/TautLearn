# TautLearn: A Physics-Informed Framework for Aqueous Tautomer Ratio Prediction via Hybrid Semi-Empirical Δ-Learning (`HS²-Taut`) and Hierarchical Screening

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue.svg?logo=github)](https://github.com/MoitessierLab/TautLearn)
[![ChemRxiv](https://img.shields.io/badge/ChemRxiv-10.26434%2Fchemrxiv.15013430%2Fv1-B31B1B.svg)](https://chemrxiv.org/doi/full/10.26434/chemrxiv.15013430/v1)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Languages / 语言版本 / Langues** : [English](README.md) | [中文 (Chinese)](README_CN.md) | [Français (French)](README_FR.md)

<p align="center">
  <img src="TOC_TautLearn.png" alt="TautLearn Graphical Abstract (TOC)" width="780"/>
</p>

**TautLearn** is an open-source, physics-informed machine learning framework—powered by the **`HS²-Taut`** multi-tower $\Delta$-learning neural architecture—for predicting aqueous tautomeric free energy differences (**$\Delta G_{\text{aq}}$**), equilibrium constants (**$K_{\text{eq}}$**), and Boltzmann population distributions, as well as upstream tautomer pre-conditioning for downstream $\text{p}K_a$ prediction (**pKaLearn**).

$$
\Delta G_{\text{aq}} = -RT \ln K_{\text{eq}}, \quad K_{\text{eq}} = \frac{[\text{Tautomer B}]}{[\text{Tautomer A}]}
$$

The framework integrates:
1. **`HS²-Taut` Multi-Tower PaiNN Architecture**: Equivariant 3D message passing learning electronic energy residuals relative to DFT across GFN2-xTB (Tower A), g-xTB (Tower B), and mixed fusion (Tower C).
2. **Charge-Aware Semi-Empirical Baselines**: Couples GFN2-xTB/ALPB implicit water geometries and thermal free energies (`--chrg q` supported natively) with optional gas-phase g-xTB descriptors.
3. **Hierarchical 2D Topological Triage**: Upfront SMILES graph classification based on aromaticity conservation and Raghavachari Connectivity-Based Hierarchy (CBH) rules.
4. **Downstream `pKaLearn` Coupling**: Charge-safe tautomer enumeration and aqueous ranking module (`pkalearn_coupling/`) eliminating heuristic canonicalization crashes and restoring $\text{p}K_a$ accuracy on perturbed molecules and charged drugs.

---

## ⚡ Quickstart on Google Colab (Zero-Setup in Browser)

Run **TautLearn** directly in Google Colab without local installation:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)

* **Interactive Form**: Input two SMILES to view 2D structures and predicted Boltzmann population percentages.
* **Single-SMILES Ranking**: Enumerate and rank aqueous tautomers from one SMILES string (`rank_tautomers`).
* **Summary Cards**: Inspect $\Delta G_{\text{aq}}$, $K_{\text{eq}}$, and 3-tier domain diagnostics.
* **Batch CSV Processing**: Upload a CSV file and download predicted values.

---

## 🎯 Applicability Domains & Benchmarks

Tautomer pairs are partitioned upfront based on aromaticity conservation and Raghavachari Connectivity-Based Hierarchy (CBH) rules. Across all **539** experimental pairs in **TautoBase** (Overall MAE = **2.55 kcal/mol**) and **460** DFT-aligned pairs (**DFT-460**: **2.21** vs. multi-conformation DFT reference **2.20 kcal/mol**):

### 1. Comfort Zone ($|\Delta N_{\text{aro}}| = 0$, 79.4% of TautoBase-539, 428 pairs — MAE = **1.87 kcal/mol**)
* **CBH-Taut Subset** (11.3% of TautoBase-539, 61 pairs):
  * **Criteria**: Heavy-atom hybridization states ($H_i$) and covalent bond topologies ($B_{ij}$) are invariant across tautomers under Raghavachari homodesmotic rules.
  * **Results**:
    * **TautoBase-539**: MAE = **1.29 kcal/mol** (median = 1.15 kcal/mol, RMSE = 1.76 kcal/mol).
    * **DFT-460**: MAE = **1.38 kcal/mol** (DFT reference: MAE = 1.56 kcal/mol).
    * **sPhysNet-Taut-100**: MAE = **1.02 kcal/mol**.
* **Normal Subset** (68.1% of TautoBase-539, 367 pairs):
  * **Criteria**: Aromaticity is conserved ($|\Delta N_{\text{aro}}| = 0$), with localized bond and hybridization rearrangements.
  * **Results**:
    * **TautoBase-539**: MAE = **1.97 kcal/mol** (median = 1.53 kcal/mol, RMSE = 2.56 kcal/mol, Direction Acc = 88.3%).
    * **DFT-460**: MAE = **1.78 kcal/mol** (DFT reference: MAE = 1.82 kcal/mol).
    * **sPhysNet-Taut-100**: MAE = **1.82 kcal/mol**.

### 2. Risk Zone ($|\Delta N_{\text{aro}}| > 0$, 20.6% of TautoBase-539, 111 pairs)
Transformations accompanied by the creation or destruction of aromatic rings (e.g., phenol $\leftrightarrow$ 2,4-cyclohexadienone).
* **Results**:
  * **TautoBase-539**: MAE = **5.14 kcal/mol** (median = 4.06 kcal/mol, RMSE = 6.73 kcal/mol).
  * **DFT-460**: MAE = **4.38 kcal/mol** (DFT reference: MAE = 4.07 kcal/mol).
* **Note**: *(Update is coming soon)*

### 📊 3-Tier Confidence Hierarchy

| Tier | Subset / Domain | Criteria | Expected MAE |
| :---: | :--- | :--- | :---: |
| **Tier 1** | **CBH-Taut Subset** | $\|\Delta N_\text{aro}\| = 0$, invariant hybridizations and bond types | **1.29 kcal/mol** |
| **Tier 2** | **Normal Subset** | $\|\Delta N_\text{aro}\| = 0$, aromaticity conserved | **1.97 kcal/mol** |
| **Tier 3** | **Risk Zone** | $\|\Delta N_\text{aro}\| > 0$, aromaticity transition | **5.14 kcal/mol** *(Update is coming soon)* |

---

## 🔗 Downstream Coupling with pKaLearn

2D graph-attention $\text{p}K_a$ predictors such as [**pKaLearn**](https://github.com/MoitessierLab/pKaLearn) (Genzling et al., *Commun. Chem.* **2026**, 9, 181) suffer large prediction swings or feature crashes when molecules are drawn as minor or un-ionizable tautomers. Coupling **TautLearn** upstream under blind (`pH = 7.4`, `model_4-4.pth`) inference provides:

* **Zero-Leakage OOD Benchmark (`test_set_noC`, $N = 2,100$, `0.0%` overlap with `train_set_noC.csv`)**: Leaves all `1,962` non-discordant molecules untouched, lowers MAE on `138` neutral discordant tautomers from `1.213` to **`1.127`** (perturbed `1.405 → 1.122`) with **`0` crashes** (eliminating `29` RDKit Canonicalization crashes / `21.0%` failures).
* **Charged-Drug Perturbation Stress Test (`Novartis`, $N = 171$ perturbable, `65.5%` `+1` cations, median `27` heavy atoms)**: Charge-safe RDKit enumeration (`E1`) + charge-aware `TautLearn` (`--chrg q`) restores perturbed MAE from `2.989` to **`1.893`** (lowest RMSE **`3.406`**, outliers $\ge 2$ cut `96 → 47`), outperforming neutral-only SMIRKS rules (`MAE = 2.204–2.288`).
* **Cross-Tautomer Consistency (`TautoBase`, $N = 885$ pairs)**: Reduces large cross-tautomer $\text{p}K_a$ discrepancies ($|\Delta \text{p}K_a| \ge 1.0$) from **`61.8%` to `3.8%`**.

See [`pkalearn_coupling/README.md`](pkalearn_coupling/README.md) and [`pkalearn_coupling/benchmarks/`](pkalearn_coupling/benchmarks/) for scripts and full tables.

---

## 💻 Local Installation & Setup

### 1. Clone & Set Up Python Environment
```bash
git clone https://github.com/MoitessierLab/TautLearn.git
cd TautLearn

pip install -r requirements.txt
```

### 2. Verify Installation
Run the 6-step self-test suite (including formal-charge `--chrg +1` and `pkalearn_coupling` checks):
```bash
python verify_installation.py
```

---

## 🚀 Command-Line Usage

### 1. 2D Topological Triage
```bash
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --triage_only
```

### 2. Standard Pair Prediction (xTB Tower-A, Standalone)
```bash
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --mode xtb_only
```

### 3. Single-SMILES Tautomer Enumeration & Ranking
```bash
python predict.py --rank "O=C1CCCC(=O)C1"
```

### 4. Multi-Tower Prediction (Towers A, B, and C)
When g-xTB is configured (see [bin/README_ENGINES.md](bin/README_ENGINES.md)):
```bash
python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --mode three_towers
```

### 5. Batch Prediction from CSV
```bash
python predict.py --input examples/test_cases.csv --output predictions.csv --mode xtb_only
```

### 6. Downstream `pKaLearn` Pre-Conditioning / Coupled Prediction
```bash
python pkalearn_coupling/tautlearn_pkalearn.py --smiles "O=C1CCCC(=O)C1" --precondition_only
# With local MoitessierLab/pKaLearn clone:
python pkalearn_coupling/tautlearn_pkalearn.py --smiles "O=C1CCCC(=O)C1" --pkalearn_dir /path/to/pKaLearn --pH 7.4
```

---

## 🐍 Python API Usage

```python
from tautomer_predictor import TautomerPredictor

# 1. Initialize predictor (loads HS²-Taut weights and scalers)
predictor = TautomerPredictor()

# 2. 2D Triage
triage = predictor.triage_check("OC1=CC=CC=N1", "O=C1NC=CC=C1")
print(f"Domain: {triage['domain']} ({triage['subset']}) | Expected MAE: {triage['expected_mae']} kcal/mol")

# 3. Pairwise Prediction (automatically forwards formal charge --chrg q)
result = predictor.predict(
    smiles_A="OC1=CC=CC=N1",
    smiles_B="O=C1NC=CC=C1",
    mode="xtb_only",       # or "three_towers"
    temperature=298.15,    # Kelvin
    solvent="water"        # ALPB solvent
)
predictor.print_report(result)

# 4. Single-SMILES Enumeration & Boltzmann Ranking
ranked = predictor.rank_tautomers("O=C1CCCC(=O)C1")
print("Dominant aqueous tautomer:", ranked["dominant_smiles"])
```

---

## 📁 Directory Structure

```text
TautLearn/
├── data_curation/                     # Data Management Plan (DMP) curation & reproduction
│   ├── raw_data/                      # Authentic benchmark & sample raw datasets
│   ├── benchmarks/                    # Curated TautoBase (539) & SAMPL2 (28)
│   ├── scalers/                       # Fitted standard score feature scalers
│   ├── 00_extract_raw_frag20_taut.py  # Stage 00: Raw .pl partition extraction
│   ├── 01_curate_frag20_funnel.py     # Stage 01: Table S1 downsampling funnel
│   ├── 02_run_conformer_and_xtb.py    # Stage 02: 3D conformer & GFN2-xTB featurization
│   ├── 02b_run_gxtb_and_merge.py      # Stage 02b: g-xTB descriptor integration
│   ├── 03_build_scaffold_pt_dataset.py# Stage 03: Scaffold split & PyG serialization
│   ├── 03b_fit_scalers.py             # Stage 03b: Empirical feature scalers
│   ├── 04_curate_benchmark_datasets.py# Stage 04: TautoBase & SAMPL2 curation
│   ├── 05_train_hydra_resgnn.py       # Stage 05: Model training pipeline
│   ├── 06_calibrate_and_evaluate.py   # Stage 06: SAMPL2 calibration & TautoBase triage
│   ├── 07_master_reproduce.py         # Stage 07: One-command master reproduction runner
│   └── protocol.txt                   # Detailed execution protocol
├── pkalearn_coupling/                 # Downstream pKaLearn coupling module & benchmarks
│   ├── benchmarks/                    # Verified blind_2x2_summary & factorial CSVs
│   ├── tautlearn_pkalearn.py          # Charge-safe E1 + TautLearn + pKaLearn wrapper
│   └── README.md                      # Coupling usage & benchmark documentation
├── notebooks/
│   └── TautLearn_Quickstart.ipynb     # Google Colab notebook
├── bin/
│   ├── xtb.exe                        # Pre-compiled xTB 6.7.1 (Windows)
│   ├── libiomp5md.dll                 # Intel OpenMP runtime
│   └── README_ENGINES.md              # Instructions for Linux & WSL setup
├── models/
│   ├── hs2_taut_best.pth              # Trained HS²-Taut PyTorch model weights
│   └── scalers/                       # Feature normalization scalers
├── examples/
│   ├── test_cases.csv                 # Curated validation pairs across 3 tiers
│   └── test_predictions.csv           # Reference execution output
├── tautomer_predictor.py              # Core TautLearn / HS²-Taut prediction engine
├── predict.py                         # Command-line interface
├── verify_installation.py             # Self-test diagnostic script
├── CASE_STUDIES.md                    # Validation cases walkthrough
├── TOC_TautLearn.png                  # Graphical abstract / TOC graphic
├── README.md                          # English documentation
├── README_CN.md                       # Chinese documentation
└── README_FR.md                       # French documentation
```

---

## 🏛️ Data Management Plan (DMP) & References

This open-source repository operates in tandem with the institutional **Data Management Plan (DMP)** of the Moitessier Research Group at McGill University:

* **GitHub Repository (`TautLearn`)**: Packages pre-trained `HS²-Taut` weights (`models/hs2_taut_best.pth`), pre-compiled xTB binaries (`bin/xtb.exe`), `pkalearn_coupling/`, Google Colab notebooks, and the `data_curation/` verification suite.
* **Institutional DMP Archive**: Preserves complete scientific data provenance (Frag20-Taut, TautoBase, and SAMPL2) complying with Canadian funding mandates (Tri-Agency / FRQNT).

Key primary data & downstream software references:
1. **Frag20-Taut**: *"Fast and Accurate Prediction of Tautomer Ratios in Aqueous Solution via a Siamese Neural Network"*, *J. Chem. Theory Comput.* **2025**, 21 (6), 3132–3142 ([ACS JCTC](https://pubs.acs.org/jctcce/article/21/6/3132/3775827/Fast-and-Accurate-Prediction-of-Tautomer-Ratios-in)).
2. **TautoBase**: Wahl, J.; Sander, T. *J. Chem. Inf. Model.* **2020**, 60 (9), 4172–4189 ([DOI: 10.1021/acs.jcim.0c00713](https://doi.org/10.1021/acs.jcim.0c00713)).
3. **SAMPL2**: Geballe, M. T.; Guthrie, J. P. *J. Comput. Aided Mol. Des.* **2010**, 24 (4), 259–279 ([DOI: 10.1007/s10822-010-9350-8](https://link.springer.com/article/10.1007/s10822-010-9350-8)).
4. **pKaLearn**: Genzling, J.; Luo, Z.; Weiser, B.; Moitessier, N. *"Development of a pKa predictor (pKaLearn) by leveraging teaching experience to improve machine learning"*, *Communications Chemistry* **2026**, 9, 181 ([MoitessierLab/pKaLearn](https://github.com/MoitessierLab/pKaLearn)).

---

## 📖 Citation

If you use **TautLearn** in your research, please cite our ChemRxiv preprint:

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

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
