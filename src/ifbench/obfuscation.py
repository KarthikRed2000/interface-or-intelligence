"""Consistent renaming of a real library into an "unfamiliar in-house" library.

Two obfuscated libraries are defined here:
  * molkit  - raw RDKit (a curated subset), renamed
  * labkit  - the chemtools wrapper, renamed

Renaming covers module paths, functions, classes, methods, keyword arguments
and docstrings. Objects returned by the real library are wrapped in proxies
whose methods carry the obfuscated names, so `mol.GetNumAtoms()` becomes
`s.n_nodes()`. Text the agent sees (stdout, stderr, tracebacks, reprs) goes
through `Obfuscator.sanitize`, which maps real identifiers to obfuscated ones.

Only library identifiers are renamed. Chemistry vocabulary (SMILES, SMARTS,
ECFP, Morgan, Tanimoto, Crippen, MMFF ...) is kept, because an in-house library
would use the same science terms and the task prompts use them too.

This is a simulation of unfamiliarity, not a security boundary: a determined
agent could unmask it. The harness logs such attempts (see sandbox metrics).
"""
from __future__ import annotations

import functools
import importlib
import inspect
import re
import sys
import types
from dataclasses import dataclass, field
from typing import Any, Callable

# =========================================================================
# Spec: raw RDKit -> molkit
# =========================================================================

RDKIT_MODULES = {  # obfuscated module -> description shown in the library card
    "molkit.struct": "structures: reading/writing line notations, hydrogens, fragments, stereo",
    "molkit.calc": "calculated properties of structures",
    "molkit.sig": "structure signatures (fingerprints) and similarity",
    "molkit.react": "transformation templates",
    "molkit.geom": "3D placement and force fields",
    "molkit.frame": "ring-system frameworks",
    "molkit.clean": "standardization: fragments, charges",
    "molkit.log": "library logging",
}

# real dotted name -> obfuscated dotted name
RDKIT_FUNCS = {
    "rdkit.Chem.MolFromSmiles": "molkit.struct.read_line",
    "rdkit.Chem.MolToSmiles": "molkit.struct.write_line",
    "rdkit.Chem.CanonSmiles": "molkit.struct.normal_line",
    "rdkit.Chem.MolFromSmarts": "molkit.struct.read_query",
    "rdkit.Chem.MolToSmarts": "molkit.struct.write_query",
    "rdkit.Chem.MolToInchiKey": "molkit.struct.hash_key",
    "rdkit.Chem.MolToMolBlock": "molkit.struct.write_block",
    "rdkit.Chem.AddHs": "molkit.struct.add_light",
    "rdkit.Chem.RemoveHs": "molkit.struct.drop_light",
    "rdkit.Chem.SanitizeMol": "molkit.struct.verify",
    "rdkit.Chem.Kekulize": "molkit.struct.localize",
    "rdkit.Chem.GetFormalCharge": "molkit.struct.net_charge",
    "rdkit.Chem.FindMolChiralCenters": "molkit.struct.find_handed_centers",
    "rdkit.Chem.GetMolFrags": "molkit.struct.split_parts",
    "rdkit.Chem.DeleteSubstructs": "molkit.struct.cut_query",
    "rdkit.Chem.GetPeriodicTable": "molkit.struct.element_table",
    "rdkit.Chem.Descriptors.MolWt": "molkit.calc.mass_avg",
    "rdkit.Chem.Descriptors.ExactMolWt": "molkit.calc.mass_mono",
    "rdkit.Chem.Descriptors.HeavyAtomMolWt": "molkit.calc.mass_heavy",
    "rdkit.Chem.Descriptors.NumValenceElectrons": "molkit.calc.valence_e",
    "rdkit.Chem.Descriptors.qed": "molkit.calc.druglike_score",
    "rdkit.Chem.Crippen.MolLogP": "molkit.calc.partition_est",
    "rdkit.Chem.Crippen.MolMR": "molkit.calc.refractivity",
    "rdkit.Chem.Lipinski.NumHDonors": "molkit.calc.n_donors",
    "rdkit.Chem.Lipinski.NumHAcceptors": "molkit.calc.n_acceptors",
    "rdkit.Chem.Lipinski.NumRotatableBonds": "molkit.calc.n_swivel",
    "rdkit.Chem.rdMolDescriptors.CalcTPSA": "molkit.calc.polar_area",
    "rdkit.Chem.rdMolDescriptors.CalcMolFormula": "molkit.calc.formula_text",
    "rdkit.Chem.rdMolDescriptors.CalcNumRings": "molkit.calc.n_loops",
    "rdkit.Chem.rdMolDescriptors.CalcNumAromaticRings": "molkit.calc.n_flat_loops",
    "rdkit.Chem.rdMolDescriptors.CalcFractionCSP3": "molkit.calc.frac_tetra_c",
    "rdkit.Chem.rdMolDescriptors.CalcNumHeteroatoms": "molkit.calc.n_hetero",
    "rdkit.Chem.rdMolDescriptors.CalcNumAtomStereoCenters": "molkit.calc.n_handed",
    "rdkit.Chem.rdFingerprintGenerator.GetMorganGenerator": "molkit.sig.radial_generator",
    "rdkit.Chem.AllChem.GetMorganFingerprintAsBitVect": "molkit.sig.radial_bits",
    "rdkit.DataStructs.TanimotoSimilarity": "molkit.sig.overlap_score",
    "rdkit.DataStructs.BulkTanimotoSimilarity": "molkit.sig.overlap_many",
    "rdkit.DataStructs.DiceSimilarity": "molkit.sig.dice_score",
    "rdkit.Chem.AllChem.ReactionFromSmarts": "molkit.react.from_template",
    "rdkit.Chem.AllChem.EmbedMolecule": "molkit.geom.place_3d",
    "rdkit.Chem.AllChem.MMFFOptimizeMolecule": "molkit.geom.relax",
    "rdkit.Chem.AllChem.MMFFGetMoleculeProperties": "molkit.geom.ff_params",
    "rdkit.Chem.AllChem.MMFFGetMoleculeForceField": "molkit.geom.ff_build",
    "rdkit.Chem.Scaffolds.MurckoScaffold.GetScaffoldForMol": "molkit.frame.core_of",
    "rdkit.Chem.Scaffolds.MurckoScaffold.MakeScaffoldGeneric": "molkit.frame.generic_core",
    "rdkit.Chem.Scaffolds.MurckoScaffold.MurckoScaffoldSmiles": "molkit.frame.core_line",
    "rdkit.Chem.MolStandardize.rdMolStandardize.LargestFragmentChooser": "molkit.clean.BiggestPart",
    "rdkit.Chem.MolStandardize.rdMolStandardize.Uncharger": "molkit.clean.ChargeFixer",
    "rdkit.Chem.MolStandardize.rdMolStandardize.FragmentParent": "molkit.clean.parent_part",
    "rdkit.RDLogger.DisableLog": "molkit.log.mute",
    "rdkit.RDLogger.EnableLog": "molkit.log.unmute",
}

# Enum-like constants re-exported under new names.
RDKIT_CONSTS = {
    "rdkit.Chem.rdchem.HybridizationType": "molkit.struct.Orbital",
    "rdkit.Chem.rdchem.BondType": "molkit.struct.EdgeKind",
    "rdkit.Chem.rdchem.ChiralType": "molkit.struct.HandTag",
}

# real class (module, name) -> (obfuscated class path, {obf method/attr: real})
RDKIT_CLASSES = {
    ("rdkit.Chem.rdchem", "Mol"): ("molkit.struct.Struct", {
        "n_nodes": "GetNumAtoms", "n_heavy": "GetNumHeavyAtoms", "n_edges": "GetNumBonds",
        "nodes": "GetAtoms", "edges": "GetBonds", "node": "GetAtomWithIdx", "edge": "GetBondWithIdx",
        "contains": "HasSubstructMatch", "find_all": "GetSubstructMatches", "find_one": "GetSubstructMatch",
        "loops": "GetRingInfo", "n_poses": "GetNumConformers", "pose": "GetConformer",
        "get_tag": "GetProp", "set_tag": "SetProp", "has_tag": "HasProp",
    }),
    ("rdkit.Chem.rdchem", "RWMol"): ("molkit.struct.EditableStruct", None),  # filled = Mol methods
    ("rdkit.Chem.rdchem", "Atom"): ("molkit.struct.Node", {
        "element": "GetSymbol", "z": "GetAtomicNum", "index": "GetIdx", "degree": "GetDegree",
        "n_light": "GetTotalNumHs", "charge": "GetFormalCharge", "is_flat": "GetIsAromatic",
        "orbital": "GetHybridization", "neighbors": "GetNeighbors", "in_loop": "IsInRing",
        "hand_tag": "GetChiralTag", "mass": "GetMass",
    }),
    ("rdkit.Chem.rdchem", "Bond"): ("molkit.struct.Edge", {
        "kind": "GetBondType", "order": "GetBondTypeAsDouble", "start_index": "GetBeginAtomIdx",
        "end_index": "GetEndAtomIdx", "is_flat": "GetIsAromatic", "in_loop": "IsInRing",
    }),
    ("rdkit.Chem.rdchem", "RingInfo"): ("molkit.struct.LoopInfo", {
        "count": "NumRings", "node_loops": "AtomRings", "edge_loops": "BondRings",
    }),
    ("rdkit.Chem.rdchem", "Conformer"): ("molkit.struct.Pose", {
        "position": "GetAtomPosition", "n_nodes": "GetNumAtoms",
    }),
    ("rdkit.Chem.rdchem", "PeriodicTable"): ("molkit.struct.ElementTable", {
        "z_of": "GetAtomicNumber", "symbol_of": "GetElementSymbol",
    }),
    ("rdkit.DataStructs.cDataStructs", "ExplicitBitVect"): ("molkit.sig.BitSig", {
        "n_set": "GetNumOnBits", "size": "GetNumBits", "set_bits": "GetOnBits",
    }),
    ("rdkit.Chem.rdFingerprintGenerator", "FingerprintGenerator64"): ("molkit.sig.SigMaker", {
        "make": "GetFingerprint", "make_counts": "GetCountFingerprint",
    }),
    ("rdkit.DataStructs.cDataStructs", "UIntSparseIntVect"): ("molkit.sig.CountSig", {
        "nonzero": "GetNonzeroElements", "size": "GetLength",
    }),
    ("rdkit.DataStructs.cDataStructs", "ULongSparseIntVect"): ("molkit.sig.CountSig64", {
        "nonzero": "GetNonzeroElements", "size": "GetLength",
    }),
    ("rdkit.Chem.rdChemReactions", "ChemicalReaction"): ("molkit.react.Template", {
        "apply": "RunReactants", "n_inputs": "GetNumReactantTemplates", "n_outputs": "GetNumProductTemplates",
    }),
    ("rdkit.ForceField.rdForceField", "MMFFMolProperties"): ("molkit.geom.FFParams", {}),
    ("rdkit.ForceField.rdForceField", "ForceField"): ("molkit.geom.FField", {
        "minimize": "Minimize", "energy": "CalcEnergy",
    }),
    ("rdkit.Geometry.rdGeometry", "Point3D"): ("molkit.geom.Vec3", {
        "x": "x", "y": "y", "z": "z", "distance": "Distance",
    }),
    ("rdkit.Chem.MolStandardize.rdMolStandardize", "LargestFragmentChooser"): ("molkit.clean.BiggestPart", {
        "pick": "choose",
    }),
    ("rdkit.Chem.MolStandardize.rdMolStandardize", "Uncharger"): ("molkit.clean.ChargeFixer", {
        "fix": "uncharge",
    }),
}
RDKIT_CLASSES[("rdkit.Chem.rdchem", "RWMol")] = (
    "molkit.struct.EditableStruct", dict(RDKIT_CLASSES[("rdkit.Chem.rdchem", "Mol")][1]))

# real keyword argument -> obfuscated keyword argument (global, so it is consistent)
RDKIT_ARGS = {
    "SMILES": "text", "smiles": "line", "SMARTS": "query_text", "sanitize": "check",
    "mol": "struct", "isomericSmiles": "keep_spatial", "kekuleSmiles": "localized",
    "canonical": "normal_form", "allHsExplicit": "all_light", "includeUnassigned": "with_unset",
    "useLegacyImplementation": "legacy", "asMols": "as_structs", "includeSandP": "with_s_p",
    "radius": "depth", "fpSize": "width", "nBits": "bit_count", "randomSeed": "seed",
    "maxIters": "max_steps", "onlyExplicit": "only_listed", "uniquify": "dedupe",
    "maxMatches": "limit", "useChirality": "use_spatial", "includeNeighbors": "with_neighbors",
    "explicitOnly": "listed_only", "addCoords": "with_coords", "onlyFrags": "parts_only",
    "query": "pattern", "includeChirality": "with_spatial",
}

RDKIT_EXTRA_TEXT = {  # extra substitutions for error messages and reprs
    "rdkit.Chem.rdmolfiles": "molkit.struct", "rdkit.Chem.rdmolops": "molkit.struct",
    "rdkit.Chem.rdchem": "molkit.struct", "rdkit.Chem.rdFingerprintGenerator": "molkit.sig",
    "rdkit.DataStructs.cDataStructs": "molkit.sig", "rdkit.Chem.rdChemReactions": "molkit.react",
    "rdkit.Chem.rdDistGeom": "molkit.geom", "rdkit.Chem.rdForceFieldHelpers": "molkit.geom",
    "rdkit.ForceField.rdForceField": "molkit.geom", "rdkit.Geometry.rdGeometry": "molkit.geom",
    "rdkit.Chem.rdMolDescriptors": "molkit.calc", "rdkit.Chem.Descriptors": "molkit.calc",
    "rdkit.Chem.MolStandardize.rdMolStandardize": "molkit.clean",
    "rdkit.Chem.Scaffolds.MurckoScaffold": "molkit.frame", "rdkit.Chem.AllChem": "molkit.geom",
    "rdkit.Chem": "molkit.struct", "rdkit.DataStructs": "molkit.sig",
    "rdmolfiles": "struct", "rdmolops": "struct", "rdchem": "struct", "rdFingerprintGenerator": "sig",
    "cDataStructs": "sig", "rdChemReactions": "react", "rdDistGeom": "geom",
    "rdForceFieldHelpers": "geom", "rdForceField": "geom", "rdGeometry": "geom",
    "SmilesWriteParams": "LineWriteOptions", "SmilesParserParams": "LineReadOptions",
    "AtomPairsParameters": "object", "Boost.Python.ArgumentError": "ArgumentError",
    "boost::python::api::object": "object", "Boost.Python": "molkit",
    "RDKit::ROMol": "Struct", "RDKit::RWMol": "EditableStruct", "RDKit::Atom": "Node",
    "RDKit::Bond": "Edge", "RDKit": "molkit", "rdkit": "molkit", "Mol": "Struct",
    "ROMol": "Struct", "Chem": "struct", "Descriptors": "calc", "AllChem": "geom",
    "DataStructs": "sig", "Crippen": "calc", "Lipinski": "calc", "rdMolDescriptors": "calc",
    "MurckoScaffold": "frame", "rdMolStandardize": "clean", "RDLogger": "log",
    "SMILES Parse Error": "line read error", "SMARTS Parse Error": "query read error",
    # internal names that surface in error messages (found by tests/test_obfuscation.py)
    "_CalcMolWt": "_mass_avg", "CalcExactMolWt": "_mass_mono", "CalcCrippenDescriptors": "_partition_terms",
    "CalcNumHBA": "_n_acceptors", "CalcNumHBD": "_n_donors", "CalcNumRotatableBonds": "_n_swivel",
    "MurckoDecompose": "_core_split", "AddHsParameters": "AddLightOptions",
    "RemoveHsParameters": "DropLightOptions", "EmbedParameters": "PlaceOptions",
    "MolWriterParams": "BlockWriteOptions", "NumRotatableBondsOptions": "SwivelOptions",
    "PyMMFFMolProperties": "FFParams", "pyMMFFMolProperties": "ff_params", "SanitizeFlags": "VerifyFlags",
    "SparseBitVect": "SparseBitSig", "SparseIntVect": "CountSig", "MolOps": "struct_ops",
    "GraphMol": "core", "ChemReactions": "react", "DGeomHelpers": "geom", "ForceFields": "geom",
    "rdBase": "base", "rdinchi": "hashing", "bvList": "sig_list", "pklString": "state",
    "includeHs": "with_light", "propertyFlags": "property_flags", "quickCopy": "quick_copy",
}

# Regex substitutions applied before the identifier map (e.g. C++ source paths).
OBF_REGEX = [(re.compile(r"in file \S+"), "in file <library source>"),
             (re.compile(r"\bSANITIZE_"), "VERIFY_"),
             (re.compile(r"/\S*/(rdkit|chemtools)/\S*"), "<library source>")]

RDKIT_CARD_FAMILIAR = (
    "Library: RDKit (import rdkit). Key modules: rdkit.Chem, rdkit.Chem.AllChem, "
    "rdkit.Chem.Descriptors, rdkit.Chem.Crippen, rdkit.Chem.Lipinski, rdkit.Chem.rdMolDescriptors, "
    "rdkit.Chem.rdFingerprintGenerator, rdkit.DataStructs, rdkit.Chem.Scaffolds.MurckoScaffold, "
    "rdkit.Chem.MolStandardize.rdMolStandardize, rdkit.RDLogger."
)
RDKIT_CARD_OBF = "Library: molkit (import molkit). Modules: " + "; ".join(
    f"{k} ({v})" for k, v in RDKIT_MODULES.items()) + "."

# =========================================================================
# Spec: chemtools -> labkit
# =========================================================================

CHEMTOOLS_FUNCS = {
    "parse": "load", "is_valid_smiles": "line_ok", "validate_smiles_list": "audit_lines",
    "canonical_smiles": "normal_line", "inchikey": "hash_key", "molecular_formula": "formula_text",
    "molecular_weight": "mass_avg", "exact_mass": "mass_mono", "logp": "partition_est",
    "tpsa": "polar_area", "hbond_donors": "n_donors", "hbond_acceptors": "n_acceptors",
    "rotatable_bonds": "n_swivel", "ring_count": "n_loops", "aromatic_ring_count": "n_flat_loops",
    "atom_count": "n_nodes", "heavy_atom_count": "n_heavy", "count_element": "n_of_element",
    "formal_charge": "net_charge", "fraction_csp3": "frac_tetra_c", "lipinski": "rule5_report",
    "stereocenters": "handed_centers", "largest_fragment": "biggest_part", "neutralize": "fix_charge",
    "has_substructure": "contains", "count_substructure": "n_matches", "murcko_scaffold": "core_of",
    "tanimoto_similarity": "overlap_score", "fingerprint_bits": "sig_bits", "most_similar": "nearest", "run_reaction": "apply_template",
    "embed_3d": "place_3d", "describe": "summary",
}
CHEMTOOLS_CLASSES = {
    ("chemtools.core", "Molecule"): ("labkit.Struct", {"line": "smiles", "input_line": "input_smiles"}),
}
CHEMTOOLS_ERRORS = {
    "ChemToolsError": "LabkitError", "InvalidSmilesError": "LineReadError",
    "InvalidSmartsError": "QueryReadError", "InvalidReactionError": "TemplateError",
    "EmbeddingError": "PlacementError",
}
CHEMTOOLS_ARGS = {
    "smiles": "text", "mol": "struct", "keep_stereo": "keep_spatial", "include_s_and_p": "with_s_p",
    "include_hydrogens": "with_light", "symbol": "element", "include_unassigned": "with_unset",
    "smarts": "pattern", "unique": "dedupe", "generic": "plain", "radius": "depth", "n_bits": "width",
    "query": "target", "candidates": "pool", "reaction_smarts": "template", "reactants": "inputs",
    "seed": "seed", "optimize": "relax", "smiles_list": "lines", "a": "a", "b": "b",
}
CHEMTOOLS_EXTRA_TEXT = {
    "chemtools.core": "labkit", "chemtools.errors": "labkit", "chemtools": "labkit",
    "Molecule": "Struct", "MolLike": "StructLike", "ChemTools": "Labkit",
    "rdkit": "labkit", "RDKit": "the backend",
}
CHEMTOOLS_CARD_FAMILIAR = (
    "Library: chemtools (import chemtools as ct). A single flat module of functions that take "
    "SMILES strings and return plain Python values; errors raise chemtools.ChemToolsError subclasses."
)
CHEMTOOLS_CARD_OBF = (
    "Library: labkit (import labkit). A single flat module of functions that take SMILES "
    "strings and return plain Python values; errors raise labkit.LabkitError subclasses."
)


# =========================================================================
# Machinery
# =========================================================================

def _resolve(dotted: str) -> Any:
    parts = dotted.split(".")
    for i in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:i]))
        except ImportError:
            continue
        for p in parts[i:]:
            obj = getattr(obj, p)
        return obj
    raise ImportError(dotted)


def _strip_cpp_signatures(doc: str) -> str:
    """Remove boost 'C++ signature :' blocks, which are noise for both conditions."""
    out, skip = [], False
    for line in doc.splitlines():
        if line.strip().startswith("C++ signature"):
            skip = True
            continue
        if skip:
            if line.strip() == "" or line.startswith("        "):
                continue
            skip = False
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


@dataclass
class DocEntry:
    name: str          # dotted name as the agent would write it
    kind: str          # function | class | method
    signature: str
    doc: str


@dataclass
class Obfuscator:
    """Holds the rename tables for one library and builds the synthetic package."""

    name: str                       # 'molkit' or 'labkit'
    funcs: dict[str, str]           # real dotted -> obf dotted
    classes: dict[tuple, tuple]     # (module, cls) -> (obf path, {obf: real})
    args: dict[str, str]            # real kwarg -> obf kwarg
    extra_text: dict[str, str]
    consts: dict[str, str] = field(default_factory=dict)
    aliases: dict[str, Any] = field(default_factory=dict)  # obf dotted -> object (e.g. error classes)
    _class_index: dict = field(default_factory=dict, init=False)
    _text_re: Any = field(default=None, init=False)
    _text_map: dict = field(default_factory=dict, init=False)
    _arg_re: Any = field(default=None, init=False)

    def __post_init__(self):
        self.args = {**self.args, **self._auto_args()}
        obf = list(self.args.values())
        dupes = {o for o in obf if obf.count(o) > 1}
        if dupes:
            raise ValueError(f"{self.name}: keyword renames must be one-to-one; duplicated {dupes}")

    def _auto_args(self) -> dict[str, str]:
        """Rename keyword arguments the hand-written table does not cover:
        camelCase names found in boost signatures become snake_case."""
        found: set[str] = set()
        for real in self.funcs:
            doc = inspect.getdoc(_resolve(real)) or ""
            found.update(re.findall(r"\)\s*(\w+)\s*=", doc))
        for (mod, cls), (_, methods) in self.classes.items():
            real_cls = getattr(importlib.import_module(mod), cls)
            for r in (methods or {}).values():
                doc = inspect.getdoc(getattr(real_cls, r, None)) or ""
                found.update(re.findall(r"\)\s*(\w+)\s*=", doc))
        taken = set(self.args.values())
        out = {}
        for name in sorted(found - set(self.args)):
            if not re.fullmatch(r"[a-z]+[A-Z][A-Za-z0-9]*", name):
                continue  # e.g. 'NN' could collide with a SMILES string in output text
            snake = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
            if snake != name and snake not in taken:
                out[name] = snake
                taken.add(snake)
        return out

    # ---------------------------------------------------------- text sanitizer
    def _build_text_map(self) -> None:
        m: dict[str, str] = {}
        for real, obf in self.funcs.items():
            m[real] = obf
            m[real.rsplit(".", 1)[1]] = obf.rsplit(".", 1)[1]
        for real, obf in self.consts.items():
            m[real] = obf
            m[real.rsplit(".", 1)[1]] = obf.rsplit(".", 1)[1]
        for (mod, cls), (obf, methods) in self.classes.items():
            m[f"{mod}.{cls}"] = obf
            m[cls] = obf.rsplit(".", 1)[1]
            for o, r in (methods or {}).items():
                if r != o:
                    m.setdefault(r, o)
        # Keyword names that are plain English words ('mol', 'query', 'seed') are only
        # renamed where they look like parameters, so 'g/mol' or 'unique molecules'
        # in ordinary output text stay intact.
        word_args = {r: o for r, o in self.args.items() if r.isalpha() and (r.islower() or r.isupper()) and r != o}
        for r, o in self.args.items():
            if r not in word_args:
                m.setdefault(r, o)
        for r, o in self.extra_text.items():
            m.setdefault(r, o)
        m = {k: v for k, v in m.items() if k != v and k not in word_args}
        self._text_map = {**m, **word_args}
        keys = sorted(m, key=len, reverse=True)
        self._text_re = re.compile(r"(?<![A-Za-z0-9_/])(" + "|".join(map(re.escape, keys)) + r")(?![A-Za-z0-9_])")
        wkeys = sorted(word_args, key=len, reverse=True)
        self._arg_re = re.compile(r"(?<![A-Za-z0-9_/.'\"])(" + "|".join(map(re.escape, wkeys))
                                  + r")(?=\s*(?:=|:|,|\)|\s\[))") if wkeys else None

    def sanitize(self, text: str) -> str:
        if not text:
            return text
        if self._text_re is None:
            self._build_text_map()
        for rx, rep in OBF_REGEX:
            text = rx.sub(rep, text)
        if self._arg_re is not None:
            text = self._arg_re.sub(lambda mo: self._text_map[mo.group(1)], text)
        return self._text_re.sub(lambda mo: self._text_map[mo.group(1)], text)

    # ---------------------------------------------------------- proxies
    def _proxy_class_for(self, obj: Any):
        t = type(obj)
        key = (t.__module__, t.__name__)
        if key not in self.classes:
            return None
        if key not in self._class_index:
            obf_path, methods = self.classes[key]
            self._class_index[key] = _make_proxy_class(self, obf_path, methods or {})
        return self._class_index[key]

    def wrap(self, value: Any) -> Any:
        if isinstance(value, _Proxy):
            return value
        if isinstance(value, (list, tuple)):
            wrapped = [self.wrap(v) for v in value]
            return wrapped if isinstance(value, list) else tuple(wrapped)
        if isinstance(value, dict):  # rename keys so printed output matches real keys
            return {(self.sanitize(k) if isinstance(k, str) else k): self.wrap(v) for k, v in value.items()}
        cls = self._proxy_class_for(value)
        if cls is not None:
            return cls(value)
        mod = type(value).__module__ or ""
        if mod.startswith("rdkit") and hasattr(value, "__iter__") and not hasattr(value, "keys"):
            return [self.wrap(v) for v in value]  # e.g. atom/bond sequences
        return value

    def unwrap(self, value: Any) -> Any:
        if isinstance(value, _Proxy):
            return object.__getattribute__(value, "_obj")
        if isinstance(value, list):
            return [self.unwrap(v) for v in value]
        if isinstance(value, tuple):
            return tuple(self.unwrap(v) for v in value)
        return value

    def wrap_callable(self, fn: Callable, public_name: str, doc: str | None) -> Callable:
        rev = {o: r for r, o in self.args.items()}
        real_args = set(self.args) - set(self.args.values())

        def wrapper(*a, **kw):
            real_kw = {}
            for k, v in kw.items():
                if k in real_args and k not in rev:
                    raise RawTypeError(f"{public_name}() got an unexpected keyword argument '{k}'")
                real_kw[rev.get(k, k)] = self.unwrap(v)
            return self.wrap(fn(*[self.unwrap(x) for x in a], **real_kw))

        wrapper.__name__ = public_name.rsplit(".", 1)[-1]
        wrapper.__qualname__ = wrapper.__name__
        wrapper.__module__ = public_name.rsplit(".", 1)[0]
        wrapper.__doc__ = doc
        try:  # Python-level functions keep a renamed signature
            sig = inspect.signature(fn)
            params = [p.replace(name=self.args.get(p.name, p.name), annotation=inspect.Parameter.empty)
                      for p in sig.parameters.values()]
            wrapper.__signature__ = sig.replace(parameters=params, return_annotation=inspect.Signature.empty)
        except (TypeError, ValueError):
            pass
        return wrapper

    # ---------------------------------------------------------- docs
    def real_doc(self, obj: Any) -> str:
        return _strip_cpp_signatures(inspect.getdoc(obj) or "")

    def doc_entries(self, obfuscated: bool) -> list[DocEntry]:
        """Doc entries for the same API surface, either real or renamed."""
        entries = []
        for real, obf in self.funcs.items():
            obj = _resolve(real)
            kind = "class" if isinstance(obj, type) else "function"
            sig = _signature_text(obj)
            name, doc = (obf, self.sanitize(self.real_doc(obj))) if obfuscated else (real, self.real_doc(obj))
            if obfuscated:
                sig = self.sanitize(sig)
            entries.append(DocEntry(name, kind, sig, doc))
        for (mod, cls), (obf_path, methods) in self.classes.items():
            real_cls = getattr(importlib.import_module(mod), cls)
            for o, r in (methods or {}).items():
                meth = getattr(real_cls, r, None)
                if meth is None:
                    continue
                doc = self.real_doc(meth)
                sig = _signature_text(meth)
                if obfuscated:
                    entries.append(DocEntry(f"{obf_path}.{o}", "method", self.sanitize(sig), self.sanitize(doc)))
                else:
                    entries.append(DocEntry(f"{mod}.{cls}.{r}", "method", sig, doc))
        return entries

    # ---------------------------------------------------------- package
    def build_package(self, with_docs: bool = True) -> dict[str, types.ModuleType]:
        """Create the synthetic modules (not yet inserted into sys.modules)."""
        mods: dict[str, types.ModuleType] = {}

        def module(path: str) -> types.ModuleType:
            if path not in mods:
                mods[path] = types.ModuleType(path)
                mods[path].__doc__ = None
                if "." in path:
                    parent, child = path.rsplit(".", 1)
                    setattr(module(parent), child, mods[path])
            return mods[path]

        module(self.name)
        for real, obf in self.funcs.items():
            obj = _resolve(real)
            mod_path, attr = obf.rsplit(".", 1)
            doc = self.sanitize(self.real_doc(obj)) if with_docs else None
            if isinstance(obj, type):
                key = (obj.__module__, obj.__name__)
                if key in self.classes:  # constructor for a proxied class
                    setattr(module(mod_path), attr, self.wrap_callable(obj, obf, doc))
                    continue
            setattr(module(mod_path), attr, self.wrap_callable(obj, obf, doc))
        for real, obf in self.consts.items():
            mod_path, attr = obf.rsplit(".", 1)
            setattr(module(mod_path), attr, _resolve(real))
        for obf, obj in self.aliases.items():
            mod_path, attr = obf.rsplit(".", 1)
            setattr(module(mod_path), attr, obj)
        for m in mods.values():
            m.__all__ = sorted(k for k in vars(m) if not k.startswith("_"))
        return mods

    def install(self, with_docs: bool = True) -> None:
        sys.modules.update(self.build_package(with_docs))


class RawAttributeError(AttributeError):
    """Quotes a name the agent typed; the sandbox must not sanitize its message."""
    _ifb_raw = True


class RawTypeError(TypeError):
    """Quotes a keyword the agent typed; the sandbox must not sanitize its message."""
    _ifb_raw = True


class _Proxy:
    __slots__ = ("_obj",)

    def __init__(self, obj):
        object.__setattr__(self, "_obj", obj)

    def __eq__(self, other):
        o = other._obj if isinstance(other, _Proxy) else other
        return self._obj == o

    def __hash__(self):
        return hash(self._obj)


def _make_proxy_class(obf: Obfuscator, obf_path: str, methods: dict[str, str]):
    cls_name = obf_path.rsplit(".", 1)[1]

    def __getattr__(self, name):
        if name not in methods:
            raise RawAttributeError(f"'{cls_name}' object has no attribute '{name}'")
        real = getattr(object.__getattribute__(self, "_obj"), methods[name])
        if callable(real):
            return obf.wrap_callable(real, f"{cls_name}.{name}", None)
        return obf.wrap(real)

    def __dir__(self):
        return sorted(methods)

    def __repr__(self):
        obj = object.__getattribute__(self, "_obj")
        if hasattr(obj, "smiles"):  # chemtools Molecule
            return f"{cls_name}('{obj.smiles}')"
        return f"<{obf_path} object>"

    def __len__(self):
        return len(object.__getattribute__(self, "_obj"))

    def __getitem__(self, i):
        return obf.wrap(object.__getattribute__(self, "_obj")[i])

    def __iter__(self):
        return iter(obf.wrap(list(object.__getattribute__(self, "_obj"))))

    ns = {"__getattr__": __getattr__, "__dir__": __dir__, "__repr__": __repr__,
          "__module__": obf_path.rsplit(".", 1)[0], "__slots__": (),
          # Container dunders are exposed on every proxy; the real object raises
          # TypeError where they are unsupported (only bit vectors use them).
          "__len__": __len__, "__getitem__": __getitem__, "__iter__": __iter__}
    return type(cls_name, (_Proxy,), ns)


def _signature_text(obj: Any) -> str:
    try:
        return f"({', '.join(str(p) for p in inspect.signature(obj).parameters.values())})"
    except (TypeError, ValueError):
        return ""  # boost functions: the docstring already starts with the signature


# =========================================================================
# Factories
# =========================================================================

@functools.lru_cache(maxsize=None)
def molkit() -> Obfuscator:
    return Obfuscator("molkit", RDKIT_FUNCS, RDKIT_CLASSES, RDKIT_ARGS, RDKIT_EXTRA_TEXT, RDKIT_CONSTS)


@functools.lru_cache(maxsize=None)
def labkit() -> Obfuscator:
    import chemtools
    funcs = {f"chemtools.{r}": f"labkit.{o}" for r, o in CHEMTOOLS_FUNCS.items()}
    aliases = {f"labkit.{o}": getattr(chemtools, r) for r, o in CHEMTOOLS_ERRORS.items()}
    extra = {**CHEMTOOLS_ERRORS, **CHEMTOOLS_EXTRA_TEXT}
    return Obfuscator("labkit", funcs, CHEMTOOLS_CLASSES, CHEMTOOLS_ARGS, extra, aliases=aliases)


def for_library(library: str) -> Obfuscator:
    return {"rdkit": molkit, "chemtools": labkit}[library]()
