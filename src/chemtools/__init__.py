"""chemtools: an agent-friendly wrapper around RDKit.

Design rules (the "good interface" treatment):
  1. Fail loudly. Invalid input raises a ChemToolsError subclass with a message
     saying what went wrong and how to fix it. RDKit often returns None or
     silently does the wrong thing instead.
  2. Plain inputs and outputs. Functions accept SMILES strings (or Molecule
     objects) and return Python numbers, strings, lists and dicts.
  3. Explicit names and units: molecular_weight (g/mol), tpsa (A^2).
  4. Defaults are stated, and the surprising ones are explained in the
     docstring (e.g. hydrogens are not counted unless you ask).

Quick start:
    >>> import chemtools as ct
    >>> ct.molecular_weight("CCO")
    46.069
    >>> ct.parse("C1CC")          # raises InvalidSmilesError, does not return None
"""
from .errors import (
    ChemToolsError,
    InvalidSmilesError,
    InvalidSmartsError,
    InvalidReactionError,
    EmbeddingError,
)
from .core import (
    Molecule,
    parse,
    is_valid_smiles,
    validate_smiles_list,
    canonical_smiles,
    inchikey,
    molecular_formula,
    molecular_weight,
    exact_mass,
    logp,
    tpsa,
    hbond_donors,
    hbond_acceptors,
    rotatable_bonds,
    ring_count,
    aromatic_ring_count,
    atom_count,
    heavy_atom_count,
    count_element,
    formal_charge,
    fraction_csp3,
    lipinski,
    stereocenters,
    largest_fragment,
    neutralize,
    has_substructure,
    count_substructure,
    murcko_scaffold,
    fingerprint_bits,
    tanimoto_similarity,
    most_similar,
    run_reaction,
    embed_3d,
    describe,
)

__all__ = [n for n in dir() if not n.startswith("_")]
