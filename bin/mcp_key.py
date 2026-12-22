#!/usr/bin/env python3
"""Prints one MCP server's key header as JSON: Claude Code's `headersHelper`, run at each connection.
Usage: mcp_key.py NAME, where NAME is in the manifest's `mcpKeys`."""
import json
import sys
from pathlib import Path


def key_value(k):
    """The header's value from the server's key file, or "" when the file is missing or empty."""
    path = Path(k["file"]).expanduser()
    if not path.exists():
        return ""
    text = path.read_text().strip()
    if path.suffix == ".json":
        return json.loads(text)["mcpServers"][k["name"]]["headers"].get(k["header"], "")
    return text and k.get("prefix", "") + text


if __name__ == "__main__":
    manifest = Path(__file__).resolve().parent.parent / "global/skills-manifest.json"
    key = next(k for k in json.loads(manifest.read_text())["mcpKeys"] if k["name"] == sys.argv[1])
    print(json.dumps({key["header"]: value} if (value := key_value(key)) else {}))
