# TautLearn + pKaLearn Downstream Coupling

This module couples **TautLearn** (`HS²-Taut`) as a charge-aware aqueous tautomer pre-conditioner ahead of [**MoitessierLab/pKaLearn**](https://github.com/MoitessierLab/pKaLearn) (Genzling et al., *Commun. Chem.* **2026**, 9, 181).

Because 2D graph-attention $\text{p}K_a$ predictors depend directly on the input prototropic drawing and fail when given minor or un-ionizable C–H canonical forms, selecting the thermodynamically dominant aqueous tautomer eliminates canonicalization crashes and restores $\text{p}K_a$ accuracy.

---

## Verified Benchmark Summary (Blind Inference, `pH = 7.4`, `model_4-4.pth`)

All metrics below are reproduced in [`benchmarks/blind_2x2_summary.csv`](benchmarks/blind_2x2_summary.csv) and [`benchmarks/factorial_summary_metrics.csv`](benchmarks/factorial_summary_metrics.csv):

* **Zero-Leakage OOD Benchmark (`test_set_noC`, $N = 2,100$, `0.0%` overlap with `train_set_noC.csv`)**:
  * Leaves all `1,962` non-discordant molecules unchanged (zero collateral degradation: MAE `1.488`).
  * On the `138` neutral discordant tautomers (`Exp 1`): `E1 + TautLearn` lowers blind MAE from `1.213` (`0_Raw`) to `1.127` with `0` crashes, whereas `1_RDKitCanon` degrades MAE to `1.345` and causes **29 feature crashes (`21.0%`)** by collapsing enols/lactones into C–H diketones lacking ionizable N/O/S protons.
  * On tautomer-perturbed `test_set_noC` (`Exp 2A`): restores blind MAE from `1.405` down to `1.122` (`0` crashes, `62` improved cases vs `0_Raw`).
* **Large Charged-Drug Perturbation Stress Test (`Novartis`, $N = 171$ perturbable out of `276`, `65.5%` `+1` cations, median `27` heavy atoms, `85.5%` overlap with `train_set_noC.csv`)**:
  * Restores blind MAE from `2.989` down to `1.893` (lowest overall RMSE `3.406`, cutting outliers $\ge 2$ from `96` to `47` with `0` crashes), whereas neutral-only SMIRKS rules (`E2`) corrupt `+1` protonated amides/heterocycles (`MAE = 2.204–2.288`).
  * Molecule-by-molecule auditing confirms `32/35` apparent losses vs. perturbed inputs recovered the exact canonical `Clean_Orig` SMILES.
* **Cross-Tautomer Consistency (`TautoBase`, $N = 885$ aqueous pairs)**:
  * Cuts large cross-tautomer $\text{p}K_a$ discrepancies ($|\Delta \text{p}K_a| \ge 1.0$) from **`61.8%` to `3.8%`**.

---

## Usage

### 1. Pre-Conditioning Only (No `pKaLearn` Clone Required)
```bash
python pkalearn_coupling/tautlearn_pkalearn.py --smiles "O=C1CCCC(=O)C1" --precondition_only
```

### 2. Full Coupled Blind `pH = 7.4` Inference with `pKaLearn`
Clone [MoitessierLab/pKaLearn](https://github.com/MoitessierLab/pKaLearn) locally and point `--pkalearn_dir` (or `PKALEARN_DIR`) to it:
```bash
python pkalearn_coupling/tautlearn_pkalearn.py \
  --smiles "O=C1CCCC(=O)C1" \
  --pkalearn_dir /path/to/pKaLearn \
  --model_name model_4-4.pth \
  --pH 7.4
```

### 3. Python API
```python
from pkalearn_coupling import TautLearnPKaCoupler

coupler = TautLearnPKaCoupler(pkalearn_dir="/path/to/pKaLearn", model_name="model_4-4.pth")
res = coupler.predict_pka_blind("O=C1CCCC(=O)C1", pH=7.4)
print(res["dominant_smiles"], res["tautlearn_pka"])
```
