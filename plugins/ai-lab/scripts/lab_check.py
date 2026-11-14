#!/usr/bin/env python3
"""Lab integrity checker and template renderer (Python 3, stdlib only). Plugin 0.2, quick mode.

Subcommands:
  check          Validate docs/lab against rules/artifact-contract.md, status-rules.md, sizing.md.
  render         Instantiate a template for the project's types and stage (strips other blocks).
  items          List items with what blocks them from starting.
  impact         Everything that depends on, traces to, or mentions the given IDs.
  next-id        The next free ID for one or more prefixes (R, Q, A, WI, CR, ...).
  summary        State, last approvals, integrity, open objections, unverified facts, items (exit 0).
  set            Set front-matter keys in one file (never status=approved).
  approve        Record the owner's reply that closes a step or a change: statuses, versions, approval row, state.
  start-item     Pick the named or next startable item (or resume the one in progress), check it, start it.
  accept-item    Record the owner's decision on a delivered item (needs an evidence record).
  reopen         Reopen approved files under a change (MAJOR version bump, back to draft), logged.
  team           Validate the generated builder agents and the CLAUDE.md block.
  release-check  Is the release scope accepted, covered, triaged and verified?

Exit codes: 0 ok, 1 errors found (check) or refused, 2 internal error.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN_ROOT / "templates"
PROFILES_DIR = PLUGIN_ROOT / "profiles"
STEPS_FILE = PLUGIN_ROOT / "rules" / "steps.json"
STEPS = json.loads(STEPS_FILE.read_text(encoding="utf-8"))
STEP_IDS = [s["id"] for s in STEPS["steps"]]
TYPES = tuple(STEPS["types"])
STAGES = tuple(STEPS["stages"])

STATUSES = ("draft", "approved", "superseded")
EXECUTION = ("todo", "in-progress", "delivered", "accepted", "rejected")
RISK_FLAGS = ("irreversible", "personal-data", "money", "external-party", "wide-footprint")
KINDS = ("new", "modify", "fix")
SIZES = ("S", "M")
LIFECYCLE_TYPES = ("brief", "conventions", "plan", "item", "change", "release")
RECORD_TYPES = ("evidence",)
DECISIONS = ("approved", "rejected", "stopped", "changed")
EVIDENCE_VERDICTS = ("pending", "accepted", "rejected")
CHALLENGE_STATUSES = ("open", "fixed", "noted", "logged")
# Finding categories (interaction.md §5.2). Every category but "other" is always high.
CATEGORIES = ("legal", "money", "data loss", "irreversible", "stop rule", "other")
SERIOUS = CATEGORIES[:-1]
# Coverage rows (interaction.md §5.5): one per universal-list line (U<n>, agents/challenger.md)
# and per checklist line of each active type (<type> <n>, profiles/<type>.md), for each challenged step.
COVERAGE_STEPS = ("1-shape", "2-plan")
COVERAGE_KEY_RE = re.compile(r"^(U\d+|[a-z][a-z-]* \d+)\b")
COVERAGE_RESULT_RE = re.compile(r"^(finding\b|covered by \S|not relevant\s*[-—–]\s*\S)", re.I)


def numbered_lines(text, start, end):
    """Numbers of the '<n>. …' lines between two markers of a file."""
    a = text.find(start)
    if a < 0:
        return []
    b = text.find(end, a + len(start))
    return [int(n) for n in re.findall(r"(?m)^\s*(\d+)\.\s+\S", text[a:b if b > 0 else None])]


def coverage_keys(types):
    keys = [f"U{n}" for n in numbered_lines((PLUGIN_ROOT / "agents" / "challenger.md").read_text(encoding="utf-8"),
                                            "<!-- universal-list:", "<!-- /universal-list -->")]
    for t in types:
        p = PROFILES_DIR / f"{t}.md"
        if p.exists():
            keys += [f"{t} {n}" for n in numbered_lines(p.read_text(encoding="utf-8"), "## Checklist", "\n## ")]
    return keys
ASSUMPTION_STATUSES = ("open", "answered", "confirmed", "wrong", "unverified", "verified")
APPROVE_STEPS = {"shape": "1-shape", "1-shape": "1-shape", "plan": "2-plan", "2-plan": "2-plan",
                 "ship": "4-ship", "4-ship": "4-ship", "change": "change"}

# prefix -> digit width (None = any number of digits)
PREFIX_WIDTH = {"G": 2, "R": 3, "Q": 2, "C": 2, "S": 2, "K": 2, "D": 2, "DONE": None,
                "A": 3, "O": 3, "WI": 3, "CR": 3}
ID_RE = re.compile(r"(?<![\w-])(" + "|".join(
    (rf"{p}-\d{{{w}}}" if w else rf"{p}-\d+")
    for p, w in sorted(PREFIX_WIDTH.items(), key=lambda kv: -len(kv[0]))) + r")(?![\w-])")
FILE_LEVEL_PREFIXES = ("WI", "CR")
# Where an inline ID may be defined. "log:<file>" = the named log.
DEFINED_IN = {"G": {"brief"}, "R": {"brief"}, "Q": {"brief"}, "C": {"brief"}, "S": {"brief"}, "K": {"brief"},
              "D": {"plan"}, "DONE": {"plan"}, "A": {"log:assumptions.md"}, "O": {"log:challenges.md"}}
TRACE_RULES = {"R": ("G",), "Q": ("G", "C"), "D": ("R", "Q", "C")}
ITEM_KEYS = ("type_profile", "traces", "kind", "execution", "risk_flags", "files", "size", "hours")

TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"^\d+\.\d+$")
APPROVAL_TOKEN_RE = re.compile(r"([A-Za-z0-9_.-]+)@(\d+\.\d+)")
APPROVAL_HASH_RE = re.compile(r"([A-Za-z0-9_.-]+@\d+\.\d+)#([0-9a-f]{8})")
MARKER_RE = re.compile(r"^<!--\s*(type|stage):\s*(.*?)\s*-->$")
MARKER_END_RE = re.compile(r"^<!--\s*/(type|stage)\s*-->$")


def prefix_of(id_: str) -> str:
    return id_.rsplit("-", 1)[0]


def today() -> str:
    return _dt.date.today().isoformat()


# --------------------------------------------------------------------------- parsing

def parse_scalar(val: str):
    val = val.strip()
    if val.startswith("[") and val.endswith("]"):
        return [x.strip().strip("'\"") for x in val[1:-1].split(",") if x.strip()]
    if len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
        return val[1:-1]
    return val


def split_row(line: str):
    """Cells of a Markdown table row; an escaped pipe (\\|) stays inside its cell."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def split_front_matter(text: str):
    """(front-matter dict or None, body text, body start line number, 1-based)."""
    if not text.startswith("---\n"):
        return None, text, 1
    end = text.find("\n---", 3)
    if end == -1:
        return None, text, 1
    fm = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, val = line.partition(":")
        if sep:
            val = re.sub(r"\s+#.*$", "", val) if not val.strip().startswith(("'", '"')) else val
            fm[key.strip()] = parse_scalar(val)
    rest = text[end + 4:]
    nl = rest.find("\n")
    body = rest[nl + 1:] if nl != -1 else ""
    return fm, body, text[: len(text) - len(body)].count("\n") + 1


def slugify(title: str) -> str:
    s = re.sub(r"[^\w\- ]", "", title.strip().lower(), flags=re.UNICODE)
    return s.replace(" ", "-")


@dataclass
class Section:
    level: int
    title: str
    start: int
    end: int
    optional: bool = False


@dataclass
class Doc:
    path: Path
    rel: str
    fm: dict
    lines: list
    body_start: int
    sections: list = field(default_factory=list)
    anchors: set = field(default_factory=set)

    @property
    def type(self):
        return (self.fm or {}).get("type", "")

    @property
    def status(self):
        return (self.fm or {}).get("status", "")

    @property
    def id(self):
        return (self.fm or {}).get("id", "")

    @property
    def strict(self):
        return self.status == "approved"

    def lineno(self, idx: int) -> int:
        return self.body_start + idx

    def section(self, title, level=2):
        return next((s for s in self.sections if s.level == level and s.title == title), None)

    def table_rows(self, title):
        """Data rows (cells) of the tables in a level-2 section."""
        sec = self.section(title)
        if not sec:
            return []
        rows = []
        for i in range(sec.start + 1, sec.end):
            s = self.lines[i].strip()
            if not s.startswith("|") or TABLE_SEP_RE.match(s):
                continue
            if i + 1 < sec.end and TABLE_SEP_RE.match(self.lines[i + 1].strip()):
                continue  # header
            rows.append((i, split_row(s)))
        return rows


def build_sections(lines):
    heads, in_code = [], False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            m = HEADING_RE.match(line)
            if m:
                heads.append((i, len(m.group(1)), m.group(2)))
    sections = []
    for n, (i, lvl, title) in enumerate(heads):
        end = next((j for j, l2, _ in heads[n + 1:] if l2 <= lvl), len(lines))
        optional = False
        for k in range(i + 1, min(i + 4, len(lines))):
            s = lines[k].strip()
            if not s:
                continue
            optional = s == "<!-- optional -->"
            break
        sections.append(Section(lvl, title, i, end, optional))
    return sections


def build_anchors(sections):
    seen, anchors = {}, set()
    for s in sections:
        base = slugify(s.title)
        n = seen.get(base, 0)
        anchors.add(base if n == 0 else f"{base}-{n}")
        seen[base] = n + 1
    return anchors


def content_lines(lines, start, end):
    """Meaningful lines in [start, end): not blank, comments, table headers/separators or sub-headings."""
    out, in_comment = [], False
    for i in range(start, end):
        s = lines[i].strip()
        if in_comment:
            in_comment = "-->" not in s
            continue
        if s.startswith("<!--"):
            in_comment = "-->" not in s
            continue
        if not s or HEADING_RE.match(s) or TABLE_SEP_RE.match(s):
            continue
        if s.startswith("|") and i + 1 < end and TABLE_SEP_RE.match(lines[i + 1].strip()):
            continue
        out.append(i)
    return out


def load_doc(path: Path) -> Doc:
    fm, body, start = split_front_matter(path.read_text(encoding="utf-8"))
    lines = body.splitlines()
    doc = Doc(path, os.path.relpath(path), fm, lines, start)
    doc.sections = build_sections(lines)
    doc.anchors = build_anchors(doc.sections)
    return doc


def fingerprint(doc: Doc) -> str:
    """Hash of a file's own content, ignoring the keys that approval and execution change."""
    keep = {k: v for k, v in sorted((doc.fm or {}).items())
            if k not in ("status", "version", "last_updated", "execution", "base_commit")}
    text = json.dumps(keep, sort_keys=True) + "\n" + "\n".join(l.rstrip() for l in doc.lines).strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]


# --------------------------------------------------------------------------- render

def render_text(text: str, types, stage, keep_budget=False) -> str:
    out, stack = [], []
    for line in text.splitlines():
        s = line.strip()
        m = MARKER_RE.match(s)
        if m:
            vals = m.group(2).split()
            stack.append(any(t in vals for t in types) if m.group(1) == "type" else stage in vals)
            continue
        if MARKER_END_RE.match(s):
            if stack:
                stack.pop()
            continue
        if not all(stack):
            continue
        if not keep_budget and re.match(r"^<!--\s*budget:\s*\d+(\+\d+/item)?\s*-->$", s):
            continue
        out.append(line)
    collapsed = []
    for line in out:
        if line.strip() == "" and collapsed and collapsed[-1].strip() == "":
            continue
        collapsed.append(line)
    return "\n".join(collapsed).rstrip() + "\n"


def template_path(name: str) -> Path:
    if not name.endswith(".md"):
        name += ".md"
    return TEMPLATES / name


def lab_version() -> str:
    try:
        return json.loads((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    except Exception:  # noqa: BLE001
        return "unknown"


def known_types():
    return sorted(p.stem for p in PROFILES_DIR.glob("*.md") if p.stem != "stages")


def template_spec(type_: str, types, stage):
    """Level-2 sections (title, optional) and line budget for a file type, from its template."""
    tp = TEMPLATES / f"{type_}.md"
    if not tp.exists():
        return None
    _, body, _ = split_front_matter(render_text(tp.read_text(encoding="utf-8"), types, stage, keep_budget=True))
    lines = body.splitlines()
    budget, per_item = None, 0
    for line in lines:
        m = re.match(r"^\s*<!--\s*budget:\s*(\d+)(?:\+(\d+)/item)?\s*-->\s*$", line)
        if m:
            budget, per_item = int(m.group(1)), int(m.group(2) or 0)
    return {"sections": [(s.title, s.optional) for s in build_sections(lines) if s.level == 2],
            "budget": budget, "per_item": per_item}


# --------------------------------------------------------------------------- model

@dataclass
class Finding:
    severity: str
    where: str
    code: str
    message: str


class Lab:
    def __init__(self, root: Path):
        self.root = root
        self.findings: list[Finding] = []
        self.docs: list[Doc] = []
        self.state: Doc | None = None
        self.by_file_id: dict[str, Doc] = {}
        self.defs: dict[str, tuple[Doc, int, str]] = {}
        self.profiles = {p.stem: split_front_matter(p.read_text(encoding="utf-8"))[0] or {}
                         for p in PROFILES_DIR.glob("*.md") if p.stem != "stages"}
        self.approvals: set[str] = set()
        self.approval_hash: dict[str, str] = {}
        self.rows: list[list[str]] = []

    def add(self, sev, where, code, msg, idx=None):
        if isinstance(where, Doc):
            where = where.rel if idx is None else f"{where.rel}:{where.lineno(idx)}"
        self.findings.append(Finding(sev, str(where), code, msg))

    def soft(self, doc: Doc):
        return "error" if doc.strict else "warning"

    @property
    def sfm(self):
        return (self.state.fm or {}) if self.state else {}

    @property
    def types(self):
        t = self.sfm.get("types", [])
        return t if isinstance(t, list) else [t]

    @property
    def stage(self):
        return self.sfm.get("stage", "new")

    def doc_at(self, rel):
        f = (self.root / rel).resolve()
        return next((d for d in self.docs if d.path.resolve() == f), None)

    def items(self, live=True):
        return [d for d in self.docs if d.type == "item" and (not live or d.status != "superseded")]

    def evidence(self, wi):
        ev = [d for d in self.docs if d.type == "evidence" and d.fm.get("subject") == wi]
        return sorted(ev, key=lambda d: (int(m.group(1)) if (m := re.search(r"-(\d+)$", d.path.stem)) else 0))

    def log_rows(self, name):
        d = self.doc_at(name)
        if not d:
            return []
        out = []
        for i, line in enumerate(d.lines):
            s = line.strip()
            if s.startswith("|") and not TABLE_SEP_RE.match(s):
                if i + 1 < len(d.lines) and TABLE_SEP_RE.match(d.lines[i + 1].strip()):
                    continue
                out.append((d, i, split_row(s)))
        return out

    def log_dicts(self, name):
        """(doc, line index, {header word: cell}) for every row of every table in a log.
        The key is the header's first word, lower-cased ('id', 'severity', 'category', 'status' …)."""
        d = self.doc_at(name)
        if not d:
            return []
        out, head = [], None
        for i, line in enumerate(d.lines):
            s = line.strip()
            if not s.startswith("|"):
                head = None
                continue
            if TABLE_SEP_RE.match(s):
                continue
            if i + 1 < len(d.lines) and TABLE_SEP_RE.match(d.lines[i + 1].strip()):
                head = [re.split(r"[\s(]", h.strip().lower(), maxsplit=1)[0] for h in split_row(s)]
                continue
            if head:
                cells = split_row(s)
                out.append((d, i, dict(zip(head, cells))))
        return out

    # -- load
    def load(self):
        if not self.root.is_dir():
            self.add("error", self.root, "no-lab", "docs/lab not found — run /lab")
            return False
        for path in sorted(self.root.rglob("*.md")):
            if "builders" in path.relative_to(self.root).parts[:1]:
                continue
            doc = load_doc(path)
            if doc.fm is None:
                self.add("error", doc, "front-matter", "missing YAML front-matter")
                continue
            if doc.type == "state":
                self.state = doc
            self.docs.append(doc)
        if not self.state:
            self.add("error", self.root / "state.md", "state", "state.md missing — run /lab")
        return True

    # -- state
    def check_state(self):
        st = self.state
        if not st:
            return
        fm = st.fm
        if str(fm.get("schema_version")) != "2":
            self.add("error", st, "state", "schema_version must be 2 (a 0.1 lab: see the CHANGELOG migration)")
        if fm.get("step") not in STEP_IDS:
            self.add("error", st, "state", f"step must be one of {STEP_IDS}")
        if fm.get("step_status") not in ("in-progress", "done"):
            self.add("error", st, "state", "step_status must be in-progress or done")
        if fm.get("stage") not in STAGES:
            self.add("error", st, "state", f"stage must be one of {STAGES}")
        if fm.get("mode") != "quick":
            self.add("error", st, "state", "mode must be quick (deep mode is not available yet)")
        if not self.types or len(self.types) > 2:
            self.add("error", st, "state", "types must list one or two project types")
        for t in self.types:
            if t not in self.profiles:
                self.add("error", st, "state", f"unknown type '{t}' (known: {sorted(self.profiles)})")
        for i, line in enumerate(st.lines):
            s = line.strip()
            if not s.startswith("|") or TABLE_SEP_RE.match(s):
                continue
            cells = split_row(s)
            if len(cells) < 5 or cells[0].lower() == "step":
                continue
            self.rows.append(cells)
            if cells[2] in ("approved", "accepted"):
                for m in APPROVAL_TOKEN_RE.finditer(cells[3]):
                    self.approvals.add(f"{m.group(1)}@{m.group(2)}")
                for m in APPROVAL_HASH_RE.finditer(cells[3]):
                    self.approval_hash[m.group(1)] = m.group(2)

    # -- one file
    def check_doc(self, doc: Doc):
        fm, t = doc.fm, doc.type
        if t in ("state", "log"):
            return
        if t in RECORD_TYPES:
            for k in ("id", "subject", "verdict", "date"):
                if k not in fm:
                    self.add("error", doc, "record", f"evidence record missing '{k}'")
            if fm.get("verdict") and fm["verdict"] not in EVIDENCE_VERDICTS:
                self.add("error", doc, "record", f"verdict must be one of {EVIDENCE_VERDICTS}")
            self.check_sections(doc, "warning")
            return
        if t not in LIFECYCLE_TYPES:
            self.add("error", doc, "type", f"unknown type '{t}'")
            return
        for k in ("id", "type", "status", "version", "depends_on", "last_updated"):
            if k not in fm:
                self.add("error", doc, "front-matter", f"missing '{k}'")
        if fm.get("status") and fm["status"] not in STATUSES:
            self.add("error", doc, "status", f"status must be one of {STATUSES}")
        ver = str(fm.get("version", ""))
        if ver and not VERSION_RE.match(ver):
            self.add("error", doc, "version", "version must be MAJOR.MINOR")
        if fm.get("last_updated") and not DATE_RE.match(str(fm["last_updated"])):
            self.add(self.soft(doc), doc, "date", "last_updated must be YYYY-MM-DD")
        if not isinstance(fm.get("depends_on", []), list):
            self.add("error", doc, "front-matter", "depends_on must be a list")
        fid = doc.id
        if fid:
            if fid in self.by_file_id:
                self.add("error", doc, "duplicate-id", f"file id '{fid}' also used by {self.by_file_id[fid].rel}")
            else:
                self.by_file_id[fid] = doc
        if doc.status == "approved":
            token = f"{fid}@{ver}"
            if token not in self.approvals:
                self.add("error", doc, "unlogged-approval", f"approved but '{token}' has no approval row in state.md")
            if VERSION_RE.match(ver) and int(ver.split(".")[0]) < 1:
                self.add("error", doc, "version", "approved files have version ≥ 1.0")
            if token in self.approval_hash and fingerprint(doc) != self.approval_hash[token]:
                self.add("error", doc, "edited-after-approval",
                         f"{token} changed after its approval — undo the edit, or change it with /lab:change")
        for i, line in enumerate(doc.lines):
            if re.search(r"<!--\s*/?(type|stage|tier|profile):?\s", line + " "):
                self.add("error", doc, "template-marker", "unrendered type/stage marker — use lab_check.py render", i)
            if doc.strict and "{{" in line:
                self.add("error", doc, "placeholder", f"placeholder left: {line.strip()[:60]}", i)
            if "[NEEDS CLARIFICATION" in line:
                self.add("error", doc, "marker", "clarification markers are gone in 0.2: log an assumption instead", i)
        self.check_sections(doc, self.soft(doc))

    def check_sections(self, doc: Doc, sev):
        types = [doc.fm.get("type_profile")] if doc.type == "item" else self.types
        spec = template_spec(doc.type, types, self.stage)
        if not spec:
            return
        present = {s.title: s for s in doc.sections if s.level == 2}
        for title, optional in spec["sections"]:
            if "{{" in title:
                continue
            sec = present.get(title)
            if sec is None:
                if optional:
                    continue
                if doc.status in ("approved", "superseded"):
                    self.add("warning", doc, "template-drift",
                             f"section '## {title}' (added to the template after approval) is missing")
                else:
                    self.add(sev, doc, "missing-section", f"required section '## {title}' missing")
                continue
            if not optional and not content_lines(doc.lines, sec.start + 1, sec.end):
                self.add(sev, doc, "empty-section", f"section '## {title}' is empty", sec.start)
        budget = spec["budget"] + spec["per_item"] * len(self.items()) if spec["budget"] else None
        if budget and len(doc.lines) > budget:
            self.add("warning", doc, "budget", f"{len(doc.lines)} lines exceeds the {budget}-line budget")

    # -- inline IDs
    def index_definitions(self):
        for doc in self.docs:
            where = f"log:{doc.path.name}" if doc.type == "log" else doc.type
            if doc.type not in LIFECYCLE_TYPES + ("log",):
                continue
            for i, line in enumerate(doc.lines):
                s = line.strip()
                cand, scope = None, None
                m = re.match(r"^\|\s*([A-Z]+-\d+)\s*\|", s)
                if m and not TABLE_SEP_RE.match(s):
                    cand, scope = m.group(1), s
                else:
                    hm = HEADING_RE.match(s)
                    im = re.match(r"^([A-Z]+-\d+)\b", hm.group(2)) if hm else None
                    if im:
                        cand = im.group(1)
                        sec = next((x for x in doc.sections if x.start == i), None)
                        scope = "\n".join(doc.lines[i:(sec.end if sec else i + 1)])
                if not cand or not ID_RE.fullmatch(cand):
                    continue
                allowed = DEFINED_IN.get(prefix_of(cand))
                if not allowed or where not in allowed:
                    continue
                if cand in self.defs:
                    self.add("error", doc, "duplicate-id", f"{cand} already defined in {self.defs[cand][0].rel}", i)
                    continue
                self.defs[cand] = (doc, i, scope)
        for fid, doc in self.by_file_id.items():
            if ID_RE.fullmatch(fid) and prefix_of(fid) in FILE_LEVEL_PREFIXES:
                self.defs.setdefault(fid, (doc, 0, " ".join(map(str, doc.fm.get("traces", []) or []))))

    def check_refs(self):
        for id_, (doc, i, scope) in self.defs.items():
            need = TRACE_RULES.get(prefix_of(id_))
            if need and not [r for r in ID_RE.findall(scope) if r != id_ and prefix_of(r) in need and r in self.defs]:
                self.add(self.soft(doc), doc, "trace", f"{id_} must reference a defined {' or '.join(need)}", i)
        for doc in self.docs:
            if doc.type == "state":
                continue
            sev = "error" if doc.strict else "warning"
            in_comment = False
            for i, line in enumerate(doc.lines):
                s = line.strip()
                if in_comment or s.startswith("<!--"):
                    in_comment = "-->" not in s
                    continue
                for ref in ID_RE.findall(line):
                    if ref not in self.defs:
                        self.add(sev, doc, "dangling-ref", f"{ref} is referenced but never defined", i)

    # -- links
    def check_links(self):
        for doc in self.docs:
            sev = self.soft(doc) if doc.type in LIFECYCLE_TYPES else "warning"
            for i, line in enumerate(doc.lines):
                if "{{" in line:
                    continue
                for target in LINK_RE.findall(line):
                    if re.match(r"^[a-z]+:", target):
                        continue
                    path_part, _, anchor = target.partition("#")
                    tgt = (doc.path.parent / path_part).resolve() if path_part else doc.path
                    if path_part and not tgt.exists():
                        self.add(sev, doc, "broken-link", f"link target not found: {target}", i)
                        continue
                    if anchor and tgt.suffix == ".md":
                        tdoc = next((d for d in self.docs if d.path.resolve() == tgt.resolve()), None)
                        anchors = tdoc.anchors if tdoc else build_anchors(build_sections(tgt.read_text().splitlines()))
                        if anchor not in anchors:
                            self.add(sev, doc, "broken-anchor", f"anchor '#{anchor}' not found in {path_part or doc.rel}", i)
            deps = doc.fm.get("depends_on") if isinstance(doc.fm.get("depends_on"), list) else []
            for dep in deps:
                if dep not in self.by_file_id:
                    self.add(self.soft(doc), doc, "depends-on", f"depends_on '{dep}' is not a known file id")

    # -- items
    def check_items(self):
        items = {d.id: d for d in self.items(live=False)}
        for doc in items.values():
            fm, sev = doc.fm, self.soft(doc)
            for k in ITEM_KEYS:
                if k not in fm:
                    self.add("error", doc, "item-field", f"item missing '{k}'")
            tp = fm.get("type_profile")
            pdata = self.profiles.get(tp)
            if tp and pdata is None:
                self.add("error", doc, "item-type", f"unknown type '{tp}'")
            elif tp and self.types and tp not in self.types:
                self.add("error", doc, "item-type", f"type '{tp}' is not one of the project's types {self.types}")
            for k, allowed in (("kind", KINDS), ("execution", EXECUTION), ("size", SIZES)):
                if fm.get(k) and fm[k] not in allowed:
                    self.add("error", doc, "item-field", f"{k} must be one of {allowed}" + (" (no L — split)" if k == "size" else ""))
            if fm.get("hours") and not re.match(r"^\d+(\.\d+)?$", str(fm["hours"])):
                self.add(sev, doc, "item-field", "hours must be a number")
            flags = fm.get("risk_flags") if isinstance(fm.get("risk_flags"), list) else []
            for f in flags:
                if f not in RISK_FLAGS:
                    self.add("error", doc, "item-field", f"unknown risk flag '{f}'")
            traces = fm.get("traces")
            if not traces or not isinstance(traces, list):
                self.add(sev, doc, "S7", "traces must list ≥ 1 R-nnn or Q-nn")
            else:
                for t in traces:
                    if not ID_RE.fullmatch(t) or prefix_of(t) not in ("R", "Q"):
                        self.add("error", doc, "S7", f"trace '{t}' is not an R-nnn or Q-nn")
                    elif t not in self.defs:
                        self.add(sev, doc, "S7", f"trace '{t}' is not defined")
            files = fm.get("files")
            if not files or not isinstance(files, list) or any("{{" in f for f in files):
                self.add(sev, doc, "S3", "files must list the likely files")
            elif pdata and str(pdata.get("max_files", "")).isdigit() and len(files) > int(pdata["max_files"]):
                self.add(sev, doc, "S3", f"{len(files)} files exceeds the profile's max_files={pdata['max_files']} — split")
            self.check_criteria(doc)
            if fm.get("kind") in ("modify", "fix"):
                sec = doc.section("Behaviour")
                body = "\n".join(doc.lines[sec.start:sec.end]) if sec else ""
                if not all(w in body for w in ("Current:", "Expected:", "Unchanged:")) or "{{" in body:
                    self.add(sev, doc, "S8", f"kind '{fm.get('kind')}' needs Behaviour with Current / Expected / Unchanged")
            if flags:
                sec = doc.section("Rollback")
                if not sec or not content_lines(doc.lines, sec.start + 1, sec.end):
                    self.add(sev, doc, "S8", "risk_flags set: Rollback section required")
            ex = fm.get("execution")
            for dep in fm.get("depends_on") or []:
                if not str(dep).startswith("WI-"):
                    continue
                d = items.get(dep)
                if not d:
                    self.add("error", doc, "S4", f"depends on unknown item {dep}")
                elif ex in ("in-progress", "delivered", "accepted") and d.fm.get("execution") != "accepted":
                    self.add("error", doc, "S4", f"execution '{ex}' but dependency {dep} is '{d.fm.get('execution')}'")
            if ex in ("in-progress", "delivered", "accepted", "rejected") and doc.status != "approved":
                self.add("error", doc, "execution", f"execution '{ex}' but status is '{doc.status}' (must be approved)")
            if ex == "accepted":
                ev = self.evidence(doc.id)
                if not ev or ev[-1].fm.get("verdict") == "pending":
                    self.add("error", doc, "execution", "accepted without a judged evidence record")
        self.check_cycles(items)

    def check_criteria(self, doc: Doc):
        sev = self.soft(doc)
        acs = [s for s in doc.sections if s.level == 3 and re.match(r"^AC-\d+\b", s.title)]
        if not 1 <= len(acs) <= 5:
            self.add(sev, doc, "S2", f"{len(acs)} acceptance criteria — need 1 to 5 (split above 5)")
        for s in acs:
            text = "\n".join(doc.lines[s.start:s.end])
            missing = [w for w in ("Given", "When", "Then") if not re.search(rf"^\s*[-*]?\s*{w}\b", text, re.M)]
            if missing:
                self.add(sev, doc, "S2", f"{s.title.split(':')[0]} missing {', '.join(missing)}", s.start)
            if not re.search(r"^\s*[-*]?\s*Verify:\s*\S", text, re.M):
                self.add(sev, doc, "S6", f"{s.title.split(':')[0]} has no 'Verify:' line", s.start)

    def check_cycles(self, items):
        graph = {k: [x for x in (v.fm.get("depends_on") or []) if str(x).startswith("WI-")] for k, v in items.items()}
        state = {}

        def visit(n, path):
            if state.get(n) == 1:
                self.add("error", items[n], "S4", "dependency cycle: " + " → ".join(path[path.index(n):] + [n]))
                return
            if state.get(n) == 2 or n not in graph:
                return
            state[n] = 1
            for m in graph[n]:
                visit(m, path + [n])
            state[n] = 2

        for n in graph:
            visit(n, [])

    # -- plan: order and coverage
    def order(self):
        """Item id -> (position, line index) from the plan's Item order table."""
        plan = self.by_file_id.get("plan")
        out = {}
        if not plan:
            return out
        for n, (i, cells) in enumerate(plan.table_rows("Item order")):
            ids = [x for x in ID_RE.findall(" ".join(cells[:2])) if x.startswith("WI-")]
            if ids:
                m = re.match(r"^\d+", cells[0])
                out.setdefault(ids[0], (int(m.group()) if m else n + 1, i))
        return out

    def not_now(self):
        """Requirements explicitly left out: a plan Coverage row saying 'not now'."""
        plan = self.by_file_id.get("plan")
        out = set()
        for _, cells in (plan.table_rows("Coverage") if plan else []):
            if re.search(r"\bnot now\b", " ".join(cells), re.I):
                out.update(r for r in ID_RE.findall(" ".join(cells)) if prefix_of(r) == "R")
        return out

    def check_plan(self):
        plan = self.by_file_id.get("plan")
        items = {d.id: d for d in self.items()}
        if not plan or not items:
            return
        sev = self.soft(plan)
        order = self.order()
        for wi, (_, i) in order.items():
            if wi not in items:
                self.add(sev, plan, "order", f"{wi} is in the item order but has no item file", i)
        for wi, d in items.items():
            if wi not in order:
                self.add(sev, plan, "order", f"{wi} is missing from the item order")
                continue
            for dep in d.fm.get("depends_on") or []:
                if dep in order and order[dep][0] >= order[wi][0]:
                    self.add(sev, plan, "order", f"{wi} must come after its dependency {dep}", order[wi][1])
        covered = self.not_now()
        for d in items.values():
            covered.update(d.fm.get("traces") or [])
        late = STEP_IDS.index(self.sfm.get("step", STEP_IDS[0])) > STEP_IDS.index("2-plan") if self.sfm.get("step") in STEP_IDS else False
        for id_, (doc, i, _) in self.defs.items():
            if prefix_of(id_) == "R" and id_ not in covered:
                self.add("error" if (plan.strict or late) else "warning", doc, "coverage",
                         f"{id_} has no item and no 'not now' row in the plan's Coverage", i)

    # -- logs
    def check_logs(self):
        for d, i, row in self.log_dicts("challenges.md"):
            oid = row.get("id", "")
            if not oid or oid.startswith("{{"):
                continue
            st, sev = row.get("status", "").lower(), row.get("severity", "").lower()
            cat = row.get("category", "").lower().replace("owner's ", "")
            if st not in CHALLENGE_STATUSES:
                self.add("error", d, "log", f"objection status '{row.get('status', '')}' must be one of {CHALLENGE_STATUSES}", i)
            elif st == "noted" and not row.get("owner's", "").strip():
                self.add("error", d, "log", "a noted objection records the owner's words", i)
            if "category" in row and cat not in CATEGORIES:
                self.add("error", d, "category", f"objection category '{row['category']}' must be one of {CATEGORIES}", i)
            elif cat in SERIOUS and sev != "high":
                self.add("error", d, "category", f"a '{cat}' objection is always high, not '{sev}'", i)
            if sev == "high" and (st == "logged" or row.get("shown", "").lower() == "no"):
                self.add("error", d, "hidden-high", "a high objection is always shown to the owner, never only logged", i)
        self.check_coverage()
        for d, i, cells in self.log_rows("assumptions.md"):
            if len(cells) >= 6 and cells[0] and not cells[0].startswith("{{"):
                if cells[-1].lower() not in ASSUMPTION_STATUSES:
                    self.add("warning", d, "log", f"assumption status '{cells[-1]}' must be one of {ASSUMPTION_STATUSES}", i)
                if len(cells) >= 7 and cells[-2].lower() not in ("high", "medium", "low"):
                    self.add("warning", d, "log", f"harm if wrong '{cells[-2]}' must be high, medium or low", i)

    def coverage_problems(self, step):
        """Missing or malformed coverage rows of one step (interaction.md §5.5)."""
        rows = {}
        for _, i, row in self.log_dicts("challenges.md"):
            if "line" in row and "result" in row and row.get("step") == step:
                m = COVERAGE_KEY_RE.match(row["line"].strip())
                if m:
                    rows[m.group(1)] = (row["result"].strip(), i)
        out = []
        missing = [k for k in coverage_keys(self.types) if k not in rows]
        if missing:
            out.append((None, f"{step}: no coverage row for {', '.join(missing)}"))
        for k, (res, i) in rows.items():
            if not COVERAGE_RESULT_RE.match(res):
                out.append((i, f"{step} {k}: result must be 'finding', 'covered by <ID>' or 'not relevant — <reason>', not '{res}'"))
        return out

    def coverage_needed(self, step):
        """A step needs coverage once its challenge ran (it has objections) or it is complete."""
        if any(r.get("step") == step and r.get("id") for _, _, r in self.log_dicts("challenges.md")):
            return True
        cur = self.sfm.get("step")
        return cur in STEP_IDS and STEP_IDS.index(cur) > STEP_IDS.index(step)

    def check_coverage(self):
        d = self.doc_at("challenges.md")
        if not d:
            return
        for step in COVERAGE_STEPS:
            if self.coverage_needed(step):
                for i, msg in self.coverage_problems(step):
                    self.add("error", d, "coverage", msg, i)

    def unverified(self):
        """(id, fact, check-before) rows of assumptions.md still unverified."""
        d = self.doc_at("assumptions.md")
        out = []
        for i, cells in (d.table_rows("Unverified outside facts") if d else []):
            if len(cells) >= 6 and cells[-1].lower() == "unverified":
                out.append((cells[0], cells[2], cells[4]))
        return out

    def open_changes(self):
        return [d for d in self.docs if d.type == "change" and d.status == "draft"]

    # -- steps
    def check_steps(self):
        if not self.state or self.sfm.get("step") not in STEP_IDS:
            return
        cur = STEP_IDS.index(self.sfm["step"])
        done = self.sfm.get("step_status") == "done"
        reopened = {t for r in self.rows if r[2] == "reopened" for t in APPROVAL_TOKEN_RE.findall(r[3])}
        for s in STEPS["steps"][: cur + (1 if done else 0)]:
            for rel in s["required"].get(self.stage, []):
                d = self.doc_at(rel)
                if not d:
                    self.add("error", self.root / rel, "step", f"step {s['id']} is complete but this file is missing")
                elif d.status not in ("approved", "superseded"):
                    if any(d.id == t[0] for t in reopened) and self.open_changes():
                        self.add("warning", d, "reopened", "reopened by a change — approve it again with that change")
                    elif s["id"] != self.sfm["step"]:
                        self.add("error", d, "step", f"step {s['id']} is complete but status is '{d.status}'")
        for log in STEPS["logs"]:
            if not self.doc_at(log):
                self.add("error", self.root / log, "log", "log file missing — render it with lab_check.py render")

    def run(self):
        if not self.load():
            return self
        self.check_state()
        for d in self.docs:
            self.check_doc(d)
        self.index_definitions()
        self.check_refs()
        self.check_links()
        self.check_items()
        self.check_plan()
        self.check_logs()
        self.check_steps()
        return self

    def errors(self, rel=None):
        return [f for f in self.findings if f.severity == "error" and (rel is None or f.where.split(":")[0] == rel)]


# --------------------------------------------------------------------------- helpers

FM_LINE_RE = re.compile(r"^([A-Za-z_][\w-]*):(.*)$")


def set_front_matter(path: Path, updates: dict) -> None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: no front-matter")
    end = text.find("\n---", 3)
    lines, done = text[4:end].split("\n"), set()
    for i, line in enumerate(lines):
        m = FM_LINE_RE.match(line)
        if m and m.group(1) in updates:
            lines[i] = f"{m.group(1)}: {updates[m.group(1)]}"
            done.add(m.group(1))
    lines += [f"{k}: {v}" for k, v in updates.items() if k not in done]
    path.write_text("---\n" + "\n".join(lines) + text[end:], encoding="utf-8")


def find_by_id(root: Path, fid: str) -> Path | None:
    for p in root.rglob("*.md"):
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        if fm and fm.get("id") == fid:
            return p
    return None


def log_words(words: str) -> str:
    w = " ".join(words.strip().strip('"').split())
    return w.replace("\\|", "|").replace("|", "\\|")


def append_row(state: Path, step, decision, tokens, words, updates=None):
    row = f"| {step} | {today()} | {decision} | {', '.join(tokens) or '—'} | \"{log_words(words)}\" |"
    state.write_text(state.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
    set_front_matter(state, {"last_updated": today(), **(updates or {})})
    return row


def refuse(problems):
    print("refused:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
    return 1


def need_words(args):
    return (args.words or "").strip() or None


def git_head(cwd: Path):
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=cwd, capture_output=True, text=True)
        return out.stdout.strip() or None
    except OSError:
        return None


def report_errors(root):
    lab = Lab(root).run()
    errs = lab.errors()
    for f in errs:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    return errs


# --------------------------------------------------------------------------- commands

def cmd_check(args):
    lab = Lab(Path(args.root)).run()
    errors = lab.errors()
    warnings = [f for f in lab.findings if f.severity == "warning"]
    if args.json:
        print(json.dumps({"errors": len(errors), "warnings": len(warnings),
                          "findings": [f.__dict__ for f in lab.findings]}, indent=2))
    else:
        for f in errors + ([] if args.quiet else warnings):
            print(f"{f.severity.upper():7} {f.where}  [{f.code}] {f.message}")
        print(f"\nlab_check: {len(errors)} error(s), {len(warnings)} warning(s), {len(lab.docs)} file(s)")
    return 1 if errors else 0


def prune_depends_on(text: str, dst: Path) -> str:
    """Rendering into a lab: keep only depends_on ids that exist there."""
    lab = next((d for d in [dst.resolve().parent, *dst.resolve().parents] if (d / "state.md").exists()), None)
    fm, _, _ = split_front_matter(text)
    deps = (fm or {}).get("depends_on")
    if lab is None or not isinstance(deps, list) or not deps:
        return text
    known = set()
    for p in lab.rglob("*.md"):
        f, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        if f and f.get("id"):
            known.add(str(f["id"]))
    keep = [d for d in deps if ID_RE.fullmatch(d) or d in known]
    if keep == deps:
        return text
    return re.sub(r"(?m)^depends_on:.*$", "depends_on: [" + ", ".join(keep) + "]", text, count=1)


def cmd_render(args):
    tp = template_path(args.template)
    if not tp.exists():
        print(f"template not found: {args.template}", file=sys.stderr)
        return 1
    types = [t for t in (args.types or "").split(",") if t]
    unknown = [t for t in types if t not in known_types()]
    if not types or unknown or len(types) > 2:
        print(f"--types takes one or two of {known_types()}" + (f"; unknown: {unknown}" if unknown else ""), file=sys.stderr)
        return 1
    if args.stage not in STAGES:
        print(f"--stage must be one of {STAGES}", file=sys.stderr)
        return 1
    out = render_text(tp.read_text(encoding="utf-8"), types, args.stage)
    out = out.replace("{{YYYY-MM-DD}}", today()).replace("{{lab_version}}", lab_version())
    if tp.name == "state.md":
        out = out.replace("types: [{{type}}]", f"types: [{', '.join(types)}]").replace("stage: {{new|ongoing}}", f"stage: {args.stage}")
    if not args.out:
        sys.stdout.write(out)
        return 0
    dst = Path(args.out)
    out = prune_depends_on(out, dst)
    if dst.exists() and not args.force:
        print(f"refusing to overwrite {dst} (use --force)", file=sys.stderr)
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    print(f"wrote {dst}")
    return 0


def item_rows(lab: Lab):
    items = {d.id: d for d in lab.items()}
    order = lab.order()
    unver = lab.unverified()
    changes = lab.open_changes()
    rows = []
    for id_, d in sorted(items.items(), key=lambda kv: (order.get(kv[0], (10 ** 6, 0))[0], kv[0])):
        title = next((s.title for s in d.sections if s.level == 1), "").split(":", 1)[-1].strip()
        blocked = []
        if d.status != "approved":
            blocked.append(f"status is {d.status} (approve it in /lab:plan or /lab:change)")
        deps = [x for x in (d.fm.get("depends_on") or []) if str(x).startswith("WI-")]
        for x in deps:
            ex = items[x].fm.get("execution") if x in items else "missing"
            if ex != "accepted":
                blocked.append(f"waits for {x} ({ex})")
        for ch in changes:
            if id_ in "\n".join(ch.lines):
                blocked.append(f"an open change ({ch.id}) touches it — finish /lab:change first")
        for aid, fact, before in unver:
            if id_ in before or (title and title.lower() in before.lower()):
                blocked.append(f"unverified fact {aid} must be checked first: {fact}")
        for f in lab.errors(d.rel):
            blocked.append(f"lab_check [{f.code}] {f.message}")
        ex = d.fm.get("execution")
        rows.append({"id": id_, "title": title, "status": d.status, "execution": ex, "path": d.rel,
                     "blocked": blocked, "startable": ex in ("todo", "rejected") and not blocked,
                     "risk_flags": d.fm.get("risk_flags") or [], "hours": d.fm.get("hours")})
    return rows


def cmd_items(args):
    lab = Lab(Path(args.root)).run()
    rows = item_rows(lab)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    print("| Item | Status | Execution | Startable | Blocked by | Title |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['id']} | {r['status']} | {r['execution']} | {'yes' if r['startable'] else 'no'} "
              f"| {'; '.join(r['blocked']) or '-'} | {r['title']} |")
    return 0


def cmd_impact(args):
    lab = Lab(Path(args.root)).run()
    targets = set(args.ids)
    frontier, impacted = set(targets), {}
    while frontier:
        nxt = set()
        for id_, (doc, i, scope) in lab.defs.items():
            if id_ in impacted or id_ in targets:
                continue
            refs = set(ID_RE.findall(scope))
            if doc.type == "item" and i == 0:
                refs |= set(doc.fm.get("traces") or []) | set(doc.fm.get("depends_on") or [])
            hit = refs & frontier
            if hit:
                impacted[id_] = (doc.rel, sorted(hit))
                nxt.add(id_)
        frontier = nxt
    allids = targets | set(impacted)
    mentions = [(f"{d.rel}:{d.lineno(i)}", sorted(set(ID_RE.findall(line)) & allids))
                for d in lab.docs for i, line in enumerate(d.lines) if set(ID_RE.findall(line)) & allids]
    if args.json:
        print(json.dumps({"impacted": {k: {"file": v[0], "via": v[1]} for k, v in impacted.items()},
                          "mentions": [{"where": w, "ids": ids} for w, ids in mentions]}, indent=2))
        return 0
    print("Impacted definitions (transitive):")
    for k, (f, via) in sorted(impacted.items()):
        print(f"  {k:10} {f}  via {', '.join(via)}")
    print("Mentions:")
    for w, ids in mentions:
        print(f"  {w}  {', '.join(ids)}")
    return 0


def cmd_next_id(args):
    root = Path(args.root)
    corpus = "\n".join(p.name + "\n" + p.read_text(encoding="utf-8") for p in root.rglob("*.md")) if root.is_dir() else ""
    for raw in args.prefix:
        pre = raw.upper().rstrip("-")
        if pre not in PREFIX_WIDTH:
            print(f"unknown prefix {pre}; known: {sorted(PREFIX_WIDTH)}", file=sys.stderr)
            return 1
        w = PREFIX_WIDTH[pre]
        pat = re.compile(rf"(?<![\w-]){re.escape(pre)}-(\d{{{w}}}|\d+)(?![\w-])" if w else rf"(?<![\w-]){re.escape(pre)}-(\d+)(?![\w-])")
        best = max((int(m.group(1)) for m in pat.finditer(corpus)), default=0)
        print(f"{pre}-{best + 1:0{w}d}" if w else f"{pre}-{best + 1}")
    return 0


def cmd_set(args):
    path = Path(args.file)
    if not path.exists():
        print(f"not found: {path}", file=sys.stderr)
        return 1
    cur, _, _ = split_front_matter(path.read_text(encoding="utf-8"))
    cur = cur or {}
    updates = {}
    for kv in args.pairs:
        k, sep, v = kv.partition("=")
        if not sep:
            return refuse([f"expected key=value, got {kv!r}"])
        if k == "status" and v == "approved":
            return refuse(["status=approved is set only by `approve`, with the owner's words"])
        if k == "status" and v not in STATUSES:
            return refuse([f"status must be one of {STATUSES}"])
        if k in ("status", "version") and cur.get("status") == "approved" and not args.cr:
            return refuse([f"{path} is approved — reopen it under a change (`reopen --cr CR-nnn`), "
                           "or pass --cr CR-nnn to supersede it"])
        if k == "execution" and v in ("in-progress", "accepted", "rejected"):
            return refuse([f"execution={v} is set by `start-item` / `accept-item`"])
        if k == "types":
            vals = parse_scalar(v)
            if not isinstance(vals, list) or not vals or any(t not in known_types() for t in vals):
                return refuse([f"types takes [a] or [a, b] from {known_types()}"])
        if k == "stage" and v not in STAGES:
            return refuse([f"stage must be one of {STAGES}"])
        if k == "step" and v not in STEP_IDS:
            return refuse([f"step must be one of {STEP_IDS}"])
        updates[k] = v
    if "last_updated" in cur and "last_updated" not in updates:
        updates["last_updated"] = today()
    set_front_matter(path, updates)
    print(f"updated {path}: {', '.join(f'{k}={v}' for k, v in updates.items())}")
    return 0


def cmd_approve(args):
    root = Path(args.root)
    state = root / "state.md"
    step = APPROVE_STEPS.get(args.step)
    if not step:
        return refuse([f"step must be one of {sorted(set(APPROVE_STEPS))}"])
    if args.decision not in DECISIONS:
        return refuse([f"decision must be one of {DECISIONS}"])
    words = need_words(args)
    if not words:
        return refuse(["--words must quote the owner's reply"])
    lab = Lab(root).run()
    if not lab.state:
        return refuse(["no state.md — run /lab"])
    cur = lab.sfm.get("step")
    expected = {"1-shape": ("1-shape",), "2-plan": ("2-plan",), "4-ship": ("3-build", "4-ship")}.get(step)
    if expected and cur not in expected:
        return refuse([f"the lab is at step {cur}; {step} cannot be approved now"])
    fids = [a for a in (args.files or "").split(",") if a]
    if args.decision == "approved" and not fids:
        return refuse(["--files must list the files the owner approves"])
    problems, plan, tokens = [], [], []
    for fid in fids:
        doc = lab.by_file_id.get(fid)
        if not doc:
            problems.append(f"{fid}: no file with this id")
            continue
        ver = str(doc.fm.get("version", "0.1"))
        if args.decision == "approved":
            if doc.status != "draft":
                problems.append(f"{fid}: status is {doc.status}, must be draft")
            if any("{{" in l for l in doc.lines):
                problems.append(f"{fid}: placeholders left")
            for f in lab.errors(doc.rel):
                problems.append(f"{fid}: lab_check [{f.code}] {f.message}")
            major = int(ver.split(".")[0]) if VERSION_RE.match(ver) else 0
            plan.append((doc, "1.0" if major < 1 else f"{major}.0"))
        else:
            tokens.append(f"{fid}@{ver}")
    if args.decision == "approved" and step in COVERAGE_STEPS:
        problems += [f"challenges.md coverage: {msg}" for _, msg in lab.coverage_problems(step)]
    if problems:
        return refuse(problems)
    # Refuse when the approval itself would create lab_check errors (a draft's soft findings
    # become errors once it is approved): apply it, compare, and restore the files exactly if so.
    before = error_keys(lab, root)
    touched = [d.path for d, _ in plan] + [state]
    saved = {path: path.read_bytes() for path in touched}
    row = apply_approval(root, step, args, words, [(d.path, nv) for d, nv in plan], tokens)
    created = [f for f in Lab(root).run().errors() if error_key(f, root) not in before]
    if created:
        for path, data in saved.items():
            path.write_bytes(data)
        return refuse([f"approving would create lab_check [{f.code}] {f.where}: {f.message}" for f in created]
                      + ["nothing was approved; fix these in the draft files, then approve again"])
    errs = report_errors(root)
    print(f"recorded {row}\nlab_check {len(errs)} error(s)")
    return 1 if errs else 0


def error_key(f, root):
    return (f.code, f.message, f.where.replace(str(root) + "/", "").split(":")[0])


def error_keys(lab, root):
    return {error_key(f, root) for f in lab.errors()}


def apply_approval(root, step, args, words, plan, tokens):
    """Write the approval: statuses and versions, the state row and the next step. Returns the row."""
    for path, nv in plan:
        set_front_matter(path, {"status": "approved", "version": nv, "last_updated": today()})
        d = load_doc(path)
        tokens.append(f"{d.id}@{nv}#{fingerprint(d)}")
    upd = {}
    if args.decision == "approved" and step != "change":
        nxt = {"1-shape": "2-plan", "2-plan": "3-build", "4-ship": "4-ship"}[step]
        upd = {"step": nxt, "step_status": "done" if step == "4-ship" else "in-progress"}
    elif args.decision == "stopped":
        upd = {"step_status": "done"}
    if args.next:
        upd["next_action"] = '"' + args.next.replace('"', "'") + '"'
    return append_row(root / "state.md", step, args.decision, tokens, words, upd)


def cmd_start_item(args):
    root = Path(args.root)
    lab = Lab(root).run()
    rows = item_rows(lab)
    if not rows:
        print("NOT STARTED: no items — run /lab:plan")
        return 1
    running = [r for r in rows if r["execution"] == "in-progress"]
    if running and (not args.item or args.item == running[0]["id"]):
        r = running[0]
        print(f"STARTED {r['id']} {r['path']}\nresumed")
        return 0
    if running:
        print(f"NOT STARTED: {running[0]['id']} is in progress — finish it first (one item at a time)")
        return 1
    if args.item:
        r = next((x for x in rows if x["id"] == args.item), None)
        if not r:
            print(f"NOT STARTED: no item {args.item}")
            return 1
    else:
        if all(x["execution"] == "accepted" for x in rows):
            print("NOT STARTED: every item is accepted — ship with /lab:build ship")
            return 1
        r = next((x for x in rows if x["startable"]), None)
        if not r:
            todo = [x for x in rows if x["execution"] not in ("accepted",)]
            print("NOT STARTED: nothing is startable\n" + "\n".join(
                f"- {x['id']}: {'; '.join(x['blocked']) or x['execution']}" for x in todo))
            return 1
    if r["execution"] not in ("todo", "rejected") or r["blocked"]:
        print(f"NOT STARTED: {r['id']}\n" + "\n".join(f"- {b}" for b in (r["blocked"] or [f"execution is {r['execution']}"])))
        return 1
    p = Path(r["path"])
    fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
    upd = {"execution": "in-progress", "last_updated": today()}
    head = git_head(root.resolve().parent.parent)
    if head and not (fm.get("execution") == "rejected" and fm.get("base_commit")):
        upd["base_commit"] = head  # rework keeps the first base, so the diff covers every attempt
    set_front_matter(p, upd)
    print(f"STARTED {r['id']} {r['path']}\n{r['title']} · risk flags: {', '.join(r['risk_flags']) or 'none'}"
          + (f" · base {upd['base_commit']}" if "base_commit" in upd else ""))
    return 0


def cmd_accept_item(args):
    root = Path(args.root)
    words = need_words(args)
    if not words:
        return refuse(["--words must quote the owner's reply"])
    if args.decision not in ("accepted", "rejected"):
        return refuse(["--decision is accepted or rejected"])
    lab = Lab(root).run()
    doc = lab.by_file_id.get(args.item)
    if not doc or doc.type != "item":
        return refuse([f"no item {args.item}"])
    problems = []
    if doc.fm.get("execution") != "delivered":
        problems.append(f"execution is {doc.fm.get('execution')}, must be delivered")
    ev = lab.evidence(args.item)
    if not ev:
        problems.append("no evidence record (evidence/<WI>-<n>.md) — /lab:build writes it")
    elif ev[-1].fm.get("verdict") == "pending":
        problems.append("the latest evidence record has no verdict yet — run the acceptance check")
    elif args.decision == "accepted" and ev[-1].fm.get("verdict") == "rejected" and not args.with_gaps:
        problems.append("the acceptance check rejected it; accept only with --with-gaps after the owner noted every blocking finding")
    if problems:
        return refuse(problems)
    set_front_matter(doc.path, {"execution": args.decision, "last_updated": today()})
    decision = "accepted" if args.decision == "accepted" else "rejected-item"
    note = " (with noted gaps)" if args.with_gaps else ""
    row = append_row(root / "state.md", "3-build", decision, [f"{args.item}@{doc.fm.get('version')}"], words + note)
    print(f"recorded {row}")
    return 0


def cmd_reopen(args):
    root = Path(args.root)
    words = need_words(args)
    if not words:
        return refuse(["--words must quote the owner's reply"])
    if not find_by_id(root, args.cr):
        return refuse([f"change {args.cr} not found — write it first (render change)"])
    plan, problems = [], []
    for fid in [a for a in args.files.split(",") if a]:
        p = find_by_id(root, fid)
        if not p:
            problems.append(f"{fid}: no file with this id")
            continue
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        ver = str(fm.get("version", ""))
        if fm.get("status") != "approved" or not VERSION_RE.match(ver):
            problems.append(f"{fid}: status {fm.get('status')} — only approved files are reopened")
            continue
        if fm.get("type") == "item" and fm.get("execution") not in ("todo", "rejected"):
            problems.append(f"{fid}: execution {fm.get('execution')} — built work is not reopened; plan the rework as a new item")
            continue
        plan.append((fid, p, f"{int(ver.split('.')[0]) + 1}.0"))
    if problems:
        return refuse(problems)
    for fid, p, nv in plan:
        set_front_matter(p, {"status": "draft", "version": nv, "last_updated": today()})
    row = append_row(root / "state.md", args.cr, "reopened", [f"{fid}@{nv}" for fid, _, nv in plan], words)
    print(f"recorded {row}")
    return 0


def cmd_team(args):
    """Builders are prepared by Plan in docs/lab/builders/ and installed by /lab:build into .claude/agents/."""
    root = Path(args.root)
    project = root.resolve().parent.parent
    fm, _, _ = split_front_matter((root / "state.md").read_text(encoding="utf-8")) if (root / "state.md").exists() else (None, "", 0)
    if not fm:
        print("ERROR state.md missing")
        return 1
    slug = fm.get("project", "")
    problems, agents = [], {}
    roles = {r for t in (fm.get("types") or []) for r in (Lab(root).profiles.get(t, {}).get("builder_roles") or [])}
    for a in sorted((root / "builders").glob(f"{slug}-*.md")):
        text = a.read_text(encoding="utf-8")
        afm, _, _ = split_front_matter(text)
        rel = os.path.relpath(a)
        if not afm:
            problems.append(f"{rel}: missing front-matter")
            continue
        agents[afm.get("name")] = a
        if afm.get("name") != a.stem:
            problems.append(f"{rel}: name '{afm.get('name')}' must equal the file name")
        for k in ("description", "tools"):
            if not afm.get(k):
                problems.append(f"{rel}: missing '{k}'")
        tools = afm.get("tools") or ""
        tools = tools if isinstance(tools, list) else [t.strip() for t in str(tools).split(",")]
        if any(t.split("(")[0].strip() in ("Agent", "Task") for t in tools):
            problems.append(f"{rel}: builder agents must not have the Agent tool")
        if "{{" in text:
            problems.append(f"{rel}: placeholders left")
        if "<!-- keep -->" not in text or "<!-- /keep -->" not in text:
            problems.append(f"{rel}: keep block missing")
        if str(afm.get("name", "")).removeprefix(f"{slug}-") not in roles:
            problems.append(f"{afm.get('name')}: role is not one of the types' builder_roles {sorted(roles)}")
        if args.installed:
            inst = project / ".claude" / "agents" / a.name
            if not inst.exists():
                problems.append(f".claude/agents/{a.name}: not installed — /lab:build installs it")
            elif inst.read_text(encoding="utf-8") != text:
                problems.append(f".claude/agents/{a.name}: differs from docs/lab/builders/{a.name} — reinstall it")
    if not agents:
        problems.append(f"docs/lab/builders/{slug}-*.md: no builder agent prepared")
    cm = project / "CLAUDE.md"
    if not cm.exists() or "<!-- lab:begin -->" not in cm.read_text(encoding="utf-8"):
        problems.append("CLAUDE.md: lab block (<!-- lab:begin --> … <!-- lab:end -->) missing")
    for x in problems:
        print(f"ERROR {x}")
    print(f"team: {len(agents)} builder(s) [{', '.join(sorted(agents))}]{' installed' if args.installed and not problems else ''}, {len(problems)} error(s)")
    return 1 if problems else 0


def cmd_release_check(args):
    root = Path(args.root)
    lab = Lab(root).run()
    items = {d.id: d for d in lab.items()}
    scope = [x for x in args.items.split(",") if x] if args.items else sorted(items)
    problems = []
    print("| Item | Execution | Evidence verdict |\n|---|---|---|")
    for wi in scope:
        d = items.get(wi)
        if not d:
            problems.append(f"{wi}: no such (live) item")
            continue
        ev = lab.evidence(wi)
        verdict = ev[-1].fm.get("verdict") if ev else "-"
        print(f"| {wi} | {d.fm.get('execution')} | {verdict} |")
        if d.fm.get("execution") != "accepted":
            problems.append(f"{wi}: execution is {d.fm.get('execution')}, must be accepted")
    if not args.items:
        accepted = set().union(*[set(items[w].fm.get("traces") or []) for w in scope
                                 if w in items and items[w].fm.get("execution") == "accepted"] or [set()])
        not_now = lab.not_now()
        for id_ in sorted(k for k in lab.defs if prefix_of(k) == "R"):
            if id_ not in accepted and id_ not in not_now:
                problems.append(f"{id_}: no accepted item delivers it and the plan does not list it as not now")
    untriaged = 0
    for _, _, cells in lab.log_rows("deferred.md"):
        if len(cells) >= 5 and cells[0] and not cells[0].startswith("{{") and cells[-1].lower() in ("", "untriaged", "-", "—"):
            untriaged += 1
    if untriaged:
        problems.append(f"deferred.md: {untriaged} untriaged finding(s) — give each a triage")
    for aid, fact, _ in lab.unverified():
        problems.append(f"{aid}: outside fact still unverified — {fact}")
    if lab.errors():
        problems.append(f"lab_check: {len(lab.errors())} error(s) — run check")
    for x in problems:
        print(f"- {x}")
    print(("NOT READY" if problems else "READY") + f" — {len(scope)} item(s) in scope")
    return 1 if problems else 0


def cmd_summary(args):
    root = Path(args.root)
    state = root / "state.md"
    if not state.exists():
        print("NO_LAB: docs/lab/state.md not found — run /lab")
        return 0
    fm, body, _ = split_front_matter(state.read_text(encoding="utf-8"))
    print("## State")
    for k, v in (fm or {}).items():
        print(f"{k}: {', '.join(v) if isinstance(v, list) else v}")
    step = next((s for s in STEPS["steps"] if s["id"] == (fm or {}).get("step")), None)
    if step:
        print(f"header: Step {step['number']} of {len(STEPS['steps'])} · {step['name']}")
    rows = [l for l in body.splitlines() if l.startswith("| ") and not TABLE_SEP_RE.match(l) and not l.startswith("| Step")]
    print("\n## Last approvals")
    print("\n".join(rows[-3:]) if rows else "(none)")
    lab = Lab(root).run()
    errors, warnings = lab.errors(), [f for f in lab.findings if f.severity == "warning"]
    print(f"\n## Integrity: {len(errors)} error(s), {len(warnings)} warning(s)")
    for f in errors[:20]:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    if len(errors) > 20:
        print(f"... {len(errors) - 20} more")
    for f in warnings[:10]:
        print(f"WARNING {f.where} [{f.code}] {f.message}")
    open_obj = [r for _, _, r in lab.log_dicts("challenges.md") if r.get("status", "").lower() == "open"]
    print(f"\n## Open objections: {len(open_obj)}")
    for r in open_obj[:5]:
        tag = ", ".join(x for x in (r.get("step"), r.get("severity"), r.get("category")) if x)
        print(f"- {r.get('id')} ({tag}): {r.get('objection', '')[:100]}")
    unver = lab.unverified()
    print(f"\n## Unverified outside facts: {len(unver)}")
    for aid, fact, before in unver:
        print(f"- {aid}: {fact[:80]} — check before {before}")
    changes = lab.open_changes()
    if changes:
        print("\n## Open changes\n" + "\n".join(f"- {c.id} {c.rel}" for c in changes))
    if lab.items():
        print("\n## Items")
        cmd_items(argparse.Namespace(root=args.root, json=False))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lab_check.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def p(name, help_, root=True):
        sp = sub.add_parser(name, help=help_)
        if root:
            sp.add_argument("--root", default="docs/lab")
        return sp

    c = p("check", "validate docs/lab")
    c.add_argument("--json", action="store_true")
    c.add_argument("--quiet", action="store_true", help="errors only")
    r = p("render", "instantiate a template", root=False)
    r.add_argument("template")
    r.add_argument("--types", required=True, help="one or two project types, comma-separated")
    r.add_argument("--stage", required=True, help="new | ongoing")
    r.add_argument("--out")
    r.add_argument("--force", action="store_true")
    i = p("items", "list items and what blocks them")
    i.add_argument("--json", action="store_true")
    m = p("impact", "transitive impact of IDs")
    m.add_argument("ids", nargs="+")
    m.add_argument("--json", action="store_true")
    n = p("next-id", "next free ID for one or more prefixes")
    n.add_argument("prefix", nargs="+")
    p("summary", "state, integrity, open points and items (exit 0)")
    st = p("set", "set front-matter keys in a file", root=False)
    st.add_argument("file")
    st.add_argument("pairs", nargs="+", metavar="key=value")
    st.add_argument("--cr", help="change authorising a status/version change on an approved file")
    ap_ = p("approve", "record the owner's reply that closes a step or a change")
    ap_.add_argument("step", help="shape | plan | ship | change (or 1-shape, 2-plan, 4-ship)")
    ap_.add_argument("--files", "--artifacts", dest="files", default="", help="comma-separated file ids")
    ap_.add_argument("--decision", default="approved", help="approved | rejected | stopped | changed")
    ap_.add_argument("--words", required=True, help="the owner's reply, verbatim")
    ap_.add_argument("--next", "--next-action", dest="next", help="next action: '<command> — <reason>'")
    si = p("start-item", "pick or resume an item, check it, start it")
    si.add_argument("item", nargs="?")
    ac = p("accept-item", "record the owner's decision on a delivered item")
    ac.add_argument("item")
    ac.add_argument("--decision", required=True, help="accepted | rejected")
    ac.add_argument("--words", required=True)
    ac.add_argument("--with-gaps", action="store_true", help="owner noted every blocking finding of a rejected check")
    rl = p("release-check", "is the release scope accepted, covered, triaged and verified?")
    rl.add_argument("--items", default="")
    tm = p("team", "validate the builder agents prepared in docs/lab/builders/")
    tm.add_argument("--installed", action="store_true", help="also check the copies in .claude/agents/ are identical")
    ro = p("reopen", "reopen approved files under a change (MAJOR bump, draft)")
    ro.add_argument("--cr", required=True)
    ro.add_argument("--files", "--artifacts", dest="files", required=True)
    ro.add_argument("--words", required=True)
    args = ap.parse_args(argv)
    try:
        return {"check": cmd_check, "render": cmd_render, "items": cmd_items, "impact": cmd_impact,
                "next-id": cmd_next_id, "summary": cmd_summary, "set": cmd_set, "approve": cmd_approve,
                "start-item": cmd_start_item, "accept-item": cmd_accept_item, "reopen": cmd_reopen,
                "team": cmd_team, "release-check": cmd_release_check}[args.cmd](args)
    except Exception as exc:  # noqa: BLE001
        print(f"lab_check internal error: {exc!r}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
