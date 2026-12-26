"""Prove that the project works alone: no cloud, no network, no secret.

What it does: tries to leave the computer, and looks for cloud libraries in the project.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    socket -> guard -> refused      pyproject.toml, src -> no cloud library
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# os shows the settings that a cloud library would read.
import os

# The module that conftest.py guards.
import socket

# subprocess imports the package in a clean Python.
import subprocess

# The running Python.
import sys

# Paths work the same on all systems.
from pathlib import Path

# pytest gives the check for expected errors.
import pytest

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]


# A guard that was never tried is only a hope.
def test_the_network_is_refused() -> None:
    """A connection to another computer fails before it starts."""
    # The address is reserved for documentation, so it belongs to nobody.
    with socket.socket() as line, pytest.raises(RuntimeError, match=r"192\.0\.2\.1"):
        # The guard must stop this call.
        line.connect(("192.0.2.1", 443))


# The computer of the reader may hold real profiles.
def test_no_real_account_is_visible() -> None:
    """Fake keys are set and the real files are hidden."""
    # The key is the fake one.
    assert os.environ["AWS_ACCESS_KEY_ID"] == "testing"
    # No profile can bring a real key back.
    assert "AWS_PROFILE" not in os.environ
    # The credentials file does not exist.
    assert not Path(os.environ["AWS_SHARED_CREDENTIALS_FILE"]).exists()


# The strongest protection is that no such library is there.
def test_the_normal_path_loads_no_cloud_and_no_language_model() -> None:
    """Importing the study brings in neither a cloud library nor the optional packages."""
    # The names that must stay out.
    unwanted = "{'boto3', 'botocore', 'azure', 'google', 'databricks', 'openai', 'onnxruntime', 'tokenizers'}"
    # A new Python shows only what our code loads.
    code = f"import sys, review_rating.app, review_rating.measure; print(sorted({unwanted} & set(sys.modules)))"
    # An import error fails the test through check=True.
    done = subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True, cwd=ROOT)
    # An empty list means that nothing was loaded.
    assert done.stdout.strip() == "[]"
