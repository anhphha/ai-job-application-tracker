"""Regression tests for credential-free imports and lazy API client creation."""

import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest

import assessor
import extractor
from models import JobAssessment, JobExtraction


def test_imports_do_not_load_credentials_or_create_clients():
    """Import both modules without any credentials, dotenv access or API calls."""
    script = """
import socket
import dotenv
import openai

def forbidden(*args, **kwargs):
    raise AssertionError("Import must not load credentials, initialize a client, or connect to a network")

dotenv.load_dotenv = forbidden
openai.OpenAI = forbidden
socket.socket.connect = forbidden
socket.socket.connect_ex = forbidden
socket.create_connection = forbidden

import extractor
import assessor
"""
    env = os.environ.copy()
    for name in ("OPENAI_API_KEY", "OPENAI_ADMIN_KEY"):
        env.pop(name, None)
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("module", [extractor, assessor])
def test_client_is_created_once_when_requested(monkeypatch, module):
    """Reuse a client and load dotenv only on the first actual request."""
    client = Mock()
    load_env = Mock()
    factory = Mock(return_value=client)
    monkeypatch.setattr(module, "load_dotenv", load_env)
    monkeypatch.setattr(module, "OpenAI", factory)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    module._get_client.cache_clear()
    try:
        load_env.assert_not_called()
        factory.assert_not_called()
        assert module._get_client() is client
        assert module._get_client() is client
        load_env.assert_called_once_with()
        factory.assert_called_once_with(api_key=None)
    finally:
        module._get_client.cache_clear()


def test_extraction_uses_lazy_client(monkeypatch):
    result = JobExtraction(company="Example")
    client = Mock()
    client.responses.parse.return_value.output_parsed = result
    monkeypatch.setattr(extractor, "_get_client", Mock(return_value=client))

    assert extractor.extract_job("Example is hiring.") is result
    args = client.responses.parse.call_args.kwargs
    assert args["model"] == extractor.MODEL_NAME
    assert args["text_format"] is JobExtraction
    assert "Example is hiring." in args["input"][0]["content"]


def test_assessment_uses_lazy_client(monkeypatch):
    client = Mock()
    result = object()
    client.responses.parse.return_value.output_parsed = result
    monkeypatch.setattr(assessor, "_get_client", Mock(return_value=client))

    assert assessor.assess_job("Example is hiring.", JobExtraction()) is result
    args = client.responses.parse.call_args.kwargs
    assert args["model"] == assessor.MODEL_NAME
    assert args["text_format"] is JobAssessment
    assert "Example is hiring." in args["input"][0]["content"]


def test_assessment_preserves_missing_output_validation(monkeypatch):
    client = Mock()
    client.responses.parse.return_value.output_parsed = None
    monkeypatch.setattr(assessor, "_get_client", Mock(return_value=client))

    with pytest.raises(ValueError, match="Model returned no parsed JobAssessment"):
        assessor.assess_job("Example is hiring.", JobExtraction())
