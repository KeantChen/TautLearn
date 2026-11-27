#!/usr/bin/env python
"""
================================================================================
Filename: pkalearn_coupling/tautlearn_pkalearn.py
Author: Cheng Chen
Description: Standalone downstream coupling module integrating TautLearn
             (HS²-Taut aqueous tautomer ranking with charge-aware --chrg q)
             ahead of MoitessierLab/pKaLearn (Genzling et al., Commun. Chem. 2026).
================================================================================
"""

import os
import re
import sys
import math
import argparse
import logging
from typing import List, Dict, Any, Optional, Tuple

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdFMCS
from rdkit.Chem.MolStandardize import rdMolStandardize

logger = logging.getLogger(__name__)

_COUPLING_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.abspath(os.path.join(_COUPLING_DIR, ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from tautomer_predictor import TautomerPredictor, strip_atom_map_smiles

_KETENE_DIOL_SMARTS = Chem.MolFromSmarts("[#6]=[CX3]([OX2H1])[OX2H1]")


def is_ketene_hydrate_artifact(mol_orig: Chem.Mol, mol_cand: Chem.Mol) -> bool:
    """Detect RDKit artifacts converting -C(=O)OH into geminal ketene hydrates (=C(OH)2)."""
    if mol_orig is None or mol_cand is None or _KETENE_DIOL_SMARTS is None:
        return False
    n_orig = len(mol_orig.GetSubstructMatches(_KETENE_DIOL_SMARTS))
    n_cand = len(mol_cand.GetSubstructMatches(_KETENE_DIOL_SMARTS))
    return n_cand > n_orig


def smart_map_center(
    mol_from: Chem.Mol, mol_to: Chem.Mol, center_idx: int
) -> Tuple[Optional[int], Optional[str]]:
    """
    Symmetry- and prototropic-shift-aware MCS atom mapper for site-specific pKa evaluation.
    """
    if mol_from is None or mol_to is None or center_idx < 0 or center_idx >= mol_from.GetNumAtoms():
        return None, None

    atom_from = mol_from.GetAtomWithIdx(int(center_idx))
    sym_from = atom_from.GetSymbol()
    hs_from = atom_from.GetTotalNumHs()
    chrg_from = atom_from.GetFormalCharge()

    res = rdFMCS.FindMCS(
        [mol_from, mol_to],
        bondCompare=rdFMCS.BondCompare.CompareAny,
        ringMatchesRingOnly=True,
    )
    if not res or not res.smartsString:
        return None, None
    pat = Chem.MolFromSmarts(res.smartsString)
    if pat is None:
        return None, None

    m1 = mol_from.GetSubstructMatch(pat)
    if center_idx not in m1:
        return None, None
    pos = m1.index(center_idx)
    matches2 = mol_to.GetSubstructMatches(pat, uniquify=False)
    if not matches2:
        return None, None

    best_idx = None
    best_score = -1
    for m2 in matches2:
        cand_idx = m2[pos]
        at = mol_to.GetAtomWithIdx(cand_idx)
        if at.GetSymbol() == sym_from and at.GetTotalNumHs() > 0:
            score = (
                10
                + (2 if at.GetTotalNumHs() == hs_from else 0)
                + (1 if at.GetFormalCharge() == chrg_from else 0)
            )
            if score > best_score:
                best_score = score
                best_idx = cand_idx
    if best_idx is not None:
        return best_idx, sym_from

    dist_mat = Chem.GetDistanceMatrix(mol_from)
    m2 = matches2[0]
    best_shift_idx = None
    best_shift_sym = None
    best_dist = 1e9
    for i1, i2 in zip(m1, m2):
        a1 = mol_from.GetAtomWithIdx(i1)
        a2 = mol_to.GetAtomWithIdx(i2)
        if a2.GetSymbol() in ("N", "O", "S") and a2.GetTotalNumHs() > a1.GetTotalNumHs():
            d = float(dist_mat[center_idx][i1])
            if d < best_dist:
                best_dist = d
                best_shift_idx = i2
                best_shift_sym = a2.GetSymbol()

    if best_shift_idx is not None:
        return best_shift_idx, best_shift_sym
    return None, None


def enumerate_tautomers(smiles: str, max_tautomers: int = 50) -> Dict[str, Any]:
    """
    Charge-preserving RDKit TautomerEnumerator (E1) filtering ketene-hydrate (=C(OH)2) artifacts.
    """
    clean_input = strip_atom_map_smiles(smiles)
    mol = Chem.MolFromSmiles(clean_input)
    if mol is None:
        return {
            "input_smiles": smiles,
            "sanitized_smiles": smiles,
            "rdkit_canonical": smiles,
            "num_tautomers": 1,
            "tautomers": [{"smiles": smiles, "is_input": True, "is_rdkit_canonical": True}],
            "status": "fallback",
        }

    san_input = Chem.MolToSmiles(mol, isomericSmiles=True)
    enumerator = rdMolStandardize.TautomerEnumerator()
    enumerator.SetMaxTautomers(int(max_tautomers))

    try:
        canon_mol = enumerator.Canonicalize(mol)
        rdkit_canon = Chem.MolToSmiles(canon_mol, isomericSmiles=True)
    except Exception:
        rdkit_canon = san_input

    try:
        taut_mols = enumerator.Enumerate(mol)
    except Exception:
        taut_mols = [mol]

    seen = {san_input}
    entries = [{
        "smiles": san_input,
        "is_input": True,
        "is_rdkit_canonical": (san_input == rdkit_canon),
    }]

    for tm in taut_mols:
        if is_ketene_hydrate_artifact(mol, tm):
            continue
        try:
            tsmi = Chem.MolToSmiles(tm, isomericSmiles=True)
            if tsmi not in seen:
                seen.add(tsmi)
                entries.append({
                    "smiles": tsmi,
                    "is_input": False,
                    "is_rdkit_canonical": (tsmi == rdkit_canon),
                })
        except Exception:
            continue

    return {
        "input_smiles": smiles,
        "sanitized_smiles": san_input,
        "rdkit_canonical": rdkit_canon,
        "num_tautomers": len(entries),
        "tautomers": entries,
        "status": "success",
    }


def rank_tautomers_aqueous(
    predictor: TautomerPredictor,
    candidates: List[str],
    mode: str = "xtb_only",
    temperature: float = 298.15,
    solvent: str = "water",
) -> Dict[str, Any]:
    """Rank candidate tautomers in water via N-1 star evaluations with formal-charge forwarding."""
    return predictor.rank_tautomers(
        candidates,
        mode=mode,
        temperature=temperature,
        solvent=solvent,
    )


class TautLearnPKaCoupler:
    """
    Upstream aqueous tautomer pre-conditioner coupled with pKaLearn blind (pH = 7.4) inference.
    """

    def __init__(
        self,
        pkalearn_dir: Optional[str] = None,
        model_name: str = "model_4-4.pth",
        tautlearn_mode: str = "xtb_only",
        max_tautomers: int = 50,
        xtb_bin: Optional[str] = None,
        gxtb_cmd: Optional[str] = None,
        device: Optional[str] = None,
    ):
        self.pkalearn_dir = pkalearn_dir or os.environ.get("PKALEARN_DIR")
        self.model_name = model_name
        self.tautlearn_mode = tautlearn_mode
        self.max_tautomers = int(max_tautomers)
        self.predictor = TautomerPredictor(xtb_bin=xtb_bin, gxtb_cmd=gxtb_cmd, device=device)
        self._pka_predict_fn = None

    def _load_pkalearn_predict(self):
        if self._pka_predict_fn is not None:
            return self._pka_predict_fn
        if not self.pkalearn_dir or not os.path.isdir(self.pkalearn_dir):
            raise FileNotFoundError(
                "pKaLearn directory not configured or not found. "
                "Clone https://github.com/MoitessierLab/pKaLearn and pass --pkalearn_dir or set PKALEARN_DIR."
            )
        gnn_dir = os.path.join(self.pkalearn_dir, "GNN")
        if self.pkalearn_dir not in sys.path:
            sys.path.insert(0, self.pkalearn_dir)
        if os.path.isdir(gnn_dir) and gnn_dir not in sys.path:
            sys.path.insert(0, gnn_dir)
        from predict import predict as pka_predict
        self._pka_predict_fn = pka_predict
        return self._pka_predict_fn

    def precondition_smiles(self, smiles: str) -> Dict[str, Any]:
        """Enumerate tautomers (E1, charge-safe) and select the Top-1 aqueous species."""
        enum_res = enumerate_tautomers(smiles, max_tautomers=self.max_tautomers)
        cands = [t["smiles"] for t in enum_res["tautomers"]]
        rank_res = rank_tautomers_aqueous(self.predictor, cands, mode=self.tautlearn_mode)
        return {
            "input_smiles": smiles,
            "sanitized_smiles": enum_res["sanitized_smiles"],
            "dominant_smiles": rank_res["dominant_smiles"],
            "rdkit_canonical_smiles": enum_res["rdkit_canonical"],
            "num_candidates": rank_res["num_candidates"],
            "is_single_dominant": rank_res["is_single_dominant"],
            "ranked_candidates": rank_res["ranked_candidates"],
        }

    def _run_pkalearn_single_blind(self, smi: str, pH: float = 7.4) -> Optional[float]:
        """Execute pKaLearn predict(mode='pH') sequentially (avoiding pickle file contention)."""
        pka_fn = self._load_pkalearn_predict()
        model_dir = os.path.join(self.pkalearn_dir, "Model")
        df_in = pd.DataFrame({"Smiles": [smi]})
        try:
            pka_vals, _ = pka_fn(
                df_in,
                mode="pH",
                pH=pH,
                model_dir=model_dir,
                model_name=self.model_name,
            )
            if pka_vals:
                val = pka_vals[0]
                if val is not None and not pd.isna(val) and str(val).strip().lower() not in ("nan", "n/a", "none", ""):
                    return float(val)
        except Exception as exc:
            logger.warning(f"pKaLearn inference failed on '{smi}': {exc}")
        return None

    def predict_pka_blind(self, smiles: str, pH: float = 7.4) -> Dict[str, Any]:
        """Run upstream TautLearn conditioning followed by sequential pKaLearn blind inference."""
        pre = self.precondition_smiles(smiles)
        raw_smi = pre["sanitized_smiles"]
        dom_smi = pre["dominant_smiles"]
        rdk_smi = pre["rdkit_canonical_smiles"]

        raw_pka = self._run_pkalearn_single_blind(raw_smi, pH=pH)
        tautlearn_pka = raw_pka if dom_smi == raw_smi else self._run_pkalearn_single_blind(dom_smi, pH=pH)
        if rdk_smi == raw_smi:
            rdkit_pka = raw_pka
        elif rdk_smi == dom_smi:
            rdkit_pka = tautlearn_pka
        else:
            rdkit_pka = self._run_pkalearn_single_blind(rdk_smi, pH=pH)

        return {
            "raw_smiles": raw_smi,
            "dominant_smiles": dom_smi,
            "rdkit_canonical_smiles": rdk_smi,
            "raw_pka": raw_pka,
            "tautlearn_pka": tautlearn_pka,
            "rdkit_pka": rdkit_pka,
            "tautomer_profile": pre["ranked_candidates"],
        }


def main():
    parser = argparse.ArgumentParser(description="TautLearn + pKaLearn Downstream Coupling CLI")
    parser.add_argument("--smiles", "-s", type=str, default=None, help="Single input SMILES")
    parser.add_argument("--input", "-i", type=str, default=None, help="Input CSV with 'Smiles' or 'SMILES' column")
    parser.add_argument("--output", "-o", type=str, default="tautlearn_pkalearn_out.csv", help="Output CSV path")
    parser.add_argument("--precondition_only", action="store_true", help="Only enumerate and rank aqueous tautomers without calling pKaLearn")
    parser.add_argument("--pkalearn_dir", type=str, default=None, help="Path to local MoitessierLab/pKaLearn clone")
    parser.add_argument("--model_name", type=str, default="model_4-4.pth", help="pKaLearn checkpoint filename")
    parser.add_argument("--pH", type=float, default=7.4, help="Target pH for blind pKaLearn inference (default: 7.4)")
    parser.add_argument("--mode", type=str, default="xtb_only", choices=["xtb_only", "three_towers"], help="TautLearn scoring mode")
    parser.add_argument("--max_tautomers", type=int, default=50, help="Max tautomers per molecule (default: 50)")
    args = parser.parse_args()

    if not args.smiles and not args.input:
        parser.error("Provide either --smiles or --input CSV.")

    coupler = TautLearnPKaCoupler(
        pkalearn_dir=args.pkalearn_dir,
        model_name=args.model_name,
        tautlearn_mode=args.mode,
        max_tautomers=args.max_tautomers,
    )

    if args.smiles:
        if args.precondition_only:
            res = coupler.precondition_smiles(args.smiles)
            print(f"[TautLearn Precondition] Input: {args.smiles}")
            print(f"  Dominant (Top-1): {res['dominant_smiles']} (Candidates: {res['num_candidates']})")
            print(f"  RDKit Canonical:  {res['rdkit_canonical_smiles']}")
            for c in res["ranked_candidates"]:
                print(f"    Rank {c['rank']}: dG={c['relative_G_kcal']:.3f} kcal/mol | Pop={c['population_pct']:.2f}% | {c['smiles']}")
        else:
            res = coupler.predict_pka_blind(args.smiles, pH=args.pH)
            print(f"[TautLearn + pKaLearn (pH={args.pH})] Input: {args.smiles}")
            print(f"  0_Raw SMILES:      {res['raw_smiles']} -> pKa = {res['raw_pka']}")
            print(f"  1_RDKitCanon:      {res['rdkit_canonical_smiles']} -> pKa = {res['rdkit_pka']}")
            print(f"  E1 + TautLearn:    {res['dominant_smiles']} -> pKa = {res['tautlearn_pka']}")
        return

    df = pd.read_csv(args.input)
    smi_col = next((c for c in ["Smiles", "SMILES", "smiles"] if c in df.columns), None)
    if smi_col is None:
        raise ValueError(f"Could not find SMILES column in {args.input}: {list(df.columns)}")

    rows = []
    for idx, row in df.iterrows():
        smi = str(row[smi_col]).strip()
        if args.precondition_only:
            r = coupler.precondition_smiles(smi)
            rows.append({
                "input_smiles": smi,
                "dominant_smiles": r["dominant_smiles"],
                "rdkit_canonical_smiles": r["rdkit_canonical_smiles"],
                "num_candidates": r["num_candidates"],
                "top1_pop_pct": r["ranked_candidates"][0]["population_pct"],
            })
        else:
            r = coupler.predict_pka_blind(smi, pH=args.pH)
            rows.append({
                "input_smiles": smi,
                "dominant_smiles": r["dominant_smiles"],
                "rdkit_canonical_smiles": r["rdkit_canonical_smiles"],
                "raw_pka": r["raw_pka"],
                "rdkit_pka": r["rdkit_pka"],
                "tautlearn_pka": r["tautlearn_pka"],
            })
    pd.DataFrame(rows).to_csv(args.output, index=False)
    print(f"[TautLearn + pKaLearn] Saved {len(rows)} predictions to {args.output}")


if __name__ == "__main__":
    main()
