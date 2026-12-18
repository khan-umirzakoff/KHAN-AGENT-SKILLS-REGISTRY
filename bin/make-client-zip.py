#!/usr/bin/env python3
"""Builds the client edition of this setup: dist/agent-setup-<version>.zip.

It is the committed tree minus what is personal to the owner. Every edit below must still
match its source and the result must hold none of the BANNED words, or the build fails:
a new personal line in the rules cannot slip into a client's copy unnoticed.
"""
from __future__ import annotations  # macOS ships Python 3.9

import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP = "AGENT-SKILLS-REGISTRY"  # the rules name ~/Projects/AGENT-SKILLS-REGISTRY
DROP = ("profiles", "global/linux", "global/claude", "client", "dist", "INSTALL.md", "README.md", ".gitignore",
        "bin/make-client-zip.py", "global/rules/guides/research.md")
RULES = "global/rules/"
# (file or folder prefix, pattern, replacement): each must match at least once
EDITS = [
    (RULES + "core.md", r" on both laptops \(MacBook and Ubuntu\)", ""),
    (RULES + "core.md", r" Dated lines `\(owner, YYYY-MM-DD\)` are pruned once models no longer need them\.", ""),
    (RULES, r" \(owner, \d{4}-\d\d-\d\d(?:, updated \d{4}-\d\d-\d\d)?\)", ""),
    (RULES, r"; owner, \d{4}-\d\d-\d\d\)", ")"),
    (RULES + "guides/setup.md", r"khan-agent-profiles/\{[^}]+\}\.mcp\.json", "agent-profiles/<name>.mcp.json"),
    (RULES + "guides/registry.md", r" Commit to `main` and push right away, the one exception to the branch rule: an unmerged rule reaches no machine \(the repo is public[^)]*\); both laptops pull it every 30 minutes\.",
     " Then run `bin/sync.sh` there. Rules of your own go in `global/rules/local.md`, which an update never overwrites."),
    (RULES + "core.md", r" \(usually Uzbek\)", ""),
    (RULES + "core.md", r"\(subagent, Codex, `agy`, a new session", "(subagent, Codex, a new session"),
    (RULES + "guides/briefs.md", r"a subagent, Codex, `agy`, or a new session", "a subagent, Codex or a new session"),
    (RULES + "core.md", r" \(WLCM and Paylov: [^)]*\)", ""),
    (RULES + "core.md", r"never into this public registry or", "never into this registry or"),
    (RULES + "guides/ui.md", "«Kirim qo'shish»", '"Add income"'),
    (RULES + "guides/codex.md", r"Read before asking Codex \(OpenAI, ChatGPT Plus, a separate quota\)",
     "Only where the Codex CLI is installed; otherwise an Opus subagent does these reviews. Read before asking Codex"),
    (RULES + "core.md", r"\n- \*\*Research or transcription through Gemini\*\*[^\n]*", ""),
    (RULES + "guides/setup.md", r"; on the owner's machines also the `coolify`[^)]*\)", ")"),
    (RULES + "guides/setup.md", r" Attach other heavy/write servers \([^)]*\) per project", " Attach heavy or write-capable servers per project"),
    (RULES + "guides/setup.md", r" On the owner's machines `coolify`[^.]* are attached globally, not per project\.", ""),
    (RULES + "guides/setup.md", r": `mobile` drives [^.]*\.", "."),
    ("templates/project-AGENTS.md", r": <https://github\.com/khan-umirzakoff/[^>]+>", "."),
    ("templates/project-AGENTS.md", r"Reply to the owner in Uzbek", "Reply to the owner in his language"),
]
RENAME = {"khan-agent-profiles": "agent-profiles", "khan-core.md": "core-rules.md",
          "com.khan.global-claude-sync": "com.agent-setup.rules-sync"}
PERSONAL_STACKS = ("personal-memory", "reverse")
BANNED = re.compile(r"khan|buzzi|uzbek|coolify_(?!url\b)|shaxsiy|crosstalk|laptops|macbook|/Users/|hermes|\bagy\b|\bomi\b", re.I)


def client_manifest(text: str) -> str:
    m = json.loads(text)
    m["globalSkills"] = [s for s in m["globalSkills"] if re.fullmatch(r"[\w.-]+/[\w.-]+", s["source"])]
    m["stackSkills"] = {k: v for k, v in m["stackSkills"].items() if k not in PERSONAL_STACKS}
    m.pop("profileMcps", None)
    c = m["claude"]
    c["marketplaces"] = {k: v for k, v in c["marketplaces"].items() if v != "private"}
    c["plugins"] = [p for p in c["plugins"] if not p.get("private")]
    m["manualSteps"] = [s for s in m["manualSteps"] if not BANNED.search(s)]
    return json.dumps(m, indent=2, ensure_ascii=False) + "\n"


def build(version: str, out: Path) -> list[str]:
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    date = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs"], capture_output=True, text=True, check=True).stdout.strip()
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", "HEAD"], capture_output=True, check=True).stdout
    files: dict[str, bytes] = {}
    modes: dict[str, int] = {}
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for member in t.getmembers():
            if member.isfile() and not any(member.name == d or member.name.startswith(d + "/") for d in DROP):
                files[member.name] = t.extractfile(member).read()
                modes[member.name] = member.mode
    files["README.md"] = (ROOT / "client/README.md").read_bytes() + f"\nVersion {version} ({date}, source {commit}).\n".encode()
    modes["README.md"] = 0o644
    files["global/skills-manifest.json"] = client_manifest(files["global/skills-manifest.json"].decode()).encode()

    problems = []
    unmatched = set(range(len(EDITS)))
    for name in sorted(files):
        try:
            text = files[name].decode()
        except UnicodeDecodeError:
            continue
        for i, (where, pattern, repl) in enumerate(EDITS):
            if name.startswith(where):
                text, n = re.subn(pattern, repl, text)
                if n:
                    unmatched.discard(i)
        for old, new in RENAME.items():
            text = text.replace(old, new)
        for no, line in enumerate(text.splitlines(), 1):
            hit = BANNED.search(line)
            if hit:
                problems.append(f"{name}:{no}: personal word '{hit.group(0)}'")
        files[name] = text.encode()
    problems += [f"edit no longer matches its source: {EDITS[i][0]} / {EDITS[i][1]}" for i in sorted(unmatched)]
    if problems:
        return problems

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{TOP}/{name}")
            info.external_attr = (modes[name] & 0o777) << 16  # keep the scripts executable
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    return []


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"v\d+(\.\d+)*", sys.argv[1]):
        print(f"usage: {Path(sys.argv[0]).name} v1   (builds dist/agent-setup-v1.zip from the last commit)")
        return 2
    out = ROOT / "dist" / f"agent-setup-{sys.argv[1]}.zip"
    problems = build(sys.argv[1], out)
    if problems:
        print("NOT BUILT:\n  " + "\n  ".join(problems))
        return 1
    with zipfile.ZipFile(out) as z, tempfile.TemporaryDirectory() as tmp:
        z.extractall(tmp)  # the zip opens and holds what a client needs to start
        assert (Path(tmp) / TOP / "bin/setup-machine.py").exists() and (Path(tmp) / TOP / "README.md").exists()
        print(f"{out}: {len(z.namelist())} files, {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
