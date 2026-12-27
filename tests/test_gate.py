import json

import pytest

from src.models.gate import VerdictTooLow, check_verdict, main, read_verdict


def test_verdict_at_or_above_minimum_passes():
    check_verdict("satisfactory_with_caveats", "satisfactory_with_caveats")
    check_verdict("fully_satisfactory", "satisfactory_with_caveats")


def test_verdict_below_minimum_fails():
    with pytest.raises(VerdictTooLow):
        check_verdict("not_satisfactory", "satisfactory_with_caveats")


def test_unknown_minimum_is_an_error():
    with pytest.raises(ValueError):
        check_verdict("fully_satisfactory", "great")


def test_read_verdict_reads_audit_file(tmp_path):
    path = tmp_path / "audit.json"
    path.write_text(json.dumps({"verdict": "satisfactory_with_caveats"}), encoding="utf-8")
    assert read_verdict(path) == "satisfactory_with_caveats"


def test_read_verdict_rejects_unknown_verdict(tmp_path):
    path = tmp_path / "audit.json"
    path.write_text(json.dumps({"verdict": "maybe"}), encoding="utf-8")
    with pytest.raises(ValueError):
        read_verdict(path)


def test_cli_returns_nonzero_when_gate_fails(tmp_path, monkeypatch, capsys):
    path = tmp_path / "audit.json"
    path.write_text(json.dumps({"verdict": "not_satisfactory"}), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["gate", "--audit", str(path)])
    assert main() == 1
    assert "GATE FAILED" in capsys.readouterr().err


def test_cli_returns_zero_when_gate_passes(tmp_path, monkeypatch):
    path = tmp_path / "audit.json"
    path.write_text(json.dumps({"verdict": "satisfactory_with_caveats"}), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["gate", "--audit", str(path)])
    assert main() == 0
