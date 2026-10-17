#!/usr/bin/env python3
"""AI LAB integrity checker and template renderer (Python 3, stdlib only).

Subcommands:
  check    Validate docs/lab against rules/artifact-contract.md, status-rules.md, sizing.md.
  render   Instantiate a template for a tier and profiles (strips non-applicable blocks).
  items    List work items with readiness-to-start information.
  impact   List everything that depends on, traces to, or mentions the given IDs.
  next-id  Print the next free ID for a prefix (WI, ADR, CR, R, NFR, ...).
  summary  State, last gates, integrity errors and work items in one report (always exits 0).
  set        Set front-matter keys in one file (never status=approved).
  open-gate  Move a phase's artifacts to in-review and the state to awaiting-gate (refuses markers/placeholders).
  gate       Record the owner's gate decision atomically: statuses, versions, gate-log row, phase, next action.
  approve-items  Approve ready work items outside a phase gate (one gate-log row; risk-flagged items alone).
  basis      Print the id@version of every lab artifact a work item relies on (stored in readiness records).
  jit        Just-in-time check before starting an item: approved, readiness current, dependencies accepted.
  start-item Run the JIT check and, if READY, set execution in-progress and record the base commit.
  accept-item  Record the owner's acceptance decision on a delivered item (needs evidence + acceptance record).
  reopen     Change request: reopen approved artifacts (MAJOR version bump, back to draft), logged.
  team       Validate the generated execution team: agents, deliver skill, CLAUDE.md block.
  release-check  Is a release scope (all items, a milestone, or a list) accepted, covered and triaged?

Exit codes: 0 ok, 1 errors found (check) or bad input, 2 internal error.
"""
from __future__ import annotations

import argparse
import hashlib
import datetime as _dt
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN_ROOT / "templates"
PROFILES_DIR = PLUGIN_ROOT / "profiles"
TIERS_FILE = PLUGIN_ROOT / "rules" / "tiers.json"

TIERS = ("lite", "standard", "full")
STATUSES = ("draft", "in-review", "approved", "superseded")
EXECUTION = ("todo", "in-progress", "delivered", "accepted", "rejected")
RISK_FLAGS = ("irreversible", "intent-gap", "wide-footprint", "personal-data", "money", "external-party")
KINDS = ("new", "modify", "fix")
SIZES = ("S", "M")
RECORD_TYPES = ("review", "evidence")
NON_LIFECYCLE = ("state", "log") + RECORD_TYPES
LIFECYCLE_TYPES = (
    "intake", "onboarding", "discovery", "challenge", "brief", "nfr", "risks", "design", "ux",
    "threat-model", "adr", "quality", "backlog", "work-item", "conventions", "change-request",
    "release", "retro",
)
GATE_APPROVALS = ("approved", "approved-with-changes", "go-with-conditions")
GATE_DECISIONS = GATE_APPROVALS + ("rejected", "skipped", "no-go", "tier-change")
LOG_DECISIONS = GATE_DECISIONS + ("accepted", "reopened")  # accept-item and reopen rows

PREFIX_WIDTH = {"G": 2, "M": 2, "C": 2, "R": 3, "NFR": 3, "A": 3, "Q": 3, "KC": 2, "RISK": 3,
                "T": 3, "EP": 2, "MS": 2, "WI": 3, "ADR": 4, "CR": 3}
ID_RE = re.compile(r"\b(" + "|".join(
    rf"{p}-\d{{{w}}}" for p, w in sorted(PREFIX_WIDTH.items(), key=lambda kv: -len(kv[0]))
) + r")\b")
FILE_LEVEL_PREFIXES = ("WI", "ADR", "CR")
# Where an inline ID may be *defined* (artifact types). "*" = any lifecycle artifact.
DEFINED_IN = {
    "G": {"brief"}, "M": {"brief"}, "R": {"brief"}, "C": {"brief"}, "NFR": {"nfr", "brief"},
    "A": {"*"}, "Q": {"*"}, "KC": {"challenge", "discovery"}, "RISK": {"risks", "brief", "design", "backlog"},
    "T": {"threat-model"}, "EP": {"backlog"}, "MS": {"backlog"},
}
SHARED_PREFIXES = ("A", "Q")
# A definition's row/section must reference at least one ID with one of these prefixes.
TRACE_RULES = {"M": ("G",), "R": ("G",), "NFR": ("G", "C"), "T": ("NFR", "ADR", "RISK"), "EP": ("R", "NFR"),
               "MS": ("G", "M")}
READY_VERDICTS = ("PASS", "CONCERNS")
WI_REQUIRED_KEYS = ("profile", "epic", "traces", "kind", "execution", "risk_flags", "files", "size")

TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CLARIFY_RE = re.compile(r"\[NEEDS CLARIFICATION")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"^\d+\.\d+$")
APPROVAL_TOKEN_RE = re.compile(r"([A-Za-z0-9_.-]+)@(\d+\.\d+)")
APPROVAL_HASH_RE = re.compile(r"([A-Za-z0-9_.-]+@\d+\.\d+)#([0-9a-f]{8})")


def prefix_of(id_: str) -> str:
    return id_.rsplit("-", 1)[0]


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
    return re.split(r"(?<!\\)\|", line.strip().strip("|"))


def split_front_matter(text: str):
    """Return (front_matter dict or None, body text, body start line number (1-based))."""
    if not text.startswith("---\n"):
        return None, text, 1
    end = text.find("\n---", 3)
    if end == -1:
        return None, text, 1
    block = text[4:end]
    fm = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, val = line.partition(":")
        if not sep:
            continue
        fm[key.strip()] = parse_scalar(val)
    rest = text[end + 4:]
    nl = rest.find("\n")
    body = rest[nl + 1:] if nl != -1 else ""
    body_start = text[: len(text) - len(body)].count("\n") + 1
    return fm, body, body_start


def slugify(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


@dataclass
class Section:
    level: int
    title: str
    start: int  # index in lines of heading
    end: int    # exclusive
    optional: bool = False


@dataclass
class Doc:
    path: Path
    rel: str
    fm: dict
    lines: list           # body lines
    body_start: int       # file line number of lines[0]
    sections: list = field(default_factory=list)
    anchors: set = field(default_factory=set)

    @property
    def type(self):
        return (self.fm or {}).get("type", "")

    @property
    def status(self):
        return (self.fm or {}).get("status", "")

    @property
    def strict(self):
        return self.status in ("in-review", "approved")

    def lineno(self, idx: int) -> int:
        return self.body_start + idx


def build_sections(lines):
    heads = []
    in_code = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING_RE.match(line)
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    sections = []
    for n, (i, lvl, title) in enumerate(heads):
        end = len(lines)
        for j, lvl2, _ in heads[n + 1:]:
            if lvl2 <= lvl:
                end = j
                break
        optional = False
        for k in range(i + 1, min(i + 4, len(lines))):
            s = lines[k].strip()
            if not s:
                continue
            if s == "<!-- optional -->":
                optional = True
                break
            if s.startswith("<!-- tier:") or s.startswith("<!-- /tier"):
                continue
            break
        sections.append(Section(lvl, title, i, end, optional))
    return sections


def build_anchors(sections):
    seen = {}
    anchors = set()
    for s in sections:
        base = slugify(s.title)
        n = seen.get(base, 0)
        anchors.add(base if n == 0 else f"{base}-{n}")
        seen[base] = n + 1
    return anchors


def content_lines(lines, start, end):
    """Meaningful lines in [start, end): not blank, not comments, not table header/separator, not sub-heading."""
    out = []
    in_comment = False
    for i in range(start, end):
        s = lines[i].strip()
        if in_comment:
            if "-->" in s:
                in_comment = False
            continue
        if s.startswith("<!--"):
            if "-->" not in s:
                in_comment = True
            continue
        if not s or HEADING_RE.match(s):
            continue
        if TABLE_SEP_RE.match(s):
            continue
        if s.startswith("|") and i + 1 < end and TABLE_SEP_RE.match(lines[i + 1].strip()):
            continue  # table header row
        out.append(i)
    return out


def load_doc(path: Path, root: Path) -> Doc:
    text = path.read_text(encoding="utf-8")
    fm, body, start = split_front_matter(text)
    lines = body.splitlines()
    doc = Doc(path, os.path.relpath(path), fm, lines, start)
    doc.sections = build_sections(lines)
    doc.anchors = build_anchors(doc.sections)
    return doc


# --------------------------------------------------------------------------- render

def render_text(text: str, tier: str, profiles, keep_budget=False) -> str:
    out = []
    stack = []  # list of bools: keep?
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^<!--\s*(tier|profile):\s*(.*?)\s*-->$", s)
        if m:
            vals = m.group(2).split()
            keep = (tier in vals) if m.group(1) == "tier" else any(p in vals for p in profiles)
            stack.append(keep)
            continue
        if re.match(r"^<!--\s*/(tier|profile)\s*-->$", s):
            if stack:
                stack.pop()
            continue
        if not all(stack):
            continue
        if not keep_budget and re.match(r"^<!--\s*budget:\s*\d+\s*-->$", s):
            continue
        out.append(line)
    # collapse runs of >1 blank line created by stripping
    collapsed = []
    for line in out:
        if line.strip() == "" and collapsed and collapsed[-1].strip() == "":
            continue
        collapsed.append(line)
    return "\n".join(collapsed).rstrip() + "\n"


def template_path(name: str) -> Path:
    p = Path(name)
    if p.exists():
        return p
    if not name.endswith(".md"):
        name += ".md"
    return TEMPLATES / name


def lab_version() -> str:
    try:
        return json.loads((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    except Exception:
        return "unknown"


def template_spec(type_: str, tier: str, profiles):
    """Required/optional level-2 sections and budget for an artifact type, from its template."""
    tp = TEMPLATES / f"{type_}.md"
    if not tp.exists():
        return None
    rendered = render_text(tp.read_text(encoding="utf-8"), tier, profiles, keep_budget=True)
    fm, body, _ = split_front_matter(rendered)
    lines = body.splitlines()
    budget = None
    for line in lines:
        m = re.match(r"^\s*<!--\s*budget:\s*(\d+)\s*-->\s*$", line)
        if m:
            budget = int(m.group(1))
    secs = [(s.title, s.optional) for s in build_sections(lines) if s.level == 2]
    return {"sections": secs, "budget": budget}


# --------------------------------------------------------------------------- model

@dataclass
class Finding:
    severity: str  # error | warning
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
        self.defs: dict[str, tuple[Doc, int, str]] = {}  # id -> (doc, line idx, scope text)
        self.tiers = json.loads(TIERS_FILE.read_text())
        self.profiles = {p.stem: split_front_matter(p.read_text(encoding="utf-8"))[0] or {}
                         for p in PROFILES_DIR.glob("*.md")}
        self.approvals: set[str] = set()
        self.approval_row_size: dict[str, int] = {}  # token -> number of artifacts in its approving row
        self.approval_hash: dict[str, str] = {}  # token -> content fingerprint at approval
        self.gate_rows: list[list[str]] = []

    # -- helpers
    def add(self, sev, doc_or_where, code, msg, idx=None):
        if isinstance(doc_or_where, Doc):
            where = doc_or_where.rel if idx is None else f"{doc_or_where.rel}:{doc_or_where.lineno(idx)}"
        else:
            where = str(doc_or_where)
        self.findings.append(Finding(sev, where, code, msg))

    def soft(self, doc: Doc):
        return "error" if doc.strict else "warning"

    @property
    def tier(self):
        return (self.state.fm or {}).get("tier", "standard") if self.state else "standard"

    @property
    def active_profiles(self):
        p = (self.state.fm or {}).get("profiles", []) if self.state else []
        return p if isinstance(p, list) else [p]

    # -- load
    def load(self):
        if not self.root.is_dir():
            self.add("error", self.root, "no-lab", "docs/lab not found — run /ai-lab:start")
            return False
        for path in sorted(self.root.rglob("*.md")):
            doc = load_doc(path, self.root)
            if doc.fm is None:
                self.add("error", doc, "front-matter", "missing YAML front-matter")
                continue
            if doc.type == "state":
                self.state = doc
            self.docs.append(doc)
        if not self.state:
            self.add("error", self.root / "state.md", "state", "state.md missing — run /ai-lab:start")
        return True

    # -- state
    def check_state(self):
        st = self.state
        if not st:
            return
        fm = st.fm
        if fm.get("tier") not in TIERS:
            self.add("error", st, "state", f"tier must be one of {TIERS}")
        phases = [p["id"] for p in self.tiers["phases"]]
        if fm.get("phase") not in phases:
            self.add("error", st, "state", f"phase must be one of {phases}")
        for p in self.active_profiles:
            if p not in self.profiles:
                self.add("error", st, "state", f"unknown profile '{p}' (known: {sorted(self.profiles)})")
        if fm.get("mode") not in ("greenfield", "brownfield"):
            self.add("error", st, "state", "mode must be greenfield or brownfield")
        if fm.get("phase_status") not in ("in-progress", "awaiting-gate", "done"):
            self.add("error", st, "state", "phase_status must be in-progress, awaiting-gate or done")
        # gate log
        for i, line in enumerate(st.lines):
            s = line.strip()
            if not s.startswith("|") or TABLE_SEP_RE.match(s):
                continue
            cells = [c.strip() for c in split_row(s)]
            if len(cells) < 5 or cells[0].lower() == "gate":
                continue
            self.gate_rows.append(cells)
            if cells[2] in GATE_APPROVALS:
                toks = [f"{m.group(1)}@{m.group(2)}" for m in APPROVAL_TOKEN_RE.finditer(cells[3])]
                for m in APPROVAL_HASH_RE.finditer(cells[3]):
                    self.approval_hash[m.group(1)] = m.group(2)
                for t in toks:
                    self.approvals.add(t)
                    self.approval_row_size[t] = min(len(toks), self.approval_row_size.get(t, len(toks)))

    # -- per-document structure
    def check_doc(self, doc: Doc):
        fm = doc.fm
        t = doc.type
        if t in NON_LIFECYCLE:
            if t in RECORD_TYPES:
                for k in ("id", "subject", "kind", "verdict", "date"):
                    if k not in fm:
                        self.add("error", doc, "record", f"record missing '{k}'")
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
        fid = fm.get("id")
        if fid:
            if fid in self.by_file_id:
                self.add("error", doc, "duplicate-id", f"file id '{fid}' also used by {self.by_file_id[fid].rel}")
            else:
                self.by_file_id[fid] = doc
        # approval must be logged
        if doc.status == "approved":
            token = f"{fid}@{ver}"
            if token not in self.approvals:
                self.add("error", doc, "unlogged-approval",
                         f"status approved but '{token}' has no approved row in the state.md gate log")
            if ver and VERSION_RE.match(ver) and int(ver.split(".")[0]) < 1:
                self.add("error", doc, "version", "approved artifacts have version ≥ 1.0")
            if token in self.approval_hash and self.fingerprint(doc) != self.approval_hash[token]:
                self.add("error", doc, "edited-after-approval",
                         f"{token} changed after its approval — undo the edit, or change it through /ai-lab:change-request")
        # leftovers
        for i, line in enumerate(doc.lines):
            if re.search(r"<!--\s*/?(tier|profile)\b", line):
                self.add("error", doc, "template-marker", "unrendered tier/profile marker — use lab_check.py render", i)
            if doc.strict and "{{" in line:
                self.add("error", doc, "placeholder", f"placeholder left: {line.strip()[:60]}", i)
            if CLARIFY_RE.search(line):
                self.add(self.soft(doc), doc, "needs-clarification", line.strip()[:80], i)
        self.check_sections(doc)

    def check_sections(self, doc: Doc):
        profiles = [doc.fm.get("profile")] if doc.type == "work-item" else self.active_profiles
        spec = template_spec(doc.type, self.tier, profiles)
        if not spec:
            return
        present = {s.title: s for s in doc.sections if s.level == 2}
        for title, optional in spec["sections"]:
            if "{{" in title:
                continue
            sec = present.get(title)
            if sec is None:
                if not optional and doc.fm.get("status") in ("approved", "superseded"):
                    # approved before the template gained this section (plugin update): not a defect
                    self.add("warning", doc, "template-drift", f"section '## {title}' (added to the template "
                             "after this artifact was approved) is missing — add it at the next change request")
                elif not optional:
                    self.add(self.soft(doc), doc, "missing-section", f"required section '## {title}' missing")
                continue
            if not optional and not content_lines(doc.lines, sec.start + 1, sec.end):
                self.add(self.soft(doc), doc, "empty-section", f"section '## {title}' is empty", sec.start)
        if spec["budget"]:
            n = len(doc.lines)
            if n > spec["budget"]:
                self.add("warning", doc, "budget", f"{n} lines exceeds the {spec['budget']}-line budget")

    # -- inline IDs
    def index_definitions(self):
        for doc in self.docs:
            if doc.type not in LIFECYCLE_TYPES:
                continue
            for i, line in enumerate(doc.lines):
                s = line.strip()
                m = re.match(r"^\|\s*([A-Z]+-\d+)\s*\|", s)
                scope = None
                if m and not TABLE_SEP_RE.match(s):
                    cand, scope = m.group(1), s
                else:
                    hm = HEADING_RE.match(s)
                    if hm:
                        im = re.match(r"^([A-Z]+-\d+)\b", hm.group(2))
                        if im:
                            cand = im.group(1)
                            sec = next((x for x in doc.sections if x.start == i), None)
                            end = sec.end if sec else i + 1
                            scope = "\n".join(doc.lines[i:end])
                if scope is None or not ID_RE.fullmatch(cand):
                    continue
                pre = prefix_of(cand)
                allowed = DEFINED_IN.get(pre)
                if not allowed or ("*" not in allowed and doc.type not in allowed):
                    continue  # a reference in first-cell position, not a definition
                if cand in self.defs:
                    if pre in SHARED_PREFIXES:
                        continue  # questions/assumptions may be restated; first definition wins
                    other = self.defs[cand][0]
                    self.add("error", doc, "duplicate-id", f"{cand} already defined in {other.rel}", i)
                    continue
                self.defs[cand] = (doc, i, scope)
        for fid, doc in self.by_file_id.items():
            if ID_RE.fullmatch(fid) and prefix_of(fid) in FILE_LEVEL_PREFIXES:
                self.defs.setdefault(fid, (doc, 0, " ".join(map(str, doc.fm.get("traces", [])))))

    def check_traces_and_refs(self):
        for doc in self.docs:
            if doc.type == "adr":
                refs = [r for r in ID_RE.findall("\n".join(doc.lines[i] for i in content_lines(doc.lines, 0, len(doc.lines))))
                        if prefix_of(r) in ("R", "NFR", "C") and r in self.defs]
                if not refs:
                    self.add(self.soft(doc), doc, "trace", f"{doc.fm.get('id')} must reference a defined R, NFR or C")
        for id_, (doc, i, scope) in self.defs.items():
            need = TRACE_RULES.get(prefix_of(id_))
            if not need:
                continue
            refs = [r for r in ID_RE.findall(scope) if r != id_ and prefix_of(r) in need and r in self.defs]
            if not refs:
                self.add(self.soft(doc), doc, "trace", f"{id_} must reference a defined {' or '.join(need)}", i)
        for doc in self.docs:
            if doc.type == "state":
                continue
            sev = "error" if (doc.strict or doc.type in RECORD_TYPES) else "warning"
            in_comment = False
            for i, line in enumerate(doc.lines):
                s = line.strip()
                if in_comment:
                    in_comment = "-->" not in s
                    continue
                if s.startswith("<!--"):
                    in_comment = "-->" not in s
                    continue
                for ref in ID_RE.findall(line):
                    if ref not in self.defs:
                        self.add(sev, doc, "dangling-ref", f"{ref} is referenced but never defined", i)

    # -- links and depends_on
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
            for dep in doc.fm.get("depends_on", []) if isinstance(doc.fm.get("depends_on"), list) else []:
                if "#" in dep or "/" in dep:
                    p = dep.split("#")[0]
                    if not (self.root / p).exists() and not (doc.path.parent / p).exists():
                        self.add(self.soft(doc), doc, "depends-on", f"depends_on path not found: {dep}")
                elif dep not in self.by_file_id:
                    self.add(self.soft(doc), doc, "depends-on", f"depends_on '{dep}' is not a known artifact id")

    # -- work items
    def work_items(self):
        return [d for d in self.docs if d.type == "work-item"]

    def records(self, subject, kind):
        return sorted((d for d in self.docs if d.type == "review" and d.fm.get("subject") == subject
                       and d.fm.get("kind") == kind), key=record_number)

    def check_work_items(self):
        items = {d.fm.get("id"): d for d in self.work_items()}
        for doc in items.values():
            fm = doc.fm
            sev = self.soft(doc)
            for k in WI_REQUIRED_KEYS:
                if k not in fm:
                    self.add("error", doc, "wi-field", f"work item missing '{k}'")
            prof = fm.get("profile")
            pdata = self.profiles.get(prof)
            if prof and pdata is None:
                self.add("error", doc, "wi-profile", f"unknown profile '{prof}'")
            if prof and self.active_profiles and prof not in self.active_profiles:
                self.add("error", doc, "wi-profile", f"profile '{prof}' is not active in state.md")
            for k, allowed in (("kind", KINDS), ("execution", EXECUTION), ("size", SIZES)):
                if fm.get(k) and fm[k] not in allowed:
                    self.add("error", doc, "wi-field", f"{k} must be one of {allowed} (S1: no L — split)")
            flags = fm.get("risk_flags", [])
            for f in flags if isinstance(flags, list) else []:
                if f not in RISK_FLAGS:
                    self.add("error", doc, "wi-field", f"unknown risk flag '{f}'")
            traces = fm.get("traces", [])
            if not traces or not isinstance(traces, list):
                self.add(sev, doc, "S7", "traces must list ≥1 R-nnn or NFR-nnn")
            else:
                for t in traces:
                    if not ID_RE.fullmatch(t) or prefix_of(t) not in ("R", "NFR"):
                        self.add("error", doc, "S7", f"trace '{t}' is not an R-nnn or NFR-nnn")
                    elif t not in self.defs:
                        self.add(sev, doc, "S7", f"trace '{t}' is not defined")
            files = fm.get("files", [])
            if not files or not isinstance(files, list) or any("{{" in f for f in files):
                self.add(sev, doc, "S3", "files must list the likely files/components")
            elif pdata and str(pdata.get("max_files", "")).isdigit() and len(files) > int(pdata["max_files"]):
                self.add(sev, doc, "S3", f"{len(files)} files exceeds profile max_files={pdata['max_files']} — split")
            epic = fm.get("epic")
            if epic and epic != "none" and (not ID_RE.fullmatch(str(epic)) or epic not in self.defs):
                self.add(sev, doc, "wi-field", f"epic '{epic}' is not a defined EP-nn (use 'none' when there are no epics)")
            self.check_acceptance_criteria(doc)
            fid = fm.get("id")
            if doc.status == "approved":
                rr = self.records(fid, "readiness")
                if not rr or rr[-1].fm.get("verdict") not in READY_VERDICTS:
                    self.add("error", doc, "readiness", "approved without a PASS/CONCERNS readiness record")
                token = f"{fid}@{fm.get('version')}"
                if flags and self.approval_row_size.get(token, 1) > 1:
                    self.add("error", doc, "risk-approval",
                             f"risk_flags {flags}: must be approved alone in its own gate-log row (approve-items)")
            rr_all = self.records(fid, "readiness")
            if rr_all and fm.get("execution") in ("todo", "rejected"):
                stale = self.stale_basis(doc, rr_all[-1])
                if stale:
                    self.add("warning", doc, "stale-readiness",
                             "readiness review is stale: " + ", ".join(stale) + " — rerun /ai-lab:check-readiness")
            kind = fm.get("kind")
            if kind in ("modify", "fix"):
                sec = next((s for s in doc.sections if s.level == 2 and s.title == "Behavior"), None)
                body = "\n".join(doc.lines[sec.start:sec.end]) if sec else ""
                if not all(w in body for w in ("Current:", "Expected:", "Unchanged:")) or "{{" in body:
                    self.add(sev, doc, "S8", f"kind '{kind}' requires Behavior with Current / Expected / Unchanged")
            if flags:
                sec = next((s for s in doc.sections if s.level == 2 and s.title == "Rollback"), None)
                if not sec or not content_lines(doc.lines, sec.start + 1, sec.end):
                    self.add(sev, doc, "S8", "risk_flags set: Rollback section required")
            # dependencies
            ex = fm.get("execution")
            for dep in fm.get("depends_on", []) if isinstance(fm.get("depends_on"), list) else []:
                if not dep.startswith("WI-"):
                    continue
                d = items.get(dep)
                if not d:
                    self.add("error", doc, "S4", f"depends on unknown item {dep}")
                elif ex in ("in-progress", "delivered", "accepted") and d.fm.get("execution") != "accepted":
                    self.add("error", doc, "S4", f"execution '{ex}' but dependency {dep} is '{d.fm.get('execution')}'")
            # execution gates
            if ex in ("in-progress", "delivered", "accepted", "rejected"):
                if doc.status != "approved":
                    self.add("error", doc, "execution", f"execution '{ex}' but status is '{doc.status}' (must be approved)")
                rr = self.records(fm.get("id"), "readiness")
                if not rr or rr[-1].fm.get("verdict") not in ("PASS", "CONCERNS"):
                    self.add("error", doc, "execution", "started without a PASS/CONCERNS readiness record")
            if ex == "accepted":
                ar = self.records(fm.get("id"), "acceptance")
                if not ar or ar[-1].fm.get("verdict") != "ACCEPT":
                    self.add("error", doc, "execution", "accepted without an ACCEPT acceptance record")
        self.check_cycles(items)

    def basis(self, doc: Doc):
        """id@version of every lab artifact the item links to, traces to, or depends on (excluding work items)."""
        out = set()

        def add(d):
            if d is not None and d is not doc and d.fm.get("id") and d.type not in NON_LIFECYCLE + ("work-item",):
                out.add(f"{d.fm.get('id')}@{d.fm.get('version')}")
        for line in doc.lines:
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z]+:", target) or not target.partition("#")[0]:
                    continue
                tgt = (doc.path.parent / target.partition("#")[0]).resolve()
                add(next((d for d in self.docs if d.path.resolve() == tgt), None))
        for t in doc.fm.get("traces") or []:
            if t in self.defs:
                add(self.defs[t][0])
        for dep in doc.fm.get("depends_on") or []:
            if isinstance(dep, str) and not dep.startswith("WI-"):
                add(self.by_file_id.get(dep.split("#")[0]))
        add(self.by_file_id.get("quality"))
        return sorted(out) + [f"{doc.fm.get('id')}#{self.fingerprint(doc)}"]

    @staticmethod
    def fingerprint(doc: Doc):
        """Hash of the item's own content, ignoring keys that gates and execution change."""
        keep = {k: v for k, v in sorted(doc.fm.items())
                if k not in ("status", "version", "last_updated", "execution", "base_commit")}
        text = json.dumps(keep, sort_keys=True) + "\n" + "\n".join(l.rstrip() for l in doc.lines).strip()
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]

    def stale_basis(self, doc: Doc, record: Doc):
        recorded = record.fm.get("basis") or []
        if not isinstance(recorded, list) or not recorded:
            return ["no basis recorded"]
        def major(tok):  # first approval (0.x → 1.0) changes no content; later changes bump MAJOR
            v = tok.split("@")[-1]
            return max(1, int(v.split(".")[0])) if VERSION_RE.match(v) else v
        cur_all = self.basis(doc)
        own = f"{doc.fm.get('id')}#"
        stale = []
        rec_own = next((t for t in recorded if t.startswith(own)), None)
        cur_own = next(t for t in cur_all if t.startswith(own))
        if rec_own != cur_own:
            stale.append(f"{doc.fm.get('id')} text changed since this review")
        cur = {t.split("@")[0]: t for t in cur_all if "@" in t}
        old = {t.split("@")[0]: t for t in recorded if "@" in t}
        return stale + [f"{old[k]} → {cur[k]}" for k in sorted(old) if k in cur and major(cur[k]) != major(old[k])]

    def check_backlog(self):
        backlogs = [d for d in self.docs if d.type == "backlog"]
        if not backlogs:
            return
        bl = backlogs[0]
        sev = self.soft(bl)
        items = {d.fm.get("id"): d for d in self.work_items() if d.status != "superseded"}
        sec = next((s for s in bl.sections if s.level == 2 and s.title == "Delivery order"), None)
        if not sec:
            return
        waves = {}
        for n, i in enumerate(content_lines(bl.lines, sec.start + 1, sec.end)):
            s = bl.lines[i].strip()
            if not s.startswith("|"):
                continue
            cells = [c.strip() for c in split_row(s)]
            ids = ID_RE.findall(cells[1]) if len(cells) > 1 else []
            wi = next((x for x in ids if x.startswith("WI-")), None)
            if not wi:
                continue
            m = re.search(r"\d+", cells[0])
            waves[wi] = (int(m.group()) if m else n, i)
            if wi not in items:
                self.add(sev, bl, "order", f"{wi} is in the delivery order but has no work item", i)
        for wi, d in items.items():
            if wi not in waves:
                self.add(sev, bl, "order", f"{wi} is missing from the delivery order", sec.start)
                continue
            for dep in d.fm.get("depends_on") or []:
                if isinstance(dep, str) and dep in waves and waves[dep][0] >= waves[wi][0]:
                    self.add(sev, bl, "order", f"{wi} (wave {waves[wi][0]}) must come after its dependency "
                             f"{dep} (wave {waves[dep][0]})", waves[wi][1])

    def deferred_requirements(self):
        """R IDs explicitly deferred in a backlog Coverage table row (the row mentions 'deferred')."""
        out = set()
        for bl in (d for d in self.docs if d.type == "backlog"):
            sec = next((s for s in bl.sections if s.level == 2 and s.title == "Coverage"), None)
            if not sec:
                continue
            for i in range(sec.start + 1, sec.end):
                s = bl.lines[i]
                if s.strip().startswith("|") and re.search(r"\bdeferred\b", s, re.I):
                    out.update(r for r in ID_RE.findall(s) if prefix_of(r) == "R")
        return out

    def check_acceptance_criteria(self, doc: Doc):
        sev = self.soft(doc)
        acs = [s for s in doc.sections if s.level == 3 and re.match(r"^AC-\d+\b", s.title)]
        if not 1 <= len(acs) <= 5:
            self.add(sev, doc, "S2", f"{len(acs)} acceptance criteria — need 1 to 5 (split above 5)")
        for s in acs:
            text = "\n".join(doc.lines[s.start:s.end])
            missing = [w for w in ("Given", "When", "Then") if not re.search(rf"^\s*[-*]?\s*{w}\b", text, re.M)]
            vm = re.search(r"^\s*[-*]?\s*Verify:\s*(\S.*)$", text, re.M)
            if missing:
                self.add(sev, doc, "S2", f"{s.title.split(':')[0]} missing {', '.join(missing)}", s.start)
            if not vm:
                self.add(sev, doc, "S6", f"{s.title.split(':')[0]} has no 'Verify:' line", s.start)

    def check_cycles(self, items):
        graph = {k: [x for x in (v.fm.get("depends_on") or []) if isinstance(x, str) and x.startswith("WI-")]
                 for k, v in items.items()}
        state = {}

        def visit(n, path):
            if state.get(n) == 1:
                cyc = path[path.index(n):] + [n]
                self.add("error", items[n], "S4", "dependency cycle: " + " → ".join(cyc))
                return
            if state.get(n) == 2 or n not in graph:
                return
            state[n] = 1
            for m in graph[n]:
                visit(m, path + [n])
            state[n] = 2

        for n in graph:
            visit(n, [])

    # -- phase completeness
    def check_phases(self):
        if not self.state:
            return
        phases = self.tiers["phases"]
        ids = [p["id"] for p in phases]
        cur = self.state.fm.get("phase")
        if cur not in ids:
            return
        cur_i = ids.index(cur)
        skipped = {r[0] for r in self.gate_rows if r[2] == "skipped"}
        ux = any(str(self.profiles.get(p, {}).get("ux", "")).lower() == "true" for p in self.active_profiles)
        for p in phases[:cur_i]:
            if p["gate"] in skipped:
                continue
            req = list(p["required"].get(self.tier, []))
            if p["id"] == "0-intake" and self.state.fm.get("mode") == "brownfield":
                req += p.get("brownfield_extra", [])
            if ux and self.tier != "lite":
                req += p.get("profile_extra", {}).get("ux", [])
            for rel in req:
                f = self.root / rel
                d = next((x for x in self.docs if x.path.resolve() == f.resolve()), None)
                if not d:
                    self.add("error", f, "phase", f"{p['id']} is complete but required artifact is missing")
                elif d.status not in ("approved", "superseded"):
                    tok = f"{d.fm.get('id')}@{d.fm.get('version')}"
                    cr = next((r[0] for r in self.gate_rows if r[2] == "reopened" and tok in r[3]), None)
                    if cr:
                        self.add("warning", d, "reopened", f"reopened by {cr} — re-approve it through the CR gate")
                    else:
                        self.add("error", d, "phase", f"{p['id']} is complete but artifact status is '{d.status}'")
        # coverage: every requirement covered by ≥1 work item once planning is reached
        if cur_i >= ids.index("4-planning") and self.work_items():
            covered = self.deferred_requirements()
            for d in self.work_items():
                if d.status != "superseded":
                    covered.update(d.fm.get("traces") or [])
            backlog_strict = any(d.type == "backlog" and d.strict for d in self.docs)
            for id_, (doc, i, _) in self.defs.items():
                if prefix_of(id_) == "R" and id_ not in covered:
                    sev = "error" if (cur_i > ids.index("4-planning") or backlog_strict) else "warning"
                    self.add(sev, doc, "coverage",
                             f"{id_} is not covered by any work item (or marked deferred in the backlog Coverage table)", i)

    def run(self):
        if not self.load():
            return
        self.check_state()
        for d in self.docs:
            self.check_doc(d)
        self.index_definitions()
        self.check_traces_and_refs()
        self.check_links()
        self.check_work_items()
        self.check_backlog()
        self.check_phases()


# --------------------------------------------------------------------------- commands

def cmd_check(args):
    lab = Lab(Path(args.root))
    lab.run()
    errors = [f for f in lab.findings if f.severity == "error"]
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
    """Rendering into a lab: keep only depends_on artifact ids that exist there (Lite has no nfr,
    brownfield no discovery, a skipped design no design). IDs with a prefix (WI-001, ADR-0001) stay."""
    lab = next((d for d in [dst.resolve().parent, *dst.resolve().parents] if (d / "state.md").exists()), None)
    if lab is None:
        return text
    fm, _, _ = split_front_matter(text)
    deps = (fm or {}).get("depends_on")
    if not isinstance(deps, list) or not deps:
        return text
    known = set()
    for p in lab.rglob("*.md"):
        f, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        if f and f.get("id"):
            known.add(str(f["id"]))
    keep = [d for d in deps if not isinstance(d, str) or ID_RE.fullmatch(d) or d in known]
    if keep == deps:
        return text
    return re.sub(r"(?m)^depends_on:.*$", "depends_on: [" + ", ".join(map(str, keep)) + "]", text, count=1)


def cmd_render(args):
    tp = template_path(args.template)
    if not tp.exists():
        print(f"template not found: {args.template}", file=sys.stderr)
        return 1
    if args.tier not in TIERS:
        print(f"tier must be one of {TIERS}", file=sys.stderr)
        return 1
    profiles = [p for p in (args.profiles or "").split(",") if p]
    unknown = [p for p in profiles if not (PROFILES_DIR / f"{p}.md").exists()]
    if unknown:
        print(f"unknown profile(s): {unknown}", file=sys.stderr)
        return 1
    out = render_text(tp.read_text(encoding="utf-8"), args.tier, profiles)
    out = out.replace("{{YYYY-MM-DD}}", _dt.date.today().isoformat()).replace("{{lab_version}}", lab_version())
    if args.out:
        dst = Path(args.out)
        out = prune_depends_on(out, dst)
        if dst.exists() and not args.force:
            print(f"refusing to overwrite {dst} (use --force)", file=sys.stderr)
            return 1
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(out, encoding="utf-8")
        print(f"wrote {dst}")
    else:
        sys.stdout.write(out)
    return 0


def cmd_items(args):
    lab = Lab(Path(args.root))
    if not lab.root.is_dir():
        return 1
    lab.run()
    items = {d.fm.get("id"): d for d in lab.work_items()}
    rows = []
    for id_, d in sorted(items.items()):
        deps = [x for x in (d.fm.get("depends_on") or []) if isinstance(x, str) and x.startswith("WI-")]
        deps_ok = all(items.get(x) and items[x].fm.get("execution") == "accepted" for x in deps)
        rr = lab.records(id_, "readiness")
        title = next((s.title for s in d.sections if s.level == 1), "")
        rows.append({
            "id": id_, "title": title.split(":", 1)[-1].strip(), "status": d.status,
            "execution": d.fm.get("execution"), "depends_on": deps, "deps_accepted": deps_ok,
            "readiness": (rr[-1].fm.get("verdict") + (" (stale)" if lab.stale_basis(d, rr[-1]) else "")) if rr else None,
            "startable": d.status == "approved" and d.fm.get("execution") in ("todo", "rejected") and deps_ok,
            "risk_flags": d.fm.get("risk_flags") or [], "path": d.rel,
        })
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print("| Item | Status | Execution | Deps accepted | Readiness | Startable | Title |")
        print("|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['id']} | {r['status']} | {r['execution']} | {'yes' if r['deps_accepted'] else 'no'} "
                  f"| {r['readiness'] or '-'} | {'yes' if r['startable'] else 'no'} | {r['title']} |")
    return 0


def cmd_impact(args):
    lab = Lab(Path(args.root))
    lab.run()
    targets = set(args.ids)
    frontier = set(targets)
    impacted = {}
    while frontier:
        nxt = set()
        for id_, (doc, i, scope) in lab.defs.items():
            if id_ in impacted or id_ in targets:
                continue
            refs = set(ID_RE.findall(scope))
            if doc.type == "work-item" and i == 0:
                refs |= set(doc.fm.get("traces") or []) | set(doc.fm.get("depends_on") or [])
            hit = refs & frontier
            if hit:
                impacted[id_] = (doc.rel, sorted(hit))
                nxt.add(id_)
        frontier = nxt
    allids = targets | set(impacted)
    mentions = []
    for doc in lab.docs:
        for i, line in enumerate(doc.lines):
            found = set(ID_RE.findall(line)) & allids
            if found:
                mentions.append((f"{doc.rel}:{doc.lineno(i)}", sorted(found)))
    if args.json:
        print(json.dumps({"impacted": {k: {"file": v[0], "via": v[1]} for k, v in impacted.items()},
                          "mentions": [{"where": w, "ids": ids} for w, ids in mentions]}, indent=2))
    else:
        print("Impacted definitions (transitive):")
        for k, (f, via) in sorted(impacted.items()):
            print(f"  {k:10} {f}  via {', '.join(via)}")
        print("Mentions:")
        for w, ids in mentions:
            print(f"  {w}  {', '.join(ids)}")
    return 0


def cmd_next_id(args):
    root = Path(args.root)
    corpus = ""
    if root.is_dir():
        corpus = "\n".join(p.name + "\n" + p.read_text(encoding="utf-8") for p in root.rglob("*.md"))
    for raw in args.prefix:
        pre = raw.upper().rstrip("-")
        if pre not in PREFIX_WIDTH:
            print(f"unknown prefix {pre}; known: {sorted(PREFIX_WIDTH)}", file=sys.stderr)
            return 1
        pat = re.compile(rf"\b{re.escape(pre)}-(\d{{{PREFIX_WIDTH[pre]}}})\b")
        best = max((int(m.group(1)) for m in pat.finditer(corpus)), default=0)
        print(f"{pre}-{best + 1:0{PREFIX_WIDTH[pre]}d}")
    return 0



FM_LINE_RE = re.compile(r"^([A-Za-z_][\w-]*):(.*)$")


def set_front_matter(path: Path, updates: dict) -> None:
    """Rewrite front-matter keys in place, preserving order and the body. Adds missing keys at the end."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: no front-matter")
    end = text.find("\n---", 3)
    lines = text[4:end].split("\n")
    done = set()
    for i, line in enumerate(lines):
        m = FM_LINE_RE.match(line)
        if m and m.group(1) in updates:
            lines[i] = f"{m.group(1)}: {updates[m.group(1)]}"
            done.add(m.group(1))
    for k, v in updates.items():
        if k not in done:
            lines.append(f"{k}: {v}")
    path.write_text("---\n" + "\n".join(lines) + text[end:], encoding="utf-8")


def file_fingerprint(path: Path, root: Path) -> str:
    return Lab.fingerprint(load_doc(path, root))


def record_number(doc):
    """Sort key for review records: the trailing attempt number (-10 sorts after -2)."""
    m = re.search(r"-(\d+)$", Path(doc.rel).stem)
    return (int(m.group(1)) if m else 0, doc.rel)


def log_words(words: str) -> str:
    """Owner's words as one gate-log cell: no newlines, no bare pipes."""
    w = " ".join(words.strip().strip('"').split())
    return w.replace("\\|", "|").replace("|", "\\|")


def find_by_id(root: Path, fid: str) -> Path | None:
    for p in root.rglob("*.md"):
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        if fm and fm.get("id") == fid:
            return p
    return None


def today() -> str:
    return _dt.date.today().isoformat()


def cmd_set(args):
    path = Path(args.file)
    if not path.exists():
        print(f"not found: {path}", file=sys.stderr)
        return 1
    updates = {}
    cur_fm, _, _ = split_front_matter(path.read_text(encoding="utf-8"))
    cur_status = (cur_fm or {}).get("status")
    for kv in args.pairs:
        k, sep, v = kv.partition("=")
        if not sep:
            print(f"expected key=value, got {kv!r}", file=sys.stderr)
            return 1
        if k == "status" and v == "approved":
            print("refused: status=approved is set only by `gate` with the owner's words", file=sys.stderr)
            return 1
        if k == "status" and v not in STATUSES:
            print(f"status must be one of {STATUSES}", file=sys.stderr)
            return 1
        if k == "status" and v == "in-review":
            print("refused: use `open-gate` to move artifacts to in-review (it checks markers)", file=sys.stderr)
            return 1
        if k in ("status", "version") and cur_status == "approved" and not args.cr:
            print(f"refused: {path} is approved — change it with `reopen --cr CR-nnn` "
                  f"(or pass --cr CR-nnn to supersede it under a change request)", file=sys.stderr)
            return 1
        if k == "execution" and v in ("in-progress", "accepted", "rejected"):
            print(f"refused: execution={v} is set by `start-item` / `accept-item`", file=sys.stderr)
            return 1
        updates[k] = v
    fm, _, _ = split_front_matter(path.read_text(encoding="utf-8"))
    if fm is not None and "last_updated" in fm and "last_updated" not in updates:
        updates["last_updated"] = today()
    set_front_matter(path, updates)
    print(f"updated {path}: {', '.join(f'{k}={v}' for k, v in updates.items())}")
    return 0


def cmd_open_gate(args):
    root = Path(args.root)
    state = root / "state.md"
    problems, paths = [], []
    for fid in [a for a in args.artifacts.split(",") if a]:
        p = find_by_id(root, fid)
        if not p:
            problems.append(f"{fid}: no artifact with this id")
            continue
        text = p.read_text(encoding="utf-8")
        fm, body, _ = split_front_matter(text)
        if fm.get("status") not in ("draft", "in-review"):
            problems.append(f"{fid}: status is {fm.get('status')}, expected draft")
        if "{{" in body:
            problems.append(f"{fid}: placeholders left")
        if CLARIFY_RE.search(body):
            problems.append(f"{fid}: [NEEDS CLARIFICATION] markers left")
        paths.append(p)
    if problems:
        print("refused — fix first:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
        return 1
    for p in paths:
        set_front_matter(p, {"status": "in-review", "last_updated": today()})
    set_front_matter(state, {"phase_status": "awaiting-gate", "open_gates": f"[{args.gate}]",
                             "last_updated": today()})
    lab = Lab(root)
    lab.run()
    errors = [f for f in lab.findings if f.severity == "error"]
    for f in errors:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    print(f"opened {args.gate}: {', '.join(a for a in args.artifacts.split(',') if a)} → in-review; "
          f"lab_check {len(errors)} error(s)")
    return 1 if errors else 0


def skip_problems(state: Path, gate: str):
    """A gate may be skipped only where tiers.json allows it for the project's tier (and mode)."""
    fm, _, _ = split_front_matter(state.read_text(encoding="utf-8"))
    tier, mode = (fm or {}).get("tier"), (fm or {}).get("mode")
    phase = next((p for p in json.loads(TIERS_FILE.read_text())["phases"] if p.get("gate") == gate), None)
    if phase is None:
        return [f"{gate}: not a phase gate, cannot be skipped"]
    allowed = list(phase.get("skippable") or [])
    if mode == "brownfield":
        allowed += phase.get("brownfield_skippable") or []
    if tier not in allowed:
        return [f"{gate}: phase {phase['id']} cannot be skipped at tier {tier} ({mode}) — tiers.json allows {sorted(set(allowed)) or 'none'}"]
    return []


def cmd_gate(args):
    root = Path(args.root)
    state = root / "state.md"
    if args.decision not in GATE_DECISIONS:
        print(f"decision must be one of {GATE_DECISIONS}", file=sys.stderr)
        return 1
    words = (args.words or "").strip()
    if not words:
        print("refused: --words must quote the owner's answer", file=sys.stderr)
        return 1
    fids = [a for a in (args.artifacts or "").split(",") if a]
    tokens, problems, plan = [], [], []
    if args.decision == "skipped":
        problems += skip_problems(state, args.gate)
    if args.decision in GATE_APPROVALS:
        problems += item_approval_problems(root, fids)
        problems += artifact_error_problems(root, fids)
    for fid in fids:
        p = find_by_id(root, fid)
        if not p:
            problems.append(f"{fid}: no artifact with this id")
            continue
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        ver = str(fm.get("version", "0.1"))
        if args.decision in GATE_APPROVALS:
            if fm.get("status") != "in-review":
                problems.append(f"{fid}: status is {fm.get('status')}, must be in-review (run open-gate)")
            major = int(ver.split(".")[0]) if VERSION_RE.match(ver) else 0
            ver = "1.0" if major < 1 else ver
            plan.append((p, {"status": "approved", "version": ver, "last_updated": today()}))
            tokens.append(f"{fid}@{ver}#{file_fingerprint(p, root)}")
            continue
        elif args.decision == "rejected":
            plan.append((p, {"status": "draft", "last_updated": today()}))
        tokens.append(f"{fid}@{ver}")
    if problems:
        print("refused:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
        return 1
    for p, upd in plan:
        set_front_matter(p, upd)
    row = f"| {args.gate} | {today()} | {args.decision} | {', '.join(tokens) or '—'} | \"{log_words(words)}\" |"
    text = state.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n"
    state.write_text(text, encoding="utf-8")
    upd = {"open_gates": "[]", "last_updated": today()}
    if args.decision in GATE_APPROVALS or args.decision == "skipped":
        if args.next_phase:
            upd["phase"] = args.next_phase
        upd["phase_status"] = "in-progress"
    elif args.decision in ("rejected", "tier-change"):
        upd["phase_status"] = "in-progress"
    elif args.decision == "no-go":
        upd["phase_status"] = "done"
    if args.next_action:
        upd["next_action"] = '"' + args.next_action.replace('"', "'") + '"'
    set_front_matter(state, upd)
    lab = Lab(root)
    lab.run()
    errors = [f for f in lab.findings if f.severity == "error"]
    for f in errors:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    print(f"recorded {row}\nlab_check {len(errors)} error(s)")
    return 1 if errors else 0


def item_approval_problems(root: Path, fids, drafts_ok=False):
    """Work items may be approved only with a current PASS/CONCERNS readiness record; risk-flagged items alone."""
    wis = [f for f in fids if f.startswith("WI-")]
    if not wis:
        return []
    lab = Lab(root)
    lab.run()
    problems = []
    for fid in wis:
        doc = lab.by_file_id.get(fid)
        if not doc or doc.type != "work-item":
            problems.append(f"{fid}: no work item with this id")
            continue
        rr = lab.records(fid, "readiness")
        if not rr or rr[-1].fm.get("verdict") not in READY_VERDICTS:
            problems.append(f"{fid}: latest readiness record is not PASS/CONCERNS — run /ai-lab:check-readiness")
        elif lab.stale_basis(doc, rr[-1]):
            problems.append(f"{fid}: readiness basis changed ({', '.join(lab.stale_basis(doc, rr[-1]))}) — review again")
        if (doc.fm.get("risk_flags") or []) and len(fids) > 1:
            problems.append(f"{fid}: risk_flags {doc.fm.get('risk_flags')} — approve it alone (approve-items --items {fid})")
        allowed = ("draft", "in-review") if drafts_ok else ("in-review",)
        if doc.status not in allowed:
            problems.append(f"{fid}: status is {doc.status}, must be {' or '.join(allowed)}")
    return problems


def artifact_error_problems(root: Path, fids):
    """An artifact is never approved while lab_check reports errors located in it."""
    lab = Lab(root)
    lab.run()
    rels = {d.rel: d.fm.get("id") for d in lab.docs if d.fm and d.fm.get("id") in fids}
    out = []
    for f in lab.findings:
        rel = f.where.split(":")[0]
        if f.severity == "error" and rel in rels:
            out.append(f"{rels[rel]}: lab_check error [{f.code}] {f.message}")
    return out


def cmd_approve_items(args):
    root = Path(args.root)
    state = root / "state.md"
    words = (args.words or "").strip()
    if not words:
        print("refused: --words must quote the owner's answer", file=sys.stderr)
        return 1
    fids = [a for a in args.items.split(",") if a]
    if not fids or any(not f.startswith("WI-") for f in fids):
        print("refused: --items takes work-item ids only (WI-nnn,...)", file=sys.stderr)
        return 1
    problems = item_approval_problems(root, fids, drafts_ok=True) + artifact_error_problems(root, fids)
    paths = []
    for fid in fids:
        p = find_by_id(root, fid)
        if not p:
            continue
        _, body, _ = split_front_matter(p.read_text(encoding="utf-8"))
        if "{{" in body:
            problems.append(f"{fid}: placeholders left")
        if CLARIFY_RE.search(body):
            problems.append(f"{fid}: [NEEDS CLARIFICATION] markers left")
        paths.append((fid, p))
    if problems:
        print("refused:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
        return 1
    tokens = []
    for fid, p in paths:
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        ver = str(fm.get("version", "0.1"))
        ver = ver if VERSION_RE.match(ver) and int(ver.split(".")[0]) >= 1 else "1.0"
        set_front_matter(p, {"status": "approved", "version": ver, "last_updated": today()})
        tokens.append(f"{fid}@{ver}#{file_fingerprint(p, root)}")
    row = f"| {args.gate} | {today()} | approved | {', '.join(tokens)} | \"{log_words(words)}\" |"
    state.write_text(state.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
    set_front_matter(state, {"last_updated": today()})
    lab = Lab(root)
    lab.run()
    errors = [f for f in lab.findings if f.severity == "error"]
    for f in errors:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    print(f"recorded {row}\nlab_check {len(errors)} error(s)")
    return 1 if errors else 0


def cmd_basis(args):
    lab = Lab(Path(args.root))
    lab.run()
    out = {}
    for fid in args.items:
        doc = lab.by_file_id.get(fid)
        if not doc or doc.type != "work-item":
            print(f"no work item {fid}", file=sys.stderr)
            return 1
        out[fid] = lab.basis(doc)
    for fid, b in out.items():
        print(f"{fid}: [{', '.join(b)}]")
    return 0


def cmd_jit(args):
    """Just-in-time readiness: may this item start now? Exit 0 READY, 1 NOT READY."""
    lab = Lab(Path(args.root))
    lab.run()
    doc = lab.by_file_id.get(args.item)
    if not doc or doc.type != "work-item":
        print(f"NOT READY {args.item}\n- no work item with this id")
        return 1
    reasons = []
    fm = doc.fm
    if doc.status != "approved":
        reasons.append(f"status is {doc.status} (must be approved) → /ai-lab:check-readiness {args.item}")
    if fm.get("execution") not in ("todo", "rejected"):
        reasons.append(f"execution is {fm.get('execution')} (must be todo, or rejected for rework)")
    rr = lab.records(args.item, "readiness")
    if not rr or rr[-1].fm.get("verdict") not in READY_VERDICTS:
        reasons.append(f"no PASS/CONCERNS readiness record → /ai-lab:check-readiness {args.item}")
    else:
        stale = lab.stale_basis(doc, rr[-1])
        if stale:
            reasons.append(f"linked artifacts changed since readiness ({', '.join(stale)}) → /ai-lab:check-readiness {args.item}")
    items = {d.fm.get("id"): d for d in lab.work_items()}
    for dep in fm.get("depends_on") or []:
        if isinstance(dep, str) and dep.startswith("WI-"):
            ex = items[dep].fm.get("execution") if dep in items else "missing"
            if ex != "accepted":
                reasons.append(f"dependency {dep} is {ex} (must be accepted)")
    own = [f for f in lab.findings if f.severity == "error" and f.where.split(":")[0] == doc.rel]
    reasons += [f"lab_check [{f.code}] {f.message}" for f in own]
    if reasons:
        print(f"NOT READY {args.item}\n" + "\n".join(f"- {r}" for r in reasons))
        return 1
    print(f"READY {args.item} — basis [{', '.join(lab.basis(doc))}]")
    return 0


def git_head(cwd: Path):
    import subprocess
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=cwd, capture_output=True, text=True)
        return out.stdout.strip() or None
    except OSError:
        return None


def append_log_row(state: Path, gate, decision, tokens, words):
    row = f"| {gate} | {today()} | {decision} | {', '.join(tokens) or '—'} | \"{log_words(words)}\" |"
    state.write_text(state.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
    set_front_matter(state, {"last_updated": today()})
    return row


def cmd_start_item(args):
    rc = cmd_jit(args)
    if rc != 0:
        print("not started", file=sys.stderr)
        return rc
    p = find_by_id(Path(args.root), args.item)
    fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
    upd = {"execution": "in-progress", "last_updated": today()}
    head = git_head(Path(args.root).resolve().parent.parent)
    if fm.get("execution") == "rejected" and fm.get("base_commit"):
        head = None  # rework keeps the first attempt's base, so the acceptance diff covers every attempt
    if head:
        upd["base_commit"] = head
    set_front_matter(p, upd)
    print(f"started {args.item}: execution in-progress" + (f", base_commit {head}" if head else ""))
    return 0


def cmd_accept_item(args):
    root = Path(args.root)
    words = (args.words or "").strip()
    if not words:
        print("refused: --words must quote the owner's answer", file=sys.stderr)
        return 1
    if args.decision not in ("accepted", "rejected"):
        print("refused: --decision is accepted or rejected", file=sys.stderr)
        return 1
    lab = Lab(root)
    lab.run()
    doc = lab.by_file_id.get(args.item)
    if not doc or doc.type != "work-item":
        print(f"refused: no work item {args.item}", file=sys.stderr)
        return 1
    problems = []
    if doc.fm.get("execution") != "delivered":
        problems.append(f"execution is {doc.fm.get('execution')}, must be delivered")
    ar = lab.records(args.item, "acceptance")
    ev = [d for d in lab.docs if d.type == "evidence" and d.fm.get("subject") == args.item]
    if not ev:
        problems.append("no evidence record (evidence/<WI>-<n>.md) — run /ai-lab:review-acceptance")
    if not ar:
        problems.append("no acceptance review record — run /ai-lab:review-acceptance")
    elif args.decision == "accepted" and ar[-1].fm.get("verdict") != "ACCEPT":
        problems.append(f"latest acceptance verdict is {ar[-1].fm.get('verdict')}; an item is accepted only on ACCEPT")
    if problems:
        print("refused:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
        return 1
    set_front_matter(doc.path, {"execution": args.decision, "last_updated": today()})
    row = append_log_row(root / "state.md", "ACCEPT", args.decision,
                         [f"{args.item}@{doc.fm.get('version')}"], words)
    print(f"recorded {row}")
    return 0


def cmd_reopen(args):
    root = Path(args.root)
    words = (args.words or "").strip()
    if not words:
        print("refused: --words must quote the owner's answer", file=sys.stderr)
        return 1
    if not find_by_id(root, args.cr):
        print(f"refused: change request {args.cr} not found — write it first", file=sys.stderr)
        return 1
    plan, problems = [], []
    for fid in [a for a in args.artifacts.split(",") if a]:
        p = find_by_id(root, fid)
        if not p:
            problems.append(f"{fid}: no artifact with this id")
            continue
        fm, _, _ = split_front_matter(p.read_text(encoding="utf-8"))
        ver = str(fm.get("version", ""))
        if fm.get("status") != "approved" or not VERSION_RE.match(ver):
            problems.append(f"{fid}: status {fm.get('status')} — only approved artifacts are reopened")
            continue
        if fm.get("type") == "work-item" and fm.get("execution") not in ("todo", "rejected"):
            problems.append(f"{fid}: execution {fm.get('execution')} — delivered or accepted work is not reopened; "
                            "plan the rework as a new item")
            continue
        plan.append((fid, p, f"{int(ver.split('.')[0]) + 1}.0"))
    if problems:
        print("refused:\n" + "\n".join(f"- {x}" for x in problems), file=sys.stderr)
        return 1
    for fid, p, nv in plan:
        set_front_matter(p, {"status": "draft", "version": nv, "last_updated": today()})
    row = append_log_row(root / "state.md", args.cr, "reopened", [f"{fid}@{nv}" for fid, _, nv in plan], words)
    print(f"recorded {row}")
    return 0


def cmd_team(args):
    root = Path(args.root)
    project = root.resolve().parent.parent
    state = root / "state.md"
    fm, _, _ = split_front_matter(state.read_text(encoding="utf-8")) if state.exists() else (None, "", 0)
    if not fm:
        print("ERROR state.md missing")
        return 1
    slug = fm.get("project", "")
    problems, agents = [], {}
    for a in sorted((project / ".claude" / "agents").glob(f"{slug}-*.md")):
        text = a.read_text(encoding="utf-8")
        afm, body, _ = split_front_matter(text)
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
            problems.append(f"{rel}: generated agents must not have the Agent tool")
        if "{{" in text:
            problems.append(f"{rel}: placeholders left")
        if "<!-- keep -->" not in text or "<!-- /keep -->" not in text:
            problems.append(f"{rel}: keep block missing")
    if not agents:
        problems.append(f".claude/agents/{slug}-*.md: no generated agent")
    sk = project / ".claude" / "skills" / f"{slug}-deliver" / "SKILL.md"
    if not sk.exists():
        problems.append(f"{os.path.relpath(sk)}: deliver skill missing")
    else:
        text = sk.read_text(encoding="utf-8")
        sfm, _, _ = split_front_matter(text)
        if not sfm or sfm.get("name") != f"{slug}-deliver":
            problems.append(f"{os.path.relpath(sk)}: name must be {slug}-deliver")
        if "{{" in text:
            problems.append(f"{os.path.relpath(sk)}: placeholders left")
        for ref in sorted(set(re.findall(rf"`({re.escape(slug)}-[a-z0-9-]+)`", text))):
            if ref != f"{slug}-deliver" and ref not in agents:
                problems.append(f"{os.path.relpath(sk)}: routes to '{ref}' but no such agent was generated")
        if "<!-- keep -->" not in text:
            problems.append(f"{os.path.relpath(sk)}: keep block missing")
    cm = project / "CLAUDE.md"
    if not cm.exists() or "<!-- ai-lab:begin -->" not in cm.read_text(encoding="utf-8"):
        problems.append("CLAUDE.md: AI LAB block missing")
    for x in problems:
        print(f"ERROR {x}")
    print(f"team: {len(agents)} agent(s) [{', '.join(sorted(agents))}], {len(problems)} error(s)")
    return 1 if problems else 0


def cmd_release_check(args):
    root = Path(args.root)
    lab = Lab(root)
    lab.run()
    items = {d.fm.get("id"): d for d in lab.work_items() if d.status != "superseded"}
    if args.items:
        scope = [x for x in args.items.split(",") if x]
    elif args.milestone:
        epics = set()
        for bl in (d for d in lab.docs if d.type == "backlog"):
            sec = next((x for x in bl.sections if x.level == 2 and x.title == "Epics"), None)
            for i in range(sec.start + 1, sec.end) if sec else []:
                line = bl.lines[i]
                ids = ID_RE.findall(line)
                if ids and ids[0].startswith("EP-") and args.milestone in ids:
                    epics.add(ids[0])
        scope = sorted(k for k, d in items.items() if d.fm.get("epic") in epics)
    else:
        scope = sorted(items)
    problems = []
    print("| Item | Execution | Acceptance | Evidence |\n|---|---|---|---|")
    for wi in scope:
        d = items.get(wi)
        if not d:
            problems.append(f"{wi}: no such (non-superseded) work item")
            continue
        ar = lab.records(wi, "acceptance")
        ev = [x for x in lab.docs if x.type == "evidence" and x.fm.get("subject") == wi]
        verdict = ar[-1].fm.get("verdict") if ar else "-"
        print(f"| {wi} | {d.fm.get('execution')} | {verdict} | {len(ev)} file(s) |")
        if d.fm.get("execution") != "accepted":
            problems.append(f"{wi}: execution is {d.fm.get('execution')}, must be accepted")
        elif verdict != "ACCEPT" or not ev:
            problems.append(f"{wi}: accepted without ACCEPT record and evidence")
    if not args.items and not args.milestone:
        deferred = lab.deferred_requirements()
        accepted = set()
        for wi in scope:
            if wi in items and items[wi].fm.get("execution") == "accepted":
                accepted.update(items[wi].fm.get("traces") or [])
        for id_ in sorted(k for k in lab.defs if prefix_of(k) == "R"):
            if id_ not in accepted and id_ not in deferred:
                problems.append(f"{id_}: no accepted item delivers it and it is not deferred")
    log = root / "deferred.md"
    untriaged = 0
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in split_row(line.strip())] if line.strip().startswith("|") else []
            if len(cells) >= 5 and not TABLE_SEP_RE.match(line) and cells[0].lower() != "date":
                if cells[-1].lower() in ("", "untriaged", "-", "—"):
                    untriaged += 1
    if untriaged:
        problems.append(f"deferred.md: {untriaged} untriaged finding(s) — triage each (WI later, RISK, CR, dropped)")
    errors = [f for f in lab.findings if f.severity == "error"]
    if errors:
        problems.append(f"lab_check: {len(errors)} error(s) — run check")
    for x in problems:
        print(f"- {x}")
    print(("NOT READY" if problems else "READY") + f" — {len(scope)} item(s) in scope")
    return 1 if problems else 0


def cmd_summary(args):
    root = Path(args.root)
    state = root / "state.md"
    if not state.exists():
        print("NO_LAB: docs/lab/state.md not found")
        return 0
    fm, body, _ = split_front_matter(state.read_text(encoding="utf-8"))
    print("## State")
    for k, v in (fm or {}).items():
        print(f"{k}: {', '.join(v) if isinstance(v, list) else v}")
    rows = [line for line in body.splitlines() if line.startswith(("| GATE", "| READY", "| ACCEPT", "| CR-", "| RETRO"))]
    print("\n## Last gate-log rows")
    print("\n".join(rows[-3:]) if rows else "(none)")
    lab = Lab(root)
    lab.run()
    errors = [f for f in lab.findings if f.severity == "error"]
    warnings = [f for f in lab.findings if f.severity == "warning"]
    print(f"\n## Integrity: {len(errors)} error(s), {len(warnings)} warning(s)")
    for f in errors[:20]:
        print(f"ERROR {f.where} [{f.code}] {f.message}")
    if len(errors) > 20:
        print(f"... {len(errors) - 20} more")
    for f in warnings[:10]:
        print(f"WARNING {f.where} [{f.code}] {f.message}")
    if len(warnings) > 10:
        print(f"... {len(warnings) - 10} more warnings")
    if lab.work_items():
        print("\n## Work items")
        cmd_items(argparse.Namespace(root=args.root, json=False))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lab_check.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="validate docs/lab")
    c.add_argument("--root", default="docs/lab")
    c.add_argument("--json", action="store_true")
    c.add_argument("--quiet", action="store_true", help="errors only")
    r = sub.add_parser("render", help="instantiate a template")
    r.add_argument("template")
    r.add_argument("--tier", required=True)
    r.add_argument("--profiles", default="")
    r.add_argument("--out")
    r.add_argument("--force", action="store_true")
    i = sub.add_parser("items", help="list work items")
    i.add_argument("--root", default="docs/lab")
    i.add_argument("--json", action="store_true")
    m = sub.add_parser("impact", help="transitive impact of IDs")
    m.add_argument("ids", nargs="+")
    m.add_argument("--root", default="docs/lab")
    m.add_argument("--json", action="store_true")
    n = sub.add_parser("next-id", help="next free ID for a prefix")
    n.add_argument("prefix", nargs="+", help="one or more prefixes, e.g. G R NFR")
    n.add_argument("--root", default="docs/lab")
    sm = sub.add_parser("summary", help="state + integrity + items, always exit 0")
    sm.add_argument("--root", default="docs/lab")
    st = sub.add_parser("set", help="set front-matter keys in a file")
    st.add_argument("file")
    st.add_argument("pairs", nargs="+", metavar="key=value")
    st.add_argument("--cr", help="change request authorising a status/version change on an approved file")
    og = sub.add_parser("open-gate", help="artifacts → in-review, state → awaiting-gate")
    og.add_argument("gate")
    og.add_argument("--artifacts", required=True, help="comma-separated artifact ids")
    og.add_argument("--root", default="docs/lab")
    g = sub.add_parser("gate", help="record the owner's gate decision")
    g.add_argument("gate")
    g.add_argument("--decision", required=True)
    g.add_argument("--artifacts", default="")
    g.add_argument("--words", required=True, help="the owner's answer, verbatim")
    g.add_argument("--next-phase")
    g.add_argument("--next-action")
    g.add_argument("--root", default="docs/lab")
    ai = sub.add_parser("approve-items", help="approve ready work items outside a phase gate")
    ai.add_argument("--items", required=True, help="comma-separated WI ids (a risk-flagged item alone)")
    ai.add_argument("--words", required=True, help="the owner's answer, verbatim")
    ai.add_argument("--gate", default="READY", help="gate-log label (default READY)")
    ai.add_argument("--root", default="docs/lab")
    b = sub.add_parser("basis", help="id@version of the artifacts work items rely on")
    b.add_argument("items", nargs="+")
    b.add_argument("--root", default="docs/lab")
    j = sub.add_parser("jit", help="may this item start now? exit 0 READY / 1 NOT READY")
    j.add_argument("item")
    j.add_argument("--root", default="docs/lab")
    si = sub.add_parser("start-item", help="JIT check, then execution in-progress + base_commit")
    si.add_argument("item")
    si.add_argument("--root", default="docs/lab")
    ac = sub.add_parser("accept-item", help="record the owner's acceptance decision")
    ac.add_argument("item")
    ac.add_argument("--decision", required=True, help="accepted | rejected")
    ac.add_argument("--words", required=True)
    ac.add_argument("--root", default="docs/lab")
    rl = sub.add_parser("release-check", help="is a release scope accepted, covered and triaged?")
    rl.add_argument("--items", default="")
    rl.add_argument("--milestone", default="")
    rl.add_argument("--root", default="docs/lab")
    tm = sub.add_parser("team", help="validate the generated execution team")
    tm.add_argument("--root", default="docs/lab")
    ro = sub.add_parser("reopen", help="change request: reopen approved artifacts (MAJOR bump, draft)")
    ro.add_argument("--cr", required=True)
    ro.add_argument("--artifacts", required=True)
    ro.add_argument("--words", required=True)
    ro.add_argument("--root", default="docs/lab")
    args = ap.parse_args(argv)
    try:
        return {"check": cmd_check, "render": cmd_render, "items": cmd_items,
                "impact": cmd_impact, "next-id": cmd_next_id, "summary": cmd_summary,
                "set": cmd_set, "open-gate": cmd_open_gate, "gate": cmd_gate,
                "approve-items": cmd_approve_items, "basis": cmd_basis, "jit": cmd_jit,
                "start-item": cmd_start_item, "accept-item": cmd_accept_item, "reopen": cmd_reopen,
                "team": cmd_team, "release-check": cmd_release_check}[args.cmd](args)
    except Exception as exc:  # noqa: BLE001
        print(f"lab_check internal error: {exc!r}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
