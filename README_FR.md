# TautLearn : Cadre Informé par la Physique pour la Prédiction des Rapports Tautomères en Phase Aqueuse via Apprentissage Δ Semi-Empirique Hybride (`HS²-Taut`) et Criblage Hiérarchique

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue.svg?logo=github)](https://github.com/MoitessierLab/TautLearn)
[![ChemRxiv](https://img.shields.io/badge/ChemRxiv-10.26434%2Fchemrxiv.15013430%2Fv1-B31B1B.svg)](https://chemrxiv.org/doi/full/10.26434/chemrxiv.15013430/v1)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Langues / Languages / 语言版本** : [English](README.md) | [中文 (Chinese)](README_CN.md) | [Français (French)](README_FR.md)

<p align="center">
  <img src="TOC_TautLearn.png" alt="Résumé graphique TautLearn (TOC)" width="780"/>
</p>

**TautLearn** est un cadre open-source d'apprentissage automatique informé par la physique — propulsé par l'architecture neuronale multi-tours **`HS²-Taut`** — conçu pour prédire les différences d'énergie libre tautomère en phase aqueuse (**$\Delta G_{\text{aq}}$**), les constantes d'équilibre (**$K_{\text{eq}}$**), les populations de Boltzmann, et servir de préconditionneur tautomère pour la prédiction de $\text{p}K_a$ (**pKaLearn**).

$$
\Delta G_{\text{aq}} = -RT \ln K_{\text{eq}}, \quad K_{\text{eq}} = \frac{[\text{Tautomère B}]}{[\text{Tautomère A}]}
$$

---

## ⚡ Démarrage rapide sur Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MoitessierLab/TautLearn/blob/main/notebooks/TautLearn_Quickstart.ipynb)

* **Paires SMILES & Classement** : Prédiction de paires ou énumération/classement complet à partir d'un seul SMILES (`rank_tautomers`).
* **Traitement par lots (CSV)** : Évaluation rapide de jeux de données complets.

---

## 🎯 Domaines d'applicabilité et performances

Sur **TautoBase-539** (MAE globale = **2.55 kcal/mol**) et **DFT-460** (**2.21** vs. référence DFT multi-conformation **2.20 kcal/mol**) :

| Niveau (Tier) | Sous-ensemble / Domaine | Critères | MAE attendue |
| :---: | :--- | :--- | :---: |
| **Tier 1** | **CBH-Taut Subset** (61 paires) | $\|\Delta N_\text{aro}\| = 0$, hybridations et types de liaisons invariants | **1.29 kcal/mol** |
| **Tier 2** | **Normal Subset** (367 paires) | $\|\Delta N_\text{aro}\| = 0$, aromaticité conservée | **1.97 kcal/mol** |
| **Tier 3** | **Risk Zone** (111 paires) | $\|\Delta N_\text{aro}\| > 0$, transition d'aromaticité | **5.14 kcal/mol** *(Update is coming soon)* |

Comfort Zone globale (428 paires) : MAE = **1.87 kcal/mol**.

---

## 🔗 Couplage en aval avec pKaLearn

Couplé en amont de [**MoitessierLab/pKaLearn**](https://github.com/MoitessierLab/pKaLearn) (Genzling et al., *Commun. Chem.* **2026**, 9, 181) en inférence aveugle (`pH = 7.4`, `model_4-4.pth`) :
* **`test_set_noC` (OOD sans fuite, $N = 2,100$)** : Aucune dégradation sur les `1,962` molécules non discordantes ; MAE réduite de `1.213` à **`1.127`** (et de `1.405` à **`1.122`** après perturbation) avec **`0` échec**, éliminant les `29` plantages causés par la canonicalisation RDKit.
* **`Novartis` (Test de contrainte sur médicaments chargés, $N = 171$, `65.5%` `+1`)** : Restaure la MAE perturbée de `2.989` à **`1.893`** (RMSE = **`3.406`**), grâce au transfert de charge formelle `--chrg q`.
* **`TautoBase-885`** : Réduit les écarts $|\Delta \text{p}K_a| \ge 1.0$ de **`61.8%` à `3.8%`**.

Voir [`pkalearn_coupling/README.md`](pkalearn_coupling/README.md).

---

## 💻 Installation & Utilisation

```bash
git clone https://github.com/MoitessierLab/TautLearn.git
cd TautLearn
pip install -r requirements.txt
python verify_installation.py

python predict.py --smi1 "OC1=CC=CC=N1" --smi2 "O=C1NC=CC=C1" --mode xtb_only
python predict.py --rank "O=C1CCCC(=O)C1"
```

---

## 📖 Citation

Si vous utilisez **TautLearn** dans vos travaux de recherche, veuillez citer notre prépublication ChemRxiv :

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

## 📄 Licence
Ce projet est distribué sous licence MIT — voir le fichier [LICENSE](LICENSE) pour plus de détails.
