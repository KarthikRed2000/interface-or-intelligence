"""Core chemtools functions. All of them accept a SMILES string or a Molecule."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Union

from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import AllChem, Crippen, Descriptors, Lipinski, rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.Scaffolds import MurckoScaffold

from .errors import (
    EmbeddingError,
    InvalidReactionError,
    InvalidSmartsError,
    InvalidSmilesError,
)

# chemtools reports problems through exceptions, so RDKit's own log output is
# switched off to keep the agent's console clean.
RDLogger.DisableLog("rdApp.*")


@dataclass(frozen=True)
class Molecule:
    """A parsed, sanitized molecule. Create it with chemtools.parse(smiles).

    Attributes:
        smiles: canonical SMILES of the molecule.
        input_smiles: the string you passed in.
    """

    smiles: str
    input_smiles: str
    _mol: object  # rdkit Mol; private

    def __repr__(self) -> str:
        return f"Molecule('{self.smiles}')"


MolLike = Union[str, Molecule]


# ---------------------------------------------------------------- parsing

def _smiles_syntax_hint(smiles: str) -> str:
    hints = []
    if smiles.count("(") != smiles.count(")"):
        hints.append("unbalanced parentheses")
    if smiles.count("[") != smiles.count("]"):
        hints.append("unbalanced square brackets")
        return "; ".join(hints)
    stripped = re.sub(r"\[[^\]]*\]", "", smiles)  # ring digits inside [] are not ring bonds
    digits = re.findall(r"%\d\d|\d", stripped)
    open_rings = {d for d in set(digits) if digits.count(d) % 2 == 1}
    if open_rings:
        hints.append(f"ring-closure label(s) {sorted(open_rings)} opened but never closed")
    if not smiles.strip():
        hints.append("the string is empty")
    return "; ".join(hints) if hints else "check element symbols and bond characters"


def parse(smiles: MolLike) -> Molecule:
    """Parse a SMILES string into a sanitized Molecule.

    Raises InvalidSmilesError (never returns None) if the string is not valid,
    with the reason: a syntax problem, or a chemistry problem such as a carbon
    with five bonds.

    >>> parse("c1ccccc1O")
    Molecule('Oc1ccccc1')
    """
    if isinstance(smiles, Molecule):
        return smiles
    if not isinstance(smiles, str):
        raise TypeError(f"parse() expects a SMILES string or Molecule, got {type(smiles).__name__}")
    mol = Chem.MolFromSmiles(smiles, sanitize=False)
    if mol is None:
        raise InvalidSmilesError(
            f"Cannot parse SMILES {smiles!r}: syntax error ({_smiles_syntax_hint(smiles)})."
        )
    try:
        Chem.SanitizeMol(mol)
    except Exception as exc:  # RDKit raises several sanitization exception types
        raise InvalidSmilesError(
            f"SMILES {smiles!r} is syntactically valid but chemically invalid: {exc}"
        ) from None
    return Molecule(Chem.MolToSmiles(mol), smiles, mol)


def _m(x: MolLike):
    return parse(x)._mol


def is_valid_smiles(smiles: str) -> bool:
    """Return True if `smiles` parses and sanitizes, False otherwise. Never raises."""
    try:
        parse(smiles)
        return True
    except (InvalidSmilesError, TypeError):
        return False


def validate_smiles_list(smiles_list: Iterable[str]) -> dict:
    """Check many SMILES at once.

    Returns {"valid": [indices], "invalid": [{"index": i, "smiles": s, "error": msg}]}.
    Indices are 0-based positions in the input list.
    """
    valid, invalid = [], []
    for i, s in enumerate(smiles_list):
        try:
            parse(s)
            valid.append(i)
        except (InvalidSmilesError, TypeError) as exc:
            invalid.append({"index": i, "smiles": s, "error": str(exc)})
    return {"valid": valid, "invalid": invalid}


# ---------------------------------------------------------------- identifiers

def canonical_smiles(mol: MolLike, keep_stereo: bool = True) -> str:
    """Canonical SMILES. Two inputs are the same molecule iff their canonical SMILES match.

    keep_stereo=False drops stereochemistry (@, /, \\) from the output.
    """
    return Chem.MolToSmiles(_m(mol), isomericSmiles=keep_stereo)


def inchikey(mol: MolLike) -> str:
    """Standard InChIKey (27 characters)."""
    return Chem.MolToInchiKey(_m(mol))


def molecular_formula(mol: MolLike) -> str:
    """Hill-notation molecular formula including implicit hydrogens, e.g. 'C2H6O'."""
    return rdMolDescriptors.CalcMolFormula(_m(mol))


# ---------------------------------------------------------------- descriptors

def molecular_weight(mol: MolLike) -> float:
    """Average molecular weight in g/mol, including all hydrogens and every fragment.

    For salts like 'CC(=O)O.[Na+]' this includes the counter-ion; call
    largest_fragment() first if you want the parent compound only.
    """
    return Descriptors.MolWt(_m(mol))


def exact_mass(mol: MolLike) -> float:
    """Monoisotopic mass in Da (most abundant isotope of each element)."""
    return Descriptors.ExactMolWt(_m(mol))


def logp(mol: MolLike) -> float:
    """Wildman-Crippen logP estimate (octanol/water partition coefficient)."""
    return Crippen.MolLogP(_m(mol))


def tpsa(mol: MolLike, include_s_and_p: bool = False) -> float:
    """Topological polar surface area in A^2 (Ertl). By default counts only N and O,
    as in the original definition; include_s_and_p=True also counts S and P."""
    return rdMolDescriptors.CalcTPSA(_m(mol), includeSandP=include_s_and_p)


def hbond_donors(mol: MolLike) -> int:
    """Number of hydrogen-bond donors (RDKit pharmacophore definition). For
    Lipinski's original rule-of-five counts use lipinski()."""
    return Lipinski.NumHDonors(_m(mol))


def hbond_acceptors(mol: MolLike) -> int:
    """Number of hydrogen-bond acceptors (RDKit pharmacophore definition, which
    excludes e.g. amide N). For Lipinski's original N+O count use lipinski()."""
    return Lipinski.NumHAcceptors(_m(mol))


def rotatable_bonds(mol: MolLike) -> int:
    """Number of rotatable bonds (RDKit default, strict definition)."""
    return Lipinski.NumRotatableBonds(_m(mol))


def ring_count(mol: MolLike) -> int:
    """Number of rings (smallest set of smallest rings)."""
    return rdMolDescriptors.CalcNumRings(_m(mol))


def aromatic_ring_count(mol: MolLike) -> int:
    """Number of aromatic rings."""
    return rdMolDescriptors.CalcNumAromaticRings(_m(mol))


def atom_count(mol: MolLike, include_hydrogens: bool = True) -> int:
    """Total number of atoms. Unlike RDKit's GetNumAtoms(), this counts implicit
    hydrogens by default. Use include_hydrogens=False (or heavy_atom_count) for
    non-hydrogen atoms only."""
    m = _m(mol)
    if include_hydrogens:
        return Chem.AddHs(m).GetNumAtoms()
    return m.GetNumHeavyAtoms()


def heavy_atom_count(mol: MolLike) -> int:
    """Number of non-hydrogen atoms."""
    return _m(mol).GetNumHeavyAtoms()


def count_element(mol: MolLike, symbol: str) -> int:
    """Number of atoms of one element, e.g. count_element('CCO', 'C') == 2.
    symbol='H' counts implicit and explicit hydrogens."""
    if Chem.GetPeriodicTable().GetAtomicNumber(symbol) <= 0 and symbol != "H":
        raise ValueError(f"Unknown element symbol {symbol!r}")
    m = Chem.AddHs(_m(mol)) if symbol == "H" else _m(mol)
    return sum(1 for a in m.GetAtoms() if a.GetSymbol() == symbol)


def formal_charge(mol: MolLike) -> int:
    """Net formal charge of the whole molecule (sum over all fragments)."""
    return Chem.GetFormalCharge(_m(mol))


def fraction_csp3(mol: MolLike) -> float:
    """Fraction of carbon atoms that are sp3 hybridized (0 to 1)."""
    return rdMolDescriptors.CalcFractionCSP3(_m(mol))


def lipinski(mol: MolLike) -> dict:
    """Lipinski rule-of-five summary using Lipinski's ORIGINAL definitions:
    acceptors = number of N and O atoms; donors = number of hydrogens on N and O.
    (These can differ from hbond_donors()/hbond_acceptors(), which use RDKit's
    newer pharmacophore definitions.)

    Returns {"molecular_weight", "logp", "hbond_donors", "hbond_acceptors",
    "violations": int, "passes": bool}. Violations: MW > 500, logP > 5,
    donors > 5, acceptors > 10. A molecule passes with at most 1 violation.
    """
    m = _m(mol)
    mw, lp = Descriptors.MolWt(m), Crippen.MolLogP(m)
    hbd, hba = rdMolDescriptors.CalcNumLipinskiHBD(m), rdMolDescriptors.CalcNumLipinskiHBA(m)
    violations = int(mw > 500) + int(lp > 5) + int(hbd > 5) + int(hba > 10)
    return {
        "molecular_weight": mw,
        "logp": lp,
        "hbond_donors": hbd,
        "hbond_acceptors": hba,
        "violations": violations,
        "passes": violations <= 1,
    }


def stereocenters(mol: MolLike, include_unassigned: bool = True) -> list[dict]:
    """Tetrahedral stereocenters as [{"atom_index": i, "label": "R"|"S"|"?"}].
    '?' means the center exists but the SMILES does not specify it."""
    m = _m(mol)
    centers = Chem.FindMolChiralCenters(m, includeUnassigned=include_unassigned, useLegacyImplementation=False)
    return [{"atom_index": i, "label": lab} for i, lab in centers]


# ---------------------------------------------------------------- standardization

def largest_fragment(mol: MolLike) -> str:
    """Remove salts/solvents: return canonical SMILES of the largest fragment
    (by heavy atom count), e.g. 'CC(=O)[O-].[Na+]' -> 'CC(=O)[O-]'."""
    chooser = rdMolStandardize.LargestFragmentChooser()
    return Chem.MolToSmiles(chooser.choose(_m(mol)))


def neutralize(mol: MolLike) -> str:
    """Neutralize charges where possible by adding/removing hydrogens;
    returns canonical SMILES, e.g. 'CC(=O)[O-]' -> 'CC(=O)O'."""
    return Chem.MolToSmiles(rdMolStandardize.Uncharger().uncharge(_m(mol)))


# ---------------------------------------------------------------- substructure

def _pattern(smarts: str):
    if not isinstance(smarts, str):
        raise TypeError("SMARTS pattern must be a string")
    patt = Chem.MolFromSmarts(smarts)
    if patt is None:
        raise InvalidSmartsError(
            f"Cannot parse SMARTS {smarts!r} ({_smiles_syntax_hint(smarts)}). "
            "SMARTS uses e.g. [OX2H] for hydroxyl, c for aromatic carbon, ~ for any bond."
        )
    return patt


def has_substructure(mol: MolLike, smarts: str) -> bool:
    """True if the SMARTS pattern occurs in the molecule. Raises InvalidSmartsError
    for a bad pattern (it does not silently return False)."""
    return _m(mol).HasSubstructMatch(_pattern(smarts))


def count_substructure(mol: MolLike, smarts: str, unique: bool = True) -> int:
    """Number of matches of a SMARTS pattern. unique=True counts each set of atoms
    once (symmetry-equivalent matches are merged)."""
    return len(_m(mol).GetSubstructMatches(_pattern(smarts), uniquify=unique, maxMatches=100000))


def murcko_scaffold(mol: MolLike, generic: bool = False) -> str:
    """Bemis-Murcko scaffold (ring systems plus linkers) as canonical SMILES.
    generic=True turns all atoms into carbon and all bonds single.
    Acyclic molecules have an empty scaffold ''."""
    core = MurckoScaffold.GetScaffoldForMol(_m(mol))
    if generic:
        core = MurckoScaffold.MakeScaffoldGeneric(core)
    return Chem.MolToSmiles(core)


# ---------------------------------------------------------------- similarity

def fingerprint_bits(mol: MolLike, radius: int = 2, n_bits: int = 2048) -> list[int]:
    """Indices of the bits set in a Morgan/ECFP bit fingerprint (radius=2 is ECFP4).
    len(fingerprint_bits(m)) is the number of bits set."""
    gen = AllChem.GetMorganGenerator(radius=radius, fpSize=n_bits)
    return list(gen.GetFingerprint(_m(mol)).GetOnBits())


def tanimoto_similarity(a: MolLike, b: MolLike, radius: int = 2, n_bits: int = 2048) -> float:
    """Tanimoto similarity (0 to 1) of Morgan/ECFP fingerprints.
    radius=2 corresponds to ECFP4."""
    gen = AllChem.GetMorganGenerator(radius=radius, fpSize=n_bits)
    return DataStructs.TanimotoSimilarity(gen.GetFingerprint(_m(a)), gen.GetFingerprint(_m(b)))


def most_similar(query: MolLike, candidates: list[str], radius: int = 2, n_bits: int = 2048) -> dict:
    """Find the candidate most similar to `query`.
    Returns {"index": i, "smiles": s, "similarity": x}. Raises on any invalid candidate."""
    scores = [tanimoto_similarity(query, c, radius, n_bits) for c in candidates]
    best = max(range(len(scores)), key=scores.__getitem__)
    return {"index": best, "smiles": candidates[best], "similarity": scores[best]}


# ---------------------------------------------------------------- reactions

def run_reaction(reaction_smarts: str, reactants: list[MolLike]) -> list[str]:
    """Apply a reaction SMARTS to reactants; returns the sorted unique canonical SMILES
    of all valid products. Raises InvalidReactionError if the SMARTS is invalid, the
    number of reactants is wrong, or the reaction does not apply."""
    try:
        rxn = AllChem.ReactionFromSmarts(reaction_smarts)
    except Exception as exc:
        raise InvalidReactionError(f"Cannot parse reaction SMARTS {reaction_smarts!r}: {exc}") from None
    n = rxn.GetNumReactantTemplates()
    if len(reactants) != n:
        raise InvalidReactionError(f"Reaction expects {n} reactant(s), got {len(reactants)}.")
    products = set()
    for prod_set in rxn.RunReactants(tuple(_m(r) for r in reactants)):
        for p in prod_set:
            try:
                Chem.SanitizeMol(p)
                products.add(Chem.MolToSmiles(p))
            except Exception:
                continue
    if not products:
        raise InvalidReactionError("The reaction template did not match the reactants; no products.")
    return sorted(products)


# ---------------------------------------------------------------- 3D

def embed_3d(mol: MolLike, seed: int = 42, optimize: bool = True) -> dict:
    """Generate one 3D conformer (ETKDG, explicit hydrogens added), optionally
    MMFF-optimized. Returns {"n_atoms": int, "energy_kcal_mol": float | None,
    "molblock": str}."""
    m = Chem.AddHs(_m(mol))
    if AllChem.EmbedMolecule(m, randomSeed=seed) != 0:
        raise EmbeddingError("3D embedding failed; try another seed.")
    energy = None
    if optimize:
        props = AllChem.MMFFGetMoleculeProperties(m)
        if props is not None:
            ff = AllChem.MMFFGetMoleculeForceField(m, props)
            ff.Minimize()
            energy = ff.CalcEnergy()
    return {"n_atoms": m.GetNumAtoms(), "energy_kcal_mol": energy, "molblock": Chem.MolToMolBlock(m)}


# ---------------------------------------------------------------- summary

def describe(mol: MolLike) -> dict:
    """Common properties in one call: canonical SMILES, formula, MW, logP, TPSA,
    donors, acceptors, rotatable bonds, rings, aromatic rings, heavy atoms, charge."""
    m = parse(mol)
    return {
        "smiles": m.smiles,
        "formula": molecular_formula(m),
        "molecular_weight": molecular_weight(m),
        "logp": logp(m),
        "tpsa": tpsa(m),
        "hbond_donors": hbond_donors(m),
        "hbond_acceptors": hbond_acceptors(m),
        "rotatable_bonds": rotatable_bonds(m),
        "ring_count": ring_count(m),
        "aromatic_ring_count": aromatic_ring_count(m),
        "heavy_atom_count": heavy_atom_count(m),
        "formal_charge": formal_charge(m),
    }
