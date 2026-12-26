"""Make it impossible for a test to reach a real account or the network.

What it does: replaces cloud settings by fake ones and refuses every connection that leaves this computer.
Who calls it: pytest, before it imports any test.
What it returns: nothing; a forbidden connection raises `RuntimeError`.

    pytest -> conftest: fake keys, no profile -> socket guard -> tests -> 127.0.0.1 only
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# os holds the settings that cloud libraries read.
import os

# Every network library ends in this module.
import socket

# Paths work the same on all systems.
from pathlib import Path

# Any matches the different shapes of an address.
from typing import Any

# This project uses no cloud; the fakes protect the reader if a later change adds a library.
os.environ |= {"AWS_ACCESS_KEY_ID": "testing", "AWS_SECRET_ACCESS_KEY": "testing", "AWS_EC2_METADATA_DISABLED": "true"}
# Port 9 always refuses, so a forgotten address cannot reach a real service.
os.environ["AWS_ENDPOINT_URL"] = "http://127.0.0.1:9"
# Real settings of the person who runs the tests are hidden.
for name in ("AWS_SESSION_TOKEN", "AWS_PROFILE", "AWS_DEFAULT_PROFILE"):
    # A missing name is fine.
    os.environ.pop(name, None)
# Both files of the cloud library point to a place that does not exist.
for name in ("AWS_CONFIG_FILE", "AWS_SHARED_CREDENTIALS_FILE"):
    # A path inside the tests folder that nobody creates.
    os.environ[name] = str(Path(__file__).with_name("no-such-file"))

# The real method, kept for connections inside this computer.
CONNECT = socket.socket.connect


# Takes the place of the method that opens connections.
def guarded(self: socket.socket, address: Any) -> None:
    """Allow this computer only."""
    # Network addresses are pairs; local pipes of the system are plain texts.
    if isinstance(address, tuple) and address[0] not in ("127.0.0.1", "::1", "localhost"):
        # The test fails with the address in the message.
        raise RuntimeError(f"a test tried to leave this computer: {address[0]}")
    # A local connection goes on as usual.
    CONNECT(self, address)


# setattr replaces the method for the whole test run.
setattr(socket.socket, "connect", guarded)  # noqa: B010  # a plain assignment would fail the type check
