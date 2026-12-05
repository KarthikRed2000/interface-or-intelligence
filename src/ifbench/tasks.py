"""Task suite. Prompts never name library functions, so the same text works in every condition.

failure_mode describes what happens with raw RDKit when an agent takes the obvious path:
  silent - a plausible but wrong answer with no error (default excludes H, salt kept, radius 3 ...)
  loud   - RDKit returns None / raises, so the agent must notice and handle it
  none   - straightforward if you know the API

Ground truth comes from the reference functions below (run `python -m ifbench.tasks`
to recompute and save data/ground_truth.json). References are written from first
principles where the library default is the trap.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from statistics import mean
from typing import Any, Callable

from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import AllChem, Crippen, Descriptors, rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.Scaffolds import MurckoScaffold

RDLogger.DisableLog("rdApp.*")
GROUND_TRUTH = Path(__file__).resolve().parents[2] / "data" / "ground_truth.json"

IBUPROFEN = "CC(C)Cc1ccc(cc1)C(C)C(=O)O"
CAFFEINE = "Cn1cnc2c1c(=O)n(C)c(=O)n2C"
ASPIRIN = "CC(=O)Oc1ccccc1C(=O)O"
SALICYLIC = "Oc1ccccc1C(=O)O"
NICOTINE = "CN1CCC[C@H]1c1cccnc1"
MENTHOL_FLAT = "CC(C)C1CCC(C)CC1O"
IMATINIB = "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"
ATORVASTATIN = "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)c(-c2ccc(F)cc2)n1CC[C@@H](O)C[C@@H](O)CC(=O)O"
DICLOFENAC_NA = "[Na+].[O-]C(=O)Cc1ccccc1Nc1c(Cl)cccc1Cl"
METHIONINE = "CSCC[C@H](N)C(=O)O"

MIXED_VALIDITY = [
    "CCO",
    "c1ccccc1C(=O)O",
    "C1CC",               # unclosed ring
    "CC(C)(C)(C)(C)C",    # pentavalent carbon
    "CC(=O)Nc1ccc(O)cc1",
    "c1cccc1",            # cannot be kekulized
    "OC(=O)C(N)Cc1ccccc1",
    "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
    "C(C",                # unbalanced parenthesis
]

SCREEN = [
    "CC(=O)Oc1ccccc1C(=O)O",
    "CC1=CC=CC=C1",            # toluene in Kekule form
    "c1ccncc1",                # pyridine: aromatic but not benzene
    "C1CCCCC1",                # cyclohexane
    "c1ccc2ccccc2c1",          # naphthalene
    "OC(=O)CCC(=O)O",          # succinic acid
    "CC(=O)OCC",               # ethyl acetate (ester, not acid)
    "[O-]C(=O)c1ccccc1",       # benzoate anion (not a neutral COOH)
    "OC(=O)c1ccc(cc1)N",
    "C1=CC=C(C=C1)CN",         # benzylamine in Kekule form
]

DUPLICATES = [
    "OCC", "CCO", "C(O)C", "c1ccccc1", "C1=CC=CC=C1",
    "C[C@H](N)C(=O)O", "N[C@@H](C)C(=O)O", "C[C@@H](N)C(=O)O", "CC(N)C(=O)O", "OC(=O)C(C)N",
]

SIMILARITY_POOL = [
    "CC(=O)Nc1ccc(O)cc1",
    "Oc1ccccc1C(=O)OC",
    "CC(C)Cc1ccc(cc1)C(C)C(=O)O",
    "O=C(O)c1ccccc1O",
    "CC(=O)Oc1ccccc1",
]

RO5_SET = [IBUPROFEN, ATORVASTATIN, IMATINIB, CAFFEINE,
           "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCC(=O)OCCCCCCCCCCCCCCCCCCCC",
           "OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O"]


# Compound library for the multi-step "hard" tier: salts, unspecified stereo, invalid entries.
LIBRARY = [
    "CC(=O)Oc1ccccc1C(=O)O",
    "[Na+].[O-]C(=O)Cc1ccccc1Nc1c(Cl)cccc1Cl",
    "CN1CCC[C@H]1c1cccnc1.Cl",
    "CC(C)Cc1ccc(cc1)C(C)C(=O)O",
    "C1CC(N",
    "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1",
    "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)c(-c2ccc(F)cc2)n1CC[C@@H](O)C[C@@H](O)CC(=O)O",
    "OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O",
    "CN(C)(C)(C)C",
    "CC(=O)Nc1ccc(O)cc1",
    "C[C@H](N)C(=O)O",
    "CC(N)Cc1ccccc1.OS(=O)(=O)O",
    "COc1ccc2[nH]cc(CCN(C)C)c2c1",
    "C1=CC=CC=C1C(=O)O)",
]
RXN_AMIDE = "[C:1](=O)[OH].[N;H1,H2;!$(NC=O):2]>>[C:1](=O)[N:2]"
ACIDS = ["OC(=O)c1ccccc1", "OC(=O)CCC(=O)O", "CC(=O)O"]
AMINES = ["NCc1ccccc1", "C1CCNCC1", "CN(C)C"]
RANK_POOL = ["Oc1ccccc1C(=O)O", "CC(=O)Oc1ccccc1", "CC(=O)Nc1ccc(O)cc1", "COC(=O)c1ccccc1O",
             "CC(=O)Oc1ccccc1C(=O)OC", "OC(=O)c1ccccc1", "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "CC(=O)Oc1ccc(cc1)C(=O)O"]


def M(s: str):
    return Chem.MolFromSmiles(s)


def _ecfp4(s: str):
    return AllChem.GetMorganGenerator(radius=2, fpSize=2048).GetFingerprint(M(s))


def _valid_library() -> list[str]:
    return [s for s in LIBRARY if M(s) is not None]


def _parent(s: str):
    """Largest fragment (by heavy atoms), then neutralized."""
    return rdMolStandardize.Uncharger().uncharge(rdMolStandardize.LargestFragmentChooser().choose(M(s)))


def _amide_library() -> int:
    rxn = AllChem.ReactionFromSmarts(RXN_AMIDE)
    prods = set()
    for a in ACIDS:
        for b in AMINES:
            for ps in rxn.RunReactants((M(a), M(b))):
                p = ps[0]
                Chem.SanitizeMol(p)
                prods.add(Chem.MolToSmiles(p))
    return len(prods)


def _lipinski_violations(s: str) -> int:
    m = M(s)
    donors = sum(a.GetTotalNumHs() for a in m.GetAtoms() if a.GetSymbol() in ("N", "O"))
    acceptors = sum(1 for a in m.GetAtoms() if a.GetSymbol() in ("N", "O"))
    return (int(Descriptors.MolWt(m) > 500) + int(Crippen.MolLogP(m) > 5)
            + int(donors > 5) + int(acceptors > 10))


@dataclass
class Task:
    id: str
    prompt: str
    answer_format: str             # shown to the agent
    grader: str                    # float | int | str | smiles | int_list | bool | str_list
    reference: Callable[[], Any] = field(repr=False)
    failure_mode: str = "none"     # silent | loud | none
    category: str = "descriptor"
    abs_tol: float = 0.0
    rel_tol: float = 0.0

    def public(self) -> dict:
        d = asdict(self)
        d.pop("reference")
        return d


TASKS: list[Task] = [
    # ---------------------------------------------------------------- descriptors
    Task("mw_basic", f"What is the average molecular weight (g/mol) of the molecule with SMILES {IBUPROFEN}?",
         "a number", "float", lambda: Descriptors.MolWt(M(IBUPROFEN)), abs_tol=0.05),
    Task("exact_mass", f"What is the monoisotopic mass (Da) of {CAFFEINE}?",
         "a number", "float", lambda: Descriptors.ExactMolWt(M(CAFFEINE)), abs_tol=0.002),
    Task("logp", f"What is the Wildman-Crippen logP of {ASPIRIN}?",
         "a number", "float", lambda: Crippen.MolLogP(M(ASPIRIN)), abs_tol=0.01),
    Task("tpsa", f"What is the topological polar surface area (Ertl TPSA, N and O contributions only) of {IMATINIB}?",
         "a number in square angstroms", "float", lambda: rdMolDescriptors.CalcTPSA(M(IMATINIB)), abs_tol=0.1),
    Task("formula", f"What is the molecular formula (Hill notation, e.g. C2H6O) of {NICOTINE}?",
         "a string", "str", lambda: rdMolDescriptors.CalcMolFormula(M(NICOTINE))),
    Task("aromatic_rings", f"How many aromatic rings does {IMATINIB} contain?",
         "an integer", "int", lambda: rdMolDescriptors.CalcNumAromaticRings(M(IMATINIB))),
    Task("heavy_atoms", f"How many heavy (non-hydrogen) atoms does {ATORVASTATIN} have?",
         "an integer", "int", lambda: M(ATORVASTATIN).GetNumHeavyAtoms()),
    Task("fsp3", f"What fraction of the carbon atoms in {IBUPROFEN} are sp3-hybridized?",
         "a number between 0 and 1", "float", lambda: rdMolDescriptors.CalcFractionCSP3(M(IBUPROFEN)), abs_tol=0.001),
    Task("inchikey", f"What is the standard InChIKey of {CAFFEINE}?",
         "a string", "str", lambda: Chem.MolToInchiKey(M(CAFFEINE)), category="identifier"),
    Task("formal_charge", "What is the net formal charge of the whole system "
         "'C[N+](C)(C)CCOC(=O)C.[Cl-].[Cl-].[Ca+2].[O-]C(=O)C'?",
         "an integer", "int", lambda: Chem.GetFormalCharge(M("C[N+](C)(C)CCOC(=O)C.[Cl-].[Cl-].[Ca+2].[O-]C(=O)C"))),

    # ---------------------------------------------------------------- silent traps
    Task("total_atoms", f"How many atoms in total, counting every hydrogen, does {IBUPROFEN} have?",
         "an integer", "int", lambda: Chem.AddHs(M(IBUPROFEN)).GetNumAtoms(), failure_mode="silent", category="counting"),
    Task("hydrogen_count", f"How many hydrogen atoms does {CAFFEINE} contain?",
         "an integer", "int", lambda: sum(a.GetTotalNumHs() for a in M(CAFFEINE).GetAtoms()),
         failure_mode="silent", category="counting"),
    Task("explicit_h_atoms", "How many atoms in total (hydrogens included) are in the molecule "
         "[H]OC([H])([H])C([H])([H])[H]?",
         "an integer", "int", lambda: 9, failure_mode="silent", category="counting"),
    Task("stereocenters_unassigned", f"How many tetrahedral stereocenters does {MENTHOL_FLAT} have? Count "
         "every stereocenter, even though the SMILES does not specify their configuration.",
         "an integer", "int",
         lambda: len(Chem.FindMolChiralCenters(M(MENTHOL_FLAT), includeUnassigned=True, useLegacyImplementation=False)),
         failure_mode="silent", category="stereo"),
    Task("salt_parent_mw", f"The SMILES {DICLOFENAC_NA} is a sodium salt. What is the average molecular weight "
         "(g/mol) of the neutral parent acid (counter-ion removed, carboxylate protonated)?",
         "a number", "float",
         lambda: Descriptors.MolWt(rdMolStandardize.Uncharger().uncharge(
             rdMolStandardize.LargestFragmentChooser().choose(M(DICLOFENAC_NA)))),
         failure_mode="silent", category="standardization", abs_tol=0.05),
    Task("ecfp4_similarity", f"What is the Tanimoto similarity between {ASPIRIN} and {SALICYLIC} using ECFP4 "
         "fingerprints folded to 2048 bits?",
         "a number between 0 and 1", "float",
         lambda: DataStructs.TanimotoSimilarity(_ecfp4(ASPIRIN), _ecfp4(SALICYLIC)),
         failure_mode="silent", category="similarity", abs_tol=0.005),
    Task("rxn_distinct_products", "Apply the reaction SMARTS '[C:1](=O)[OH].[OH:2][C:3]>>[C:1](=O)[O:2][C:3]' "
         "to the reactants CC(=O)O and OCCO (in that order). How many chemically distinct products result?",
         "an integer", "int",
         lambda: len({Chem.MolToSmiles(p[0]) for p in AllChem.ReactionFromSmarts(
             "[C:1](=O)[OH].[OH:2][C:3]>>[C:1](=O)[O:2][C:3]").RunReactants((M("CC(=O)O"), M("OCCO")))}),
         failure_mode="silent", category="reaction"),
    Task("benzene_count", "How many of the following molecules contain a benzene ring (a six-membered aromatic "
         f"ring made only of carbon atoms)? {json.dumps(SCREEN)}",
         "an integer", "int",
         lambda: sum(M(s).HasSubstructMatch(Chem.MolFromSmarts("c1ccccc1")) for s in SCREEN),
         failure_mode="silent", category="substructure"),
    Task("neutral_parent_smiles", "Give the canonical SMILES of the neutral parent compound of sodium benzoate, "
         "[Na+].[O-]C(=O)c1ccccc1 (remove the counter-ion and neutralize).",
         "a SMILES string", "smiles", lambda: "O=C(O)c1ccccc1", failure_mode="silent", category="standardization"),
    Task("tpsa_with_s", f"What is the TPSA of {METHIONINE} when sulfur and phosphorus contributions are included?",
         "a number in square angstroms", "float",
         lambda: rdMolDescriptors.CalcTPSA(M(METHIONINE), includeSandP=True), failure_mode="silent", abs_tol=0.1),

    # ---------------------------------------------------------------- invalid input
    Task("invalid_indices", "Which entries of this list are not valid molecules (either unparseable or chemically "
         f"impossible)? {json.dumps(MIXED_VALIDITY)} Give their 0-based indices.",
         "a JSON list of integers in increasing order", "int_list",
         lambda: [i for i, s in enumerate(MIXED_VALIDITY) if M(s) is None], failure_mode="loud", category="validation"),
    Task("mean_mw_valid", "Some entries of this list are not valid molecules. What is the mean average molecular "
         f"weight (g/mol) of the valid ones? {json.dumps(MIXED_VALIDITY)}",
         "a number", "float",
         lambda: mean(Descriptors.MolWt(M(s)) for s in MIXED_VALIDITY if M(s) is not None),
         failure_mode="loud", category="validation", abs_tol=0.05),

    # ---------------------------------------------------------------- substructure / identity
    Task("carboxylic_acid_count", "How many of these molecules contain at least one neutral carboxylic acid group "
         f"(-C(=O)OH)? {json.dumps(SCREEN)}",
         "an integer", "int",
         lambda: sum(M(s).HasSubstructMatch(Chem.MolFromSmarts("[CX3](=O)[OX2H1]")) for s in SCREEN),
         category="substructure"),
    Task("ester_count", "How many ester groups are in CCCC(=O)OCC(COC(=O)CC)OC(=O)C?",
         "an integer", "int",
         lambda: len(M("CCCC(=O)OCC(COC(=O)CC)OC(=O)C").GetSubstructMatches(Chem.MolFromSmarts("[#6][CX3](=O)[OX2][#6]"))),
         category="substructure"),
    Task("aromatic_atoms_kekule", "How many aromatic atoms does the molecule C1=CC=C2C=CC=CC2=C1 have?",
         "an integer", "int", lambda: sum(a.GetIsAromatic() for a in M("C1=CC=C2C=CC=CC2=C1").GetAtoms()),
         category="substructure"),
    Task("nitrogen_total", f"How many nitrogen atoms are there in total across these molecules? {json.dumps([CAFFEINE, IMATINIB, NICOTINE])}",
         "an integer", "int",
         lambda: sum(a.GetSymbol() == "N" for s in [CAFFEINE, IMATINIB, NICOTINE] for a in M(s).GetAtoms()),
         category="counting"),
    Task("unique_count", "How many distinct molecules are in this list? Different SMILES for the same molecule count "
         f"once; different stereoisomers count separately. {json.dumps(DUPLICATES)}",
         "an integer", "int", lambda: len({Chem.MolToSmiles(M(s)) for s in DUPLICATES}), category="identifier"),
    Task("same_stereoisomer", "Do C[C@H](N)C(=O)O and N[C@H](C(=O)O)C represent the same stereoisomer?",
         "true or false", "bool",
         lambda: Chem.MolToSmiles(M("C[C@H](N)C(=O)O")) == Chem.MolToSmiles(M("N[C@H](C(=O)O)C")),
         category="stereo"),
    Task("cip_labels", "Give the CIP labels (R or S) of the stereocenters of "
         "C[C@@H](O)[C@H](N)C(=O)O, ordered by atom index in the SMILES.",
         "a JSON list of strings, e.g. [\"R\", \"S\"]", "str_list",
         lambda: [lab for _, lab in Chem.FindMolChiralCenters(M("C[C@@H](O)[C@H](N)C(=O)O"), useLegacyImplementation=False)],
         category="stereo"),
    Task("most_similar", f"Which molecule in this list is most similar to {ASPIRIN} by ECFP4 (2048-bit) Tanimoto "
         f"similarity? {json.dumps(SIMILARITY_POOL)} Give its 0-based index.",
         "an integer", "int",
         lambda: max(range(len(SIMILARITY_POOL)),
                     key=lambda i: DataStructs.TanimotoSimilarity(_ecfp4(ASPIRIN), _ecfp4(SIMILARITY_POOL[i]))),
         category="similarity"),
    Task("murcko_scaffold", f"Give the Bemis-Murcko scaffold of {IMATINIB} as a SMILES string.",
         "a SMILES string", "smiles", lambda: Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(M(IMATINIB))),
         category="scaffold"),
    Task("amide_product", "Apply the reaction SMARTS '[C:1](=O)[OH].[N;H1,H2:2]>>[C:1](=O)[N:2]' to benzoic acid "
         "(OC(=O)c1ccccc1) and piperidine (C1CCNCC1). Give the product SMILES.",
         "a SMILES string", "smiles",
         lambda: Chem.MolToSmiles(M("O=C(c1ccccc1)N1CCCCC1")), category="reaction"),

    # ---------------------------------------------------------------- rule of five
    Task("lipinski_violations", f"How many Lipinski rule-of-five violations does {ATORVASTATIN} have? Use Lipinski's "
         "original definitions: MW > 500, Wildman-Crippen logP > 5, H-bond donors > 5 (donors = number of hydrogens on "
         "N and O atoms), H-bond acceptors > 10 (acceptors = number of N and O atoms).",
         "an integer", "int", lambda: _lipinski_violations(ATORVASTATIN), category="druglikeness"),
    Task("ro5_pass_count", "How many of these molecules pass Lipinski's rule of five (at most one violation; MW > 500, "
         "Wildman-Crippen logP > 5, donors > 5 where donors = hydrogens on N and O, acceptors > 10 where acceptors = "
         f"N and O atoms)? {json.dumps(RO5_SET)}",
         "an integer", "int", lambda: sum(_lipinski_violations(s) <= 1 for s in RO5_SET), category="druglikeness"),

    # ---------------------------------------------------------------- hard tier: multi-step pipelines
    Task("hard_parent_mean_mw", "Here is a compound library: " + json.dumps(LIBRARY) + " Some entries are not valid "
         "molecules; ignore them. For each valid entry, take its parent compound: keep the largest fragment (most heavy "
         "atoms), then neutralize charges by adding or removing hydrogens. What is the mean average molecular weight "
         "(g/mol) of these parent compounds?",
         "a number", "float", lambda: mean(Descriptors.MolWt(_parent(s)) for s in _valid_library()),
         failure_mode="silent", category="hard", abs_tol=0.05),
    Task("hard_invalid_count", "How many entries of this library are not valid molecules (unparseable, or chemically "
         "impossible such as a carbon or nitrogen with too many bonds)? " + json.dumps(LIBRARY),
         "an integer", "int", lambda: sum(M(s) is None for s in LIBRARY), failure_mode="loud", category="hard"),
    Task("hard_undefined_stereo", "In this library, ignoring invalid entries, how many molecules have at least one "
         "tetrahedral stereocenter whose configuration is not specified in the SMILES? " + json.dumps(LIBRARY),
         "an integer", "int",
         lambda: sum(any(lab == "?" for _, lab in Chem.FindMolChiralCenters(
             M(s), includeUnassigned=True, useLegacyImplementation=False)) for s in _valid_library()),
         failure_mode="silent", category="hard"),
    Task("hard_total_hydrogens", "For every valid entry of this library, take its parent compound (largest fragment, "
         "then neutralized). How many hydrogen atoms do all these parent compounds contain in total? " + json.dumps(LIBRARY),
         "an integer", "int",
         lambda: sum(a.GetTotalNumHs() for s in _valid_library() for a in _parent(s).GetAtoms()),
         failure_mode="silent", category="hard"),
    Task("hard_filter_count", "For every valid entry of this library, take its parent compound (largest fragment, then "
         "neutralized). How many parent compounds have average molecular weight <= 300 g/mol, TPSA (N and O only) <= "
         "60, and at least one aromatic ring? " + json.dumps(LIBRARY),
         "an integer", "int",
         lambda: sum(Descriptors.MolWt(p) <= 300 and rdMolDescriptors.CalcTPSA(p) <= 60
                     and rdMolDescriptors.CalcNumAromaticRings(p) >= 1
                     for p in (_parent(s) for s in _valid_library())),
         failure_mode="silent", category="hard"),
    Task("hard_similarity_rank", f"Rank these molecules by ECFP4 (2048-bit) Tanimoto similarity to {ASPIRIN}, most "
         f"similar first: {json.dumps(RANK_POOL)}. Give the 0-based indices of the top five, in order.",
         "a JSON list of five integers", "int_list_ordered",
         lambda: sorted(range(len(RANK_POOL)), key=lambda i: -DataStructs.TanimotoSimilarity(
             _ecfp4(ASPIRIN), _ecfp4(RANK_POOL[i])))[:5],
         failure_mode="silent", category="hard"),
    Task("hard_on_bits", f"How many bits are set in the ECFP4 fingerprint (folded to 2048 bits) of {IMATINIB}?",
         "an integer", "int", lambda: _ecfp4(IMATINIB).GetNumOnBits(), failure_mode="silent", category="hard"),
    Task("hard_amide_library", f"Apply the reaction SMARTS '{RXN_AMIDE}' to every pair of one acid from "
         f"{json.dumps(ACIDS)} and one amine from {json.dumps(AMINES)} (acid first). Some pairs do not react. How many "
         "chemically distinct products are formed in total over all pairs?",
         "an integer", "int", _amide_library, failure_mode="silent", category="hard"),
]

TASKS_BY_ID = {t.id: t for t in TASKS}
assert len(TASKS_BY_ID) == len(TASKS), "duplicate task ids"


def compute_ground_truth() -> dict[str, Any]:
    return {t.id: t.reference() for t in TASKS}


def load_ground_truth() -> dict[str, Any]:
    if not GROUND_TRUTH.exists():
        save_ground_truth()
    return json.loads(GROUND_TRUTH.read_text())


def save_ground_truth() -> None:
    GROUND_TRUTH.parent.mkdir(parents=True, exist_ok=True)
    gt = compute_ground_truth()
    GROUND_TRUTH.write_text(json.dumps(gt, indent=2, default=float) + "\n")


if __name__ == "__main__":
    save_ground_truth()
    for k, v in load_ground_truth().items():
        t = TASKS_BY_ID[k]
        print(f"{k:28s} {t.failure_mode:7s} {v}")
