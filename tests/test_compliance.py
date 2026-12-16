"""Compliance tests: no other AI model libraries and all network calls in param_client.py."""

import pathlib
import re


def test_no_disallowed_model_libraries():
    forbidden = re.compile(
        r"^\s*(?:import|from)\s+(?:openai|transformers|sentence_transformers|torch|anthropic|google\.generativeai|langchain)\b",
        re.MULTILINE,
    )
    for py_file in pathlib.Path("backend").rglob("*.py"):
        src = py_file.read_text(encoding="utf-8")
        assert not forbidden.search(src), f"Forbidden model import in {py_file}"


def test_network_calls_only_in_param_client():
    for py_file in pathlib.Path("backend").rglob("*.py"):
        if py_file.name == "param_client.py":
            continue
        src = py_file.read_text(encoding="utf-8")
        assert "requests" not in src, f"requests found outside param_client.py in {py_file}"
        assert "httpx" not in src, f"httpx found outside param_client.py in {py_file}"
