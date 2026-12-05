import re

import pytest

from ifbench import tasks as T
from ifbench.obfuscation import RDKIT_FUNCS, labkit, molkit

ALL_SMILES = ([T.IBUPROFEN, T.CAFFEINE, T.ASPIRIN, T.SALICYLIC, T.NICOTINE, T.MENTHOL_FLAT, T.IMATINIB,
               T.ATORVASTATIN, T.DICLOFENAC_NA, T.METHIONINE, "NN", "ClCCl", "O=C=O", "[Na+].[Cl-]"]
              + T.MIXED_VALIDITY + T.SCREEN + T.DUPLICATES + T.SIMILARITY_POOL + T.RO5_SET)

# Distinctive RDKit identifiers that must never reach an agent in obfuscated conditions.
LEAK = re.compile(r"\brdkit\b|RDKit|\bChem\b|AllChem|Descriptors|MolFromSmiles|MolToSmiles|GetNumAtoms|"
                  r"GetMorgan|DataStructs|rdMolDescriptors|isomericSmiles|ROMol|\bMol\b")
LEAK_CT = re.compile(r"chemtools|molecular_weight|canonical_smiles|largest_fragment|InvalidSmilesError|\bMolecule\b")


@pytest.mark.parametrize("obf", [molkit(), labkit()], ids=["molkit", "labkit"])
def test_sanitizer_leaves_smiles_and_units_alone(obf):
    for s in ALL_SMILES:
        assert obf.sanitize(s) == s
        assert obf.sanitize(f"result: {s!r}") == f"result: {s!r}"
    assert obf.sanitize("MW = 206.3 g/mol, 5 unique molecules") == "MW = 206.3 g/mol, 5 unique molecules"


def test_molkit_docs_do_not_leak():
    for e in molkit().doc_entries(obfuscated=True):
        text = f"{e.name}\n{e.signature}\n{e.doc}"
        assert not LEAK.search(text), (e.name, LEAK.search(text).group(0))


def test_labkit_docs_do_not_leak():
    for e in labkit().doc_entries(obfuscated=True):
        text = f"{e.name}\n{e.signature}\n{e.doc}"
        assert not LEAK_CT.search(text), (e.name, LEAK_CT.search(text).group(0))


def test_same_surface_in_both_doc_versions():
    for obf in (molkit(), labkit()):
        assert len(obf.doc_entries(True)) == len(obf.doc_entries(False))


def test_molkit_error_messages_do_not_leak():
    mk = molkit()
    mods = mk.build_package()
    for m in mods.values():
        for name in m.__all__:
            f = getattr(m, name)
            if not callable(f) or isinstance(f, type):
                continue
            try:
                f(None)
            except Exception as exc:
                msg = mk.sanitize(str(exc))
                assert not LEAK.search(msg), (name, msg)


def test_molkit_works_like_rdkit():
    mods = molkit().build_package()
    struct, calc, sig = mods["molkit.struct"], mods["molkit.calc"], mods["molkit.sig"]
    s = struct.read_line(T.IBUPROFEN)
    assert s.n_nodes() == 15 and struct.add_light(s).n_nodes() == 33
    assert calc.mass_avg(s) == pytest.approx(206.285, abs=1e-3)
    assert struct.read_line("C1CC") is None  # the silent failure is preserved
    g = sig.radial_generator(depth=2, width=2048)
    assert 0 < sig.overlap_score(g.make(s), g.make(struct.read_line(T.ASPIRIN))) < 1
    with pytest.raises(TypeError):
        struct.write_line(s, isomericSmiles=False)  # real keyword names are rejected
    assert [a.element() for a in struct.read_line("CO").nodes()] == ["C", "O"]


def test_labkit_keeps_good_errors():
    mods = labkit().build_package()
    lk = mods["labkit"]
    with pytest.raises(lk.LineReadError):
        lk.load("C1CC")
    assert lk.summary("CCO")["mass_avg"] == pytest.approx(46.069, abs=1e-3)
    assert repr(lk.load("OCC")) == "Struct('CCO')"


def test_every_mapped_rdkit_name_exists():
    from ifbench.obfuscation import _resolve
    for real in RDKIT_FUNCS:
        _resolve(real)
