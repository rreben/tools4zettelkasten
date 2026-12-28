# test_mcp_stdio.py
# End-to-end tests: stdout of the MCP server carries only JSON-RPC (issue 7)

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from .context import tools4zettelkasten  # noqa: F401

try:
    import tools4zettelkasten.mcp_server  # noqa: F401
    HAS_MCP = True
except ImportError:
    HAS_MCP = False

requires_mcp = pytest.mark.skipif(
    not HAS_MCP, reason="mcp package not installed (requires Python 3.10+)")

REPO_ROOT = Path(__file__).parent.parent
CLI = ["-m", "tools4zettelkasten"]


@pytest.fixture
def env(tmp_path):
    for name in ("mycelium", "input", "images"):
        (tmp_path / name).mkdir()
    return dict(
        os.environ,
        PYTHONPATH=str(REPO_ROOT),
        PYTHONIOENCODING="utf-8",
        ZETTELKASTEN=str(tmp_path / "mycelium"),
        ZETTELKASTEN_INPUT=str(tmp_path / "input"),
        ZETTELKASTEN_IMAGES=str(tmp_path / "images"))


def start_server(args, env):
    return subprocess.Popen(
        [sys.executable] + args, env=env, text=True, encoding="utf-8",
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL)


def send(process, message):
    process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
    process.stdin.flush()


def request(process, request_id, method, params):
    """Send a request; the very next stdout line must be its response."""
    send(process, {"id": request_id, "method": method, "params": params})
    response = json.loads(process.stdout.readline())
    assert response["id"] == request_id
    return response["result"]


@requires_mcp
@pytest.mark.parametrize(
    "args", [CLI + ["mcp"], ["-m", "tools4zettelkasten.mcp_server"]],
    ids=["cli", "module"])
def test_stdout_carries_only_json_rpc(args, env, tmp_path):
    (tmp_path / "input" / "aaa.md").write_text("# Some Title\n\nText\n")
    (tmp_path / "mycelium" / "0_1_Note_e0d27e3ad.md").write_text(
        "# Note\n\n[Gone](0_2_Gone_aaaaaaaaa.md)\n")
    process = start_server(args, env)
    try:
        result = request(process, 1, "initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "test", "version": "1"}})
        assert result["serverInfo"]["name"] == "zettelkasten"
        send(process, {"method": "notifications/initialized"})

        tools = request(process, 2, "tools/list", {})["tools"]
        assert "stage_file" in [tool["name"] for tool in tools]

        # Renames the file, which used to print to stdout
        result = request(process, 3, "tools/call", {
            "name": "stage_file", "arguments": {"filename": "aaa.md"}})
        assert not result.get("isError")
        assert list((tmp_path / "input").glob("0_0_Some_Title_*.md"))

        # Reports the dangling link, which used to print to stdout
        result = request(process, 4, "tools/call", {
            "name": "preview_reorganize", "arguments": {}})
        assert not result.get("isError")

        remaining_output, _ = process.communicate(timeout=30)
        assert remaining_output == ""
    finally:
        process.kill()
        process.wait()


def test_incompatible_sdk_is_reported_on_stderr(env, tmp_path):
    # An SDK without mcp.server.fastmcp, as in version 2
    fake_sdk = tmp_path / "fake_sdk"
    (fake_sdk / "mcp" / "server").mkdir(parents=True)
    (fake_sdk / "mcp" / "__init__.py").touch()
    (fake_sdk / "mcp" / "server" / "__init__.py").touch()
    env["PYTHONPATH"] = os.pathsep.join([str(fake_sdk), str(REPO_ROOT)])

    result = subprocess.run(
        [sys.executable] + CLI + ["mcp"], env=env, text=True,
        encoding="utf-8", capture_output=True, timeout=60)

    assert result.returncode != 0
    assert result.stdout == ""
    assert "mcp[cli]>=1.28,<2" in result.stderr


def test_other_commands_keep_the_banner(env):
    result = subprocess.run(
        [sys.executable] + CLI + ["settings"], env=env, text=True,
        encoding="utf-8", capture_output=True, timeout=60)

    assert result.returncode == 0
    assert "Initializing of tools4zettelkasten" in result.stdout
