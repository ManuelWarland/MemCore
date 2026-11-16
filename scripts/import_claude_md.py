#!/usr/bin/env python3
"""Import ~/.claude/CLAUDE.md (global instructions/profile/rules) into MemCore.

CLAUDE.md is auto-loaded by Claude Code/Desktop via their own mechanism, but
other MCP clients (Codex CLI, etc.) never see it unless it's also here. Split
into one MemCore entry per section so it stays searchable/scoped rather than
one giant blob.

Idempotent: re-run any time CLAUDE.md changes.
"""

import os
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import memcore  # noqa: E402

CLAUDE_MD_PATH = Path(os.environ.get("MEMCORE_CLAUDE_MD", Path.home() / ".claude" / "CLAUDE.md"))
# fichier de règles communes à toutes les IA (CLAUDE.md le charge par @ : sans cet import, son contenu sortirait de la recherche)
COMMUN_PATH = Path(os.environ.get("MEMCORE_REGLES_COMMUNES", r"E:\QG IA Manu\3 - UTILITAIRES\RÈGLES ET CONVENTIONS\Regles-communes-IA.md"))
SOURCES = [(CLAUDE_MD_PATH, "claude-md-"), (COMMUN_PATH, "regles-communes-")]
SCOPE = "global"

SECTION_RE = re.compile(r"^#{1,2}\s+(.+?)\s*$", re.MULTILINE)
# Headings that describe the person rather than a rule -> stored as type "user".
PROFILE_HEADING_RE = re.compile(r"profil|profile|about (the |you|me)|who (you|i)|identit", re.I)


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")[:80]


def parse_sections(text):
    matches = list(SECTION_RE.finditer(text))
    sections = []
    for i, m in enumerate(matches):
        heading = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        sections.append((heading, body))
    return sections


def importer(chemin, prefixe):
    text = chemin.read_text(encoding="utf-8")
    imported = 0
    for heading, body in parse_sections(text):
        if not body:
            continue
        type_ = "user" if PROFILE_HEADING_RE.search(heading) else "feedback"
        name = prefixe + slugify(heading)
        memcore.add_entry(
            scope=SCOPE,
            type_=type_,
            name=name,
            content=body,
            description=heading,
            source_path=str(chemin),
        )
        imported += 1
        print(f"  [{SCOPE}] {name}")
    print(f"\nImported/updated: {imported} sections from {chemin.name}")
    return imported


def main():
    if not CLAUDE_MD_PATH.exists():
        print(f"CLAUDE.md not found: {CLAUDE_MD_PATH}", file=sys.stderr)
        return 1
    for chemin, prefixe in SOURCES:
        if chemin.exists():
            importer(chemin, prefixe)
        else:
            print(f"(absent, ignoré) {chemin}", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main())
