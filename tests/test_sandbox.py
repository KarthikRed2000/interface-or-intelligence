import os

import pytest

from ifbench.sandbox.executor import Sandbox


@pytest.fixture
def rd():
    with Sandbox("rdkit", False, timeout_s=10) as sb:
        yield sb


def test_state_persists_and_last_expression_prints(rd):
    assert rd.run("x = 41").error_type is None
    assert rd.run("x + 1").output.strip() == "42"


def test_rdkit_parse_errors_are_visible(rd):
    r = rd.run("from rdkit import Chem\nprint(Chem.MolFromSmiles('C1CC'))")
    assert "SMILES Parse Error" in r.output and "None" in r.output


def test_other_library_is_blocked(rd):
    r = rd.run("import chemtools")
    assert r.error_type == "ModuleNotFoundError" and "blocked_import:chemtools" in r.events


def test_help_disabled_and_api_keys_absent(rd, monkeypatch):
    assert "not available" in rd.run("help(len)").output
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    with Sandbox("rdkit", False) as sb:
        out = sb.run("import os\nprint(os.environ.get('ANTHROPIC_API_KEY'), os.environ.get('OPENAI_API_KEY'))").output
    assert out.strip() == "None None"


def test_protocol_survives_stdout_tampering(rd):
    r = rd.run("import sys, os\nsys.__stdout__.write('junk\\n')\nos.write(1, b'raw\\n')\nprint('fine')")
    assert r.output.strip() == "fine"


def test_timeout_restarts_session():
    with Sandbox("rdkit", False, timeout_s=2) as sb:
        sb.run("y = 1")
        assert sb.run("while True: pass").timed_out
        assert sb.run("y").error_type == "NameError"


def test_obfuscated_hides_real_names():
    with Sandbox("rdkit", True) as sb:
        assert sb.run("import rdkit").error_type == "ModuleNotFoundError"
        r = sb.run("import molkit\nm = molkit.struct.read_line('CCO')\nm")
        assert r.output.strip() == "<molkit.struct.Struct object>"
        r = sb.run("m.GetNumAtoms()")  # the agent's own text is quoted back unchanged
        assert "'GetNumAtoms'" in r.output
        r = sb.run("molkit.struct.write_line(None)")
        assert "rdkit" not in r.output.lower() and "MolToSmiles" not in r.output


def test_output_is_truncated():
    with Sandbox("chemtools", False, max_output_chars=200) as sb:
        r = sb.run("print('x' * 5000)")
        assert r.truncated and len(r.output) < 300
