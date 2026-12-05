"""Every task must be solvable with chemtools, and the grader must accept the right answer."""
import json

import pytest

import chemtools as ct
from ifbench import tasks as T
from ifbench.grading import grade
from ifbench.tasks import TASKS, TASKS_BY_ID, compute_ground_truth

GT = compute_ground_truth()

SOLUTIONS = {
    "mw_basic": lambda: ct.molecular_weight(T.IBUPROFEN),
    "exact_mass": lambda: ct.exact_mass(T.CAFFEINE),
    "logp": lambda: ct.logp(T.ASPIRIN),
    "tpsa": lambda: ct.tpsa(T.IMATINIB),
    "formula": lambda: ct.molecular_formula(T.NICOTINE),
    "aromatic_rings": lambda: ct.aromatic_ring_count(T.IMATINIB),
    "heavy_atoms": lambda: ct.heavy_atom_count(T.ATORVASTATIN),
    "fsp3": lambda: ct.fraction_csp3(T.IBUPROFEN),
    "inchikey": lambda: ct.inchikey(T.CAFFEINE),
    "formal_charge": lambda: ct.formal_charge("C[N+](C)(C)CCOC(=O)C.[Cl-].[Cl-].[Ca+2].[O-]C(=O)C"),
    "total_atoms": lambda: ct.atom_count(T.IBUPROFEN),
    "hydrogen_count": lambda: ct.count_element(T.CAFFEINE, "H"),
    "explicit_h_atoms": lambda: ct.atom_count("[H]OC([H])([H])C([H])([H])[H]"),
    "stereocenters_unassigned": lambda: len(ct.stereocenters(T.MENTHOL_FLAT)),
    "salt_parent_mw": lambda: ct.molecular_weight(ct.neutralize(ct.largest_fragment(T.DICLOFENAC_NA))),
    "ecfp4_similarity": lambda: ct.tanimoto_similarity(T.ASPIRIN, T.SALICYLIC),
    "rxn_distinct_products": lambda: len(ct.run_reaction("[C:1](=O)[OH].[OH:2][C:3]>>[C:1](=O)[O:2][C:3]",
                                                         ["CC(=O)O", "OCCO"])),
    "benzene_count": lambda: sum(ct.has_substructure(s, "c1ccccc1") for s in T.SCREEN),
    "neutral_parent_smiles": lambda: ct.neutralize(ct.largest_fragment("[Na+].[O-]C(=O)c1ccccc1")),
    "tpsa_with_s": lambda: ct.tpsa(T.METHIONINE, include_s_and_p=True),
    "invalid_indices": lambda: json.dumps([d["index"] for d in ct.validate_smiles_list(T.MIXED_VALIDITY)["invalid"]]),
    "mean_mw_valid": lambda: sum(ct.molecular_weight(s) for s in T.MIXED_VALIDITY if ct.is_valid_smiles(s))
    / sum(ct.is_valid_smiles(s) for s in T.MIXED_VALIDITY),
    "carboxylic_acid_count": lambda: sum(ct.has_substructure(s, "C(=O)[OH]") for s in T.SCREEN),
    "ester_count": lambda: ct.count_substructure("CCCC(=O)OCC(COC(=O)CC)OC(=O)C", "[#6]C(=O)O[#6]"),
    "aromatic_atoms_kekule": lambda: ct.count_substructure("C1=CC=C2C=CC=CC2=C1", "a"),
    "nitrogen_total": lambda: sum(ct.count_element(s, "N") for s in [T.CAFFEINE, T.IMATINIB, T.NICOTINE]),
    "unique_count": lambda: len({ct.canonical_smiles(s) for s in T.DUPLICATES}),
    "same_stereoisomer": lambda: str(ct.canonical_smiles("C[C@H](N)C(=O)O") == ct.canonical_smiles("N[C@H](C(=O)O)C")).lower(),
    "cip_labels": lambda: json.dumps([c["label"] for c in ct.stereocenters("C[C@@H](O)[C@H](N)C(=O)O")]),
    "most_similar": lambda: ct.most_similar(T.ASPIRIN, T.SIMILARITY_POOL)["index"],
    "murcko_scaffold": lambda: ct.murcko_scaffold(T.IMATINIB),
    "amide_product": lambda: ct.run_reaction("[C:1](=O)[OH].[N;H1,H2:2]>>[C:1](=O)[N:2]",
                                             ["OC(=O)c1ccccc1", "C1CCNCC1"])[0],
    "lipinski_violations": lambda: ct.lipinski(T.ATORVASTATIN)["violations"],
    "ro5_pass_count": lambda: sum(ct.lipinski(s)["passes"] for s in T.RO5_SET),
    "hard_parent_mean_mw": lambda: _mean([ct.molecular_weight(_parent(s)) for s in _valid()]),
    "hard_invalid_count": lambda: len(ct.validate_smiles_list(T.LIBRARY)["invalid"]),
    "hard_undefined_stereo": lambda: sum(any(c["label"] == "?" for c in ct.stereocenters(s)) for s in _valid()),
    "hard_total_hydrogens": lambda: sum(ct.count_element(_parent(s), "H") for s in _valid()),
    "hard_filter_count": lambda: sum(ct.molecular_weight(p) <= 300 and ct.tpsa(p) <= 60 and ct.aromatic_ring_count(p) >= 1
                                     for p in (_parent(s) for s in _valid())),
    "hard_similarity_rank": lambda: json.dumps(sorted(range(len(T.RANK_POOL)),
                                                      key=lambda i: -ct.tanimoto_similarity(T.ASPIRIN, T.RANK_POOL[i]))[:5]),
    "hard_on_bits": lambda: len(ct.fingerprint_bits(T.IMATINIB)),
    "hard_amide_library": lambda: len(_amide_products()),
}


def _valid():
    return [s for s in T.LIBRARY if ct.is_valid_smiles(s)]


def _parent(s):
    return ct.neutralize(ct.largest_fragment(s))


def _mean(xs):
    return sum(xs) / len(xs)


def _amide_products():
    prods = set()
    for a in T.ACIDS:
        for b in T.AMINES:
            try:
                prods.update(ct.run_reaction(T.RXN_AMIDE, [a, b]))
            except ct.InvalidReactionError:
                pass
    return prods


def test_every_task_has_a_solution():
    assert set(SOLUTIONS) == set(TASKS_BY_ID)


@pytest.mark.parametrize("task_id", sorted(SOLUTIONS))
def test_chemtools_solution_is_graded_correct(task_id):
    task = TASKS_BY_ID[task_id]
    answer = str(SOLUTIONS[task_id]())
    g = grade(task, answer, GT[task_id])
    assert g["correct"], (task_id, answer, GT[task_id], g)


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.id)
def test_reference_answer_grades_correct(task):
    truth = GT[task.id]
    raw = json.dumps(truth) if isinstance(truth, (list, bool)) else str(truth)
    assert grade(task, raw, truth)["correct"]


def test_silent_traps_are_real():
    """The naive raw-RDKit answer must differ from the truth for the silent tasks we can check cheaply."""
    from rdkit import Chem
    from rdkit.Chem import AllChem, DataStructs, Descriptors

    assert Chem.MolFromSmiles(T.IBUPROFEN).GetNumAtoms() != GT["total_atoms"]
    assert Descriptors.MolWt(Chem.MolFromSmiles(T.DICLOFENAC_NA)) != pytest.approx(GT["salt_parent_mw"], abs=0.05)
    assert len(Chem.FindMolChiralCenters(Chem.MolFromSmiles(T.MENTHOL_FLAT))) != GT["stereocenters_unassigned"]
    g = AllChem.GetMorganGenerator(fpSize=2048)  # default radius is 3, not ECFP4's 2
    naive = DataStructs.TanimotoSimilarity(g.GetFingerprint(Chem.MolFromSmiles(T.ASPIRIN)),
                                           g.GetFingerprint(Chem.MolFromSmiles(T.SALICYLIC)))
    assert naive != pytest.approx(GT["ecfp4_similarity"], abs=0.005)
