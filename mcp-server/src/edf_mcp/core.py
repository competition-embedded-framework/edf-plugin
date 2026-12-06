"""Deterministic checks of the Embedded Design Framework over a team's repository.

Pure Python + PyYAML. No network, no writes except `create_record` (and `report.render_report`). Every function takes the root
of the team's repository (the folder that holds `edf.yaml`) and returns plain dicts/lists, so the
same results can be served over MCP, printed by a CLI or asserted in tests.

What "deterministic" covers here: counting, matching IDs, checking that files and columns exist
and are filled. What it does NOT cover: whether a requirement is well written, whether a decision
is good, whether a phase is approved — those stay with the human reviewer. Items that need human
judgement are returned with result "manual".
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # bare Python: use the bundled pure-Python PyYAML
    from ._vendor import yaml

# --------------------------------------------------------------------------------------------
# Identifiers
# --------------------------------------------------------------------------------------------

PREFIXES = ("REQ", "FUN", "MOD", "INT", "DEC", "TST", "NC", "LL", "HAZ")
DEFAULT_WIDTH = {"REQ": 3, "FUN": 2, "MOD": 2, "INT": 2, "DEC": 3, "TST": 3, "NC": 3, "LL": 3, "HAZ": 3}
ID_RE = re.compile(r"\b(REQ|FUN|MOD|INT|DEC|TST|NC|LL|HAZ)-(\d+)((?:\.\d+)*)\b")

TEXT_SUFFIXES = {".md", ".csv", ".yaml", ".yml", ".txt", ".dbc", ".c", ".h", ".cpp", ".hpp",
                 ".py", ".ino", ".json", ".ioc", ".sh"}
SKIP_DIRS = {".git", "node_modules", "_history", "data", "build", ".venv", "venv", "__pycache__"}
MAX_FILE_BYTES = 2_000_000

PHASE_NAMES = {
    1: "Prerequisites",
    2: "Architecture and topology",
    3: "Hardware and firmware",
    4: "Software and HMI",
    5: "Power",
    6: "Validation",
    7: "Technical documentation",
}
PHASE_KEYS = {
    1: "1-prerequisites", 2: "2-architecture", 3: "3-hardware-firmware", 4: "4-software-hmi",
    5: "5-power", 6: "6-validation", 7: "7-documentation",
}
PHASE_DIRS = {
    1: "phase1-prerequisites", 2: "phase2-architecture", 3: "phase3-hardware-firmware",
    4: "phase4-software-hmi", 5: "phase5-power", 6: "phase6-validation", 7: "phase7-documentation",
}


def id_sort_key(ident: str):
    m = ID_RE.fullmatch(ident)
    if not m:
        return (ident, ())
    nums = [int(m.group(2))] + [int(x) for x in m.group(3).split(".") if x]
    return (m.group(1), tuple(nums))


def _norm(s) -> str:
    return (s or "").strip()


def _status(s) -> str:
    s = _norm(s).lower().replace("_", "-").replace(" ", "-")
    if s in ("pass", "passed", "approved", "ok", "aprovado"):
        return "pass"
    if s in ("fail", "failed", "reprovado", "failed-with-open-nc"):
        return "fail"
    if s in ("not-tested", "nottested", "not-ensaiado", "nao-ensaiado", "não-ensaiado"):
        return "not-tested"
    return s


# --------------------------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------------------------

@dataclass
class Project:
    root: Path
    config: dict = field(default_factory=dict)
    matrix: list[dict] = field(default_factory=list)
    matrix_path: Path | None = None
    files: list[Path] = field(default_factory=list)

    @property
    def safety_enabled(self) -> bool:
        return bool((self.config.get("safety_module") or {}).get("enabled"))


def _read_csv(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in rows
            if any((v or "").strip() for v in r.values())]


def _text_files(root: Path) -> list[Path]:
    out = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts[:-1]):
            continue
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
            try:
                if p.stat().st_size <= MAX_FILE_BYTES:
                    out.append(p)
            except OSError:
                pass
    return sorted(out)


def load_project(root: str | Path) -> Project:
    root = Path(root).resolve()
    cfg_path = root / "edf.yaml"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"No edf.yaml in {root}. Is this the root of an EDF project? (skill edf-start sets it up)")
    config = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    proj = Project(root=root, config=config)
    mp = root / "trace" / "traceability.csv"
    if mp.exists():
        proj.matrix_path = mp
        proj.matrix = [r for r in _read_csv(mp) if _norm(r.get("req_id"))]
    proj.files = _text_files(root)
    return proj


def _rel(proj: Project, p: Path) -> str:
    return p.relative_to(proj.root).as_posix()


def _find(proj: Project, folder: str, pattern: str) -> list[Path]:
    base = proj.root / folder
    if not base.exists():
        return []
    return sorted(p for p in base.rglob(pattern) if p.is_file())


# --------------------------------------------------------------------------------------------
# ID scanning
# --------------------------------------------------------------------------------------------

def scan_ids(proj: Project) -> dict:
    """Where each ID is defined and where it is referenced.

    Defined = first cell of a table row, a heading, a file name, or the first column of a CSV.
    Referenced = any other occurrence. A heuristic, stated as such in every report.
    """
    defined: dict[str, set[str]] = {}
    referenced: dict[str, set[str]] = {}

    def add(d, ident, where):
        d.setdefault(ident, set()).add(where)

    for p in proj.files:
        rel = _rel(proj, p)
        for m in ID_RE.finditer(p.name):
            add(defined, m.group(0), rel)
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        is_csv = p.suffix.lower() == ".csv"
        for line in text.splitlines():
            stripped = line.strip()
            first = None
            if is_csv:
                first = stripped.split(",", 1)[0].strip().strip('"')
            elif stripped.startswith("|"):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                first = cells[0] if cells else None
            elif stripped.startswith("#"):
                hm = ID_RE.search(stripped)
                first = hm.group(0) if hm else None
            for m in ID_RE.finditer(line):
                ident = m.group(0)
                if first and (first == ident or first.startswith(ident + " ")):
                    add(defined, ident, rel)
                else:
                    add(referenced, ident, rel)
    return {"defined": defined, "referenced": referenced}


def next_id(root: str | Path, prefix: str, parent: str | None = None) -> dict:
    """Next free ID for a prefix (IDs are never reused), or the next derived ID of a parent."""
    prefix = prefix.upper()
    if prefix not in PREFIXES:
        raise ValueError(f"Unknown prefix {prefix}. Use one of {', '.join(PREFIXES)}")
    proj = load_project(root)
    ids = scan_ids(proj)
    seen = set(ids["defined"]) | set(ids["referenced"])
    if parent:
        if not parent.startswith(prefix + "-"):
            raise ValueError(f"Parent {parent} is not a {prefix}")
        depth = parent.count(".") + 1
        children = [i for i in seen if i.startswith(parent + ".") and i.count(".") == depth]
        n = max((int(c.rsplit(".", 1)[1]) for c in children), default=0) + 1
        return {"id": f"{parent}.{n}", "existing_children": sorted(children, key=id_sort_key)}
    nums, width = [], DEFAULT_WIDTH[prefix]
    for i in seen:
        m = ID_RE.fullmatch(i)
        if m and m.group(1) == prefix and not m.group(3):
            nums.append(int(m.group(2)))
            width = max(width, len(m.group(2)))
    n = max(nums, default=0) + 1
    return {"id": f"{prefix}-{n:0{width}d}", "highest_existing": max(nums, default=0),
            "note": "Computed from every ID found in the repository; deleted items keep their numbers."}


# --------------------------------------------------------------------------------------------
# Project status
# --------------------------------------------------------------------------------------------

def current_phase(proj: Project) -> int:
    phases = proj.config.get("phases") or {}
    for n in range(1, 8):
        st = _norm((phases.get(PHASE_KEYS[n]) or {}).get("status")).lower()
        if st != "approved":
            return n
    return 7


def pending_decs(proj: Project) -> list[str]:
    """DEC files whose status is still proposed or provisional (not yet approved by a person)."""
    out = []
    for p in proj.files:
        if not re.match(r"DEC-\d+", p.name):
            continue
        t = p.read_text(encoding="utf-8", errors="replace").lower()
        m = re.search(r"\|\s*status\s*\|\s*([^|]+)\|", t)
        st = m.group(1) if m else ""
        if any(k in st for k in ("proposed", "provisional", "propost", "provis")):
            out.append(ID_RE.search(p.name).group(0))
    return sorted(set(out), key=id_sort_key)


def project_status(root: str | Path) -> dict:
    proj = load_project(root)
    cfg = proj.config
    phases = cfg.get("phases") or {}
    nc_files = [p for p in proj.files if re.match(r"NC-\d+", p.name)]
    open_ncs = []
    for p in nc_files:
        t = p.read_text(encoding="utf-8", errors="replace").lower()
        m = re.search(r"\|\s*status\s*\|\s*([^|]+)\|", t)
        if not m or "closed" not in m.group(1):
            open_ncs.append(ID_RE.search(p.name).group(0))
    return {
        "project": cfg.get("project", {}),
        "current_phase": current_phase(proj),
        "phases": {k: (v or {}).get("status", "not-started") for k, v in phases.items()},
        "requirements": len(proj.matrix),
        "open_ncs_from_files": sorted(open_ncs, key=id_sort_key),
        "open_ncs_in_edf_yaml": cfg.get("open_ncs", []),
        "provisional_decs": cfg.get("provisional_decs", []),
        "pending_decs_from_files": pending_decs(proj),
        "safety_module": cfg.get("safety_module", {"enabled": False}),
        "next_steps": cfg.get("next_steps", []),
    }


# --------------------------------------------------------------------------------------------
# Traceability audit
# --------------------------------------------------------------------------------------------

def _is_critical(row: dict) -> bool:
    pr = _norm(row.get("priority")).lower()
    sl = _norm(row.get("safety_level")).upper()
    return pr in ("high", "critical", "alta", "1") or sl in ("L1", "L2", "L3")


def trace_audit(root: str | Path, up_to_phase: int | None = None) -> dict:
    """Gaps in the traceability matrix, by the columns each phase must have filled."""
    proj = load_project(root)
    phase = up_to_phase or current_phase(proj)
    findings: list[dict] = []

    def f(kind, ids, why):
        if ids:
            findings.append({"check": kind, "count": len(ids), "ids": sorted(ids, key=id_sort_key), "why": why})

    if proj.matrix_path is None:
        return {"error": "trace/traceability.csv not found", "phase_considered": phase}

    rows = proj.matrix
    req_ids = [r["req_id"] for r in rows]
    dup = sorted({i for i in req_ids if req_ids.count(i) > 1})
    f("duplicate_req_rows", dup, "Each requirement has exactly one row.")
    bad = [i for i in req_ids if not ID_RE.fullmatch(i) or not i.startswith("REQ-")]
    f("malformed_ids", bad, "IDs follow REQ-nnn or REQ-nnn.n.")
    derived_orphans = [i for i in req_ids if "." in i and i.rsplit(".", 1)[0] not in req_ids]
    f("derived_without_parent", derived_orphans, "A derived requirement keeps its parent's ID as prefix.")

    f("missing_origin", [r["req_id"] for r in rows if not _norm(r.get("origin"))],
      "Phase 1: every requirement has an origin (DPR section, rule item or user).")
    f("missing_planned_method", [r["req_id"] for r in rows if not _norm(r.get("planned_method"))],
      "Phase 1: verification method chosen when the requirement is written.")
    methods = {"inspection", "analysis", "demonstration", "test"}
    f("unknown_method", [r["req_id"] for r in rows if _norm(r.get("planned_method"))
                         and not set(re.split(r"[ ,;/+]+", _norm(r.get("planned_method")).lower())) <= methods],
      "Methods are inspection, analysis, demonstration or test.")

    if phase >= 2:
        f("missing_allocation", [r["req_id"] for r in rows if not any(_norm(r.get(c)) for c in
                                 ("allocation_fun", "allocation_mod", "allocation_int"))],
          "Phase 2: every requirement allocated to a FUN, MOD or INT.")
    if phase >= 3:
        f("missing_design_item", [r["req_id"] for r in rows if _norm(r.get("allocation_mod"))
                                  and not _norm(r.get("design_item"))],
          "Phases 3-5: requirements allocated to built modules point to the design item.")
    if phase >= 6:
        f("missing_verification", [r["req_id"] for r in rows if not _norm(r.get("verification_tst"))
                                   and _status(r.get("status")) != "not-tested"],
          "Phase 6: every requirement has a test, or is 'not tested' with justification.")
        f("not_tested_without_justification",
          [r["req_id"] for r in rows if _status(r.get("status")) == "not-tested" and not _norm(r.get("notes"))],
          "A requirement not tested needs a recorded justification (notes column).")
        f("missing_status", [r["req_id"] for r in rows if _status(r.get("status")) not in
                             ("pass", "fail", "not-tested")],
          "Phase 6: status is pass, fail or not-tested.")
        f("critical_not_passed", [r["req_id"] for r in rows if _is_critical(r)
                                  and _status(r.get("status")) != "pass"],
          "Every critical requirement must pass before closing Phase 6.")

    ids = scan_ids(proj)
    defined = set(ids["defined"])
    unknown = [i for i in ids["referenced"] if i not in defined and not i.startswith("REQ-")]
    unknown += [i for i in ids["referenced"] if i.startswith("REQ-") and i not in req_ids and i not in defined]
    f("references_to_undefined_ids", sorted(set(unknown)),
      "Referenced somewhere but defined nowhere (heuristic: definitions are table first cells, headings, "
      "file names, first CSV column).")

    tst_refs = {m.group(0) for r in rows for m in ID_RE.finditer(r.get("verification_tst", ""))}
    for p in _find(proj, PHASE_DIRS[6], "DVPR*.csv"):
        tst_refs |= {d["tst_id"] for d in _read_csv(p) if _norm(d.get("tst_id")) and ID_RE.search(d.get("reqs", ""))}
    defined_tsts = {i for i in defined if i.startswith("TST-")}
    f("orphan_tests", sorted(defined_tsts - tst_refs) if phase >= 3 else [],
      "Every test points back to a requirement in the matrix.")

    return {
        "phase_considered": phase,
        "requirements": len(rows),
        "critical_requirements": sum(1 for r in rows if _is_critical(r)),
        "findings": findings,
        "clean": not findings,
        "note": "Counts are deterministic; whether each requirement is well written is for the reviewer.",
    }


# --------------------------------------------------------------------------------------------
# Coverage (DVP&R)
# --------------------------------------------------------------------------------------------

def coverage(root: str | Path) -> dict:
    proj = load_project(root)
    rows = proj.matrix
    total = len(rows)
    crit = [r for r in rows if _is_critical(r)]
    verified = [r for r in rows if _status(r.get("status")) in ("pass", "fail")]
    passed = [r for r in rows if _status(r.get("status")) == "pass"]
    crit_verified = [r for r in crit if _status(r.get("status")) in ("pass", "fail")]
    crit_passed = [r for r in crit if _status(r.get("status")) == "pass"]

    def pct(a, b):
        return round(100.0 * a / b, 1) if b else None

    dvpr = []
    dvpr_files = _find(proj, PHASE_DIRS[6], "DVPR*.csv")
    for p in dvpr_files:
        dvpr += _read_csv(p)
    runs = [d for d in dvpr if _norm(d.get("tst_id"))]
    return {
        "requirements": total,
        "verified": len(verified), "verified_pct": pct(len(verified), total),
        "passed": len(passed), "passed_pct": pct(len(passed), total),
        "failed": [r["req_id"] for r in rows if _status(r.get("status")) == "fail"],
        "not_tested": [r["req_id"] for r in rows if _status(r.get("status")) == "not-tested"],
        "critical": len(crit),
        "critical_verified": len(crit_verified), "critical_verified_pct": pct(len(crit_verified), len(crit)),
        "critical_passed": len(crit_passed),
        "dvpr_files": [_rel(proj, p) for p in dvpr_files],
        "dvpr_tests": len(runs),
        "dvpr_executed": sum(1 for d in runs if _norm(d.get("execution_date"))),
        "dvpr_failed": [d["tst_id"] for d in runs if _status(d.get("status")) == "fail"],
        "definition": "critical = priority high/critical in the matrix or safety level L1-L3",
    }


# --------------------------------------------------------------------------------------------
# Safety module
# --------------------------------------------------------------------------------------------

def safety_level(s: int, e: int, c: int, rule_item: bool = False) -> str:
    """Level from the safety module's table (method §3). S, E, C in 1..3."""
    for name, v in (("S", s), ("E", e), ("C", c)):
        if v not in (1, 2, 3):
            raise ValueError(f"{name} must be 1, 2 or 3")
    order = ["QM", "L1", "L2", "L3"]
    if s == 3:
        lvl = 2 + (1 if (e == 3 and c == 3) else 0) - (1 if (e == 1 and c == 1) else 0)
    elif s == 2:
        lvl = 1 + (1 if (e == 3 and c == 3) else 0) - (1 if (e == 1 and c == 1) else 0)
    else:
        lvl = 0
    if rule_item:
        lvl = max(lvl, 2)
    return order[lvl]


def safety_audit(root: str | Path) -> dict:
    proj = load_project(root)
    if not proj.safety_enabled:
        return {"enabled": False, "note": "Safety module is not enabled in edf.yaml."}
    findings = []

    def f(kind, ids, why):
        if ids:
            findings.append({"check": kind, "count": len(ids), "ids": sorted(set(ids), key=id_sort_key), "why": why})

    sm = proj.config.get("safety_module") or {}
    if not _norm(sm.get("safety_reviewer")):
        findings.append({"check": "no_safety_reviewer", "count": 1, "ids": [],
                         "why": "Name the safety reviewer in edf.yaml, or write 'self-review' and record "
                                "that choice in the DEC that enabled the module."})

    log_path = proj.root / "safety" / "hazard-log.csv"
    hazards = [h for h in _read_csv(log_path) if _norm(h.get("haz_id"))] if log_path.exists() else []
    if not hazards:
        findings.append({"check": "empty_hazard_log", "count": 1, "ids": [],
                         "why": "Hazard analysis comes before safety requirements (safety/hazard-log.csv)."})

    req_by_id = {r["req_id"]: r for r in proj.matrix}
    wrong_level, missing = [], {k: [] for k in ("goal", "safe_state", "reqs", "tests", "rating")}
    for h in hazards:
        hid = h["haz_id"]
        try:
            calc = safety_level(int(h.get("S") or 0), int(h.get("E") or 0), int(h.get("C") or 0),
                                bool(_norm(h.get("rule_item"))))
        except (ValueError, TypeError):
            missing["rating"].append(hid)
            continue
        order = ["QM", "L1", "L2", "L3"]
        recorded = _norm(h.get("level")).upper()
        if recorded not in order:
            recorded = ""
        if not recorded or order.index(recorded) < order.index(calc):
            wrong_level.append(f"{hid} (recorded {recorded or 'none'}, table gives {calc})")
        lvl = max(recorded or "QM", calc, key=order.index)   # never below the table
        if lvl == "QM":
            continue
        if not _norm(h.get("safety_goal")):
            missing["goal"].append(hid)
        if not _norm(h.get("safe_state")):
            missing["safe_state"].append(hid)
        reqs = [m.group(0) for m in ID_RE.finditer(h.get("reqs", "")) if m.group(1) == "REQ"]
        if not reqs and _status(h.get("status")) != "justified":
            missing["reqs"].append(hid)
        if not [m for m in ID_RE.finditer(h.get("tests", "")) if m.group(1) == "TST"]:
            missing["tests"].append(hid)

    if wrong_level:
        findings.append({"check": "level_below_table", "count": len(wrong_level), "ids": wrong_level,
                         "why": "Level missing or lower than the S/E/C table (a rule item is at least L2). "
                                "Raising a level above the table is allowed."})
    f("hazard_without_rating", missing["rating"], "S, E and C must each be 1-3.")
    f("hazard_without_safety_goal", missing["goal"], "Every L1+ hazard has a safety goal.")
    f("hazard_without_safe_state", missing["safe_state"], "Every L1+ hazard has a safe state.")
    f("hazard_without_requirements", missing["reqs"], "Every L1+ hazard is covered by safety requirements.")
    f("hazard_without_tests", missing["tests"], "Every L1+ hazard has tests (incl. fault injection).")

    safety_reqs = [r for r in proj.matrix if _norm(r.get("safety_level")).upper() in ("L1", "L2", "L3")]
    f("safety_req_not_tested",
      [r["req_id"] for r in safety_reqs if not _norm(r.get("verification_tst"))],
      "Every safety requirement is verified by test.")
    f("safety_req_method_not_test",
      [r["req_id"] for r in safety_reqs if _norm(r.get("safety_level")).upper() in ("L2", "L3")
       and "test" not in _norm(r.get("planned_method")).lower()],
      "L2/L3 safety requirements need 'test' among their methods.")
    f("safety_req_without_hazard",
      [r["req_id"] for r in safety_reqs if not any(r["req_id"] in h.get("reqs", "") for h in hazards)],
      "Every safety requirement traces back to a hazard.")
    f("hazard_points_to_unknown_req",
      [m.group(0) for h in hazards for m in ID_RE.finditer(h.get("reqs", ""))
       if m.group(1) == "REQ" and m.group(0) not in req_by_id],
      "Requirements cited in the hazard log must exist in the matrix.")

    return {"enabled": True, "hazards": len(hazards),
            "hazards_by_level": {lv: sum(1 for h in hazards if _norm(h.get("level")).upper() == lv)
                                 for lv in ("QM", "L1", "L2", "L3")},
            "safety_requirements": len(safety_reqs), "findings": findings, "clean": not findings,
            "note": "These checks find gaps; they never establish that a system is safe. "
                    "A person (the safety reviewer in edf.yaml) signs off."}


# --------------------------------------------------------------------------------------------
# Transition criterion
# --------------------------------------------------------------------------------------------

def _item(criterion, result, detail=""):
    return {"criterion": criterion, "result": result, "detail": detail}


def _exists(proj, folder, *patterns):
    hits = []
    for pat in patterns:
        hits += _find(proj, folder, pat)
    return [_rel(proj, h) for h in hits]


def check_transition(root: str | Path, phase: int | None = None) -> dict:
    """Deterministic part of a phase's transition criterion; judgement items marked 'manual'."""
    proj = load_project(root)
    phase = phase or current_phase(proj)
    if phase not in PHASE_NAMES:
        raise ValueError("phase must be 1..7")
    items: list[dict] = []
    d = PHASE_DIRS[phase]

    def need(criterion, folder, *patterns):
        hits = _exists(proj, folder, *patterns)
        items.append(_item(criterion, "ok" if hits else "missing", ", ".join(hits) or f"nothing in {folder}/"))
        return hits

    audit = trace_audit(root, up_to_phase=phase)
    by_check = {f["check"]: f for f in audit.get("findings", [])}

    def trace(criterion, *checks):
        bad = [by_check[c] for c in checks if c in by_check]
        if bad:
            items.append(_item(criterion, "fail", "; ".join(f"{b['check']}: {', '.join(b['ids'][:12])}"
                                                            + (" ..." if b["count"] > 12 else "") for b in bad)))
        else:
            items.append(_item(criterion, "ok"))

    if phase == 1:
        need("DPR exists", d, "DPR*.md")
        items.append(_item("Traceability matrix exists", "ok" if proj.matrix_path else "missing",
                           "trace/traceability.csv"))
        trace("Every requirement has origin and a valid planned method",
              "missing_origin", "missing_planned_method", "unknown_method", "duplicate_req_rows", "malformed_ids")
        for m in ("Weights and scores recorded; threshold justified; sensitivity done",
                  "Every variable parameter has a source; preliminary values have a revision condition",
                  "Mission profile consistent with the team's calendar",
                  "Robustness matrix: every sector with codes",
                  "User-interface requirements validated with the users",
                  "Regulatory list at current versions; conflicts resolved; re-checked after the last new REQ",
                  "Four writing rules met by every requirement"):
            items.append(_item(m, "manual"))
    elif phase == 2:
        need("DAT exists", d, "DAT*.md")
        ints = need("Interface table exists", d, "interfaces*.csv")
        need("Data dictionary exists", d, "data-dictionary*.csv", "*.dbc")
        trace("No requirement without allocation", "missing_allocation")
        if ints:
            rows = []
            for p in ints:
                rows += _read_csv(proj.root / p)
            incomplete = [r.get("int_id", "?") for r in rows if _norm(r.get("int_id")) and not all(
                _norm(r.get(c)) for c in ("origin", "destination", "owner"))]
            items.append(_item("Every interface has origin, destination and owner",
                               "fail" if incomplete else "ok", ", ".join(incomplete)))
        decs = [p for p in proj.files if re.match(r"DEC-\d+", p.name)]
        items.append(_item("At least one DEC recorded", "ok" if decs else "missing",
                           f"{len(decs)} DEC files"))
        for m in ("At least two architecture alternatives evaluated; equal-weights check done",
                  "Every module with sector and inherited robustness requirements",
                  "Time base defined, including absolute time at boot",
                  "Every technical budget with the minimum margin for its maturity",
                  "Every pending item with owner and deadline"):
            items.append(_item(m, "manual"))
    elif phase == 3:
        boms = need("BOM per module", d, "BOM*.csv")
        need("Bring-up log per module", d, "bringup*.md", "bring-up*.md")
        need("Module verification report", d, "module-verification*.md")
        if boms:
            rows = []
            for p in boms:
                rows += _read_csv(proj.root / p)
            untraced = [r.get("designator") or r.get("item", "?") for r in rows
                        if not _norm(r.get("traceability_req_int"))]
            no_pn = [r.get("designator") or r.get("item", "?") for r in rows if not _norm(r.get("manufacturer_pn"))]
            items.append(_item("Every BOM item traces to a REQ or INT", "fail" if untraced else "ok",
                               ", ".join(untraced[:20])))
            items.append(_item("Every BOM item has a manufacturer part number", "fail" if no_pn else "ok",
                               ", ".join(no_pn[:20])))
        trace("Requirements allocated to modules point to a design item", "missing_design_item")
        for m in ("Schematic inspection review recorded", "Fabrication files generated from an identified repo version",
                  "Firmware release numbered and tagged; README lets a newcomer build and flash",
                  "Every REQ allocated to the module verified or with an open NC"):
            items.append(_item(m, "manual"))
    elif phase == 4:
        need("Scenarios", d, "scenarios*.md")
        need("Data format specification", d, "data-format*.md")
        need("Verification and evaluation report", d, "evaluation*.md")
        for m in ("Every DPR interface requirement covered by a scenario",
                  "Driver HMI approved by the driver in a recorded evaluation",
                  "Receiving software installed by a member who did not develop it, with the README only",
                  "Data format consistent with the current data dictionary",
                  "Analysis routine processes the reference files without error",
                  "Latency and refresh within requirements; critical problems solved"):
            items.append(_item(m, "manual"))
    elif phase == 5:
        inv = need("Load inventory", d, "load-inventory*.csv")
        need("Wire and connector list", d, "wire-list*.csv")
        need("Calculation memo", d, "calculation-memo*.md")
        if inv:
            rows = []
            for p in inv:
                rows += _read_csv(proj.root / p)
            no_origin = [r.get("load", "?") for r in rows if _norm(r.get("load")) and not _norm(r.get("value_origin"))]
            measured = sum(1 for r in rows if "measur" in _norm(r.get("value_origin")).lower())
            items.append(_item("Every load has the origin of its value", "fail" if no_origin else "ok",
                               ", ".join(no_origin)))
            items.append(_item("Share of loads measured", "info", f"{measured}/{len(rows)}"))
        for m in ("Rule items met per the compliance list", "Wire list matches the harness as built",
                  "All branches coordinated (I_B <= I_n <= I_Z); autonomy above the reference scenario with margin",
                  "No pending item affecting safety"):
            items.append(_item(m, "manual"))
    elif phase == 6:
        need("DVP&R", d, "DVPR*.csv")
        need("Validation report", d, "validation-report*.md")
        trace("Every requirement has a result or a justification",
              "missing_verification", "not_tested_without_justification", "missing_status")
        trace("Every critical requirement passed", "critical_not_passed")
        st = project_status(root)
        items.append(_item("NCs closed or accepted by DEC", "fail" if st["open_ncs_from_files"] else "ok",
                           ", ".join(st["open_ncs_from_files"])))
        items.append(_item("Raw data preserved and referenced from the records", "manual"))
    elif phase == 7:
        need("Baseline record", d, "baseline*.md")
        need("Technical manual", d, "manual*.md")
        need("Onboarding guide", d, "onboarding*.md")
        need("Transmissibility test", d, "transmissibility*.md")
        lls = [p for p in proj.files if re.match(r"LL-\d+", p.name)]
        items.append(_item("Lessons learned recorded", "ok" if lls else "missing", f"{len(lls)} LL files"))
        trace("Final traceability matrix complete", "missing_origin", "missing_allocation",
              "missing_verification", "missing_status")
        for m in ("Baseline tagged in the repository",
                  "Manual and onboarding guide tested by members who did not write them",
                  "edf.yaml lists the inputs for the next cycle"):
            items.append(_item(m, "manual"))

    reviews = [p for p in _find(proj, "reviews", "*.md") if re.search(rf"phase[-_ ]?{phase}\b", p.name, re.I)]
    items.append(_item("Phase review record", "ok" if reviews else "missing",
                       ", ".join(_rel(proj, r) for r in reviews) or f"expected reviews/phase{phase}-*.md"))
    pend = pending_decs(proj)
    items.append(_item("Proposed or provisional DECs approved, changed or superseded by a person",
                       "manual" if pend else "ok", ", ".join(pend)))
    items.append(_item("Review by a person (recommended: not an author; else self-review noted in the tailoring DEC); "
                       "result recorded by the reviewer", "manual"))

    safety = None
    if proj.safety_enabled:
        safety = safety_audit(root)
        items.append(_item("Safety module: audit clean", "ok" if safety["clean"] else "fail",
                           "; ".join(f"{x['check']} ({x['count']})" for x in safety["findings"])))
        items.append(_item("Safety module: reviewed by the safety reviewer in edf.yaml", "manual"))

    counts = {k: sum(1 for i in items if i["result"] == k) for k in ("ok", "missing", "fail", "manual", "info")}
    return {"phase": phase, "phase_name": PHASE_NAMES[phase], "items": items, "counts": counts,
            "deterministic_items_pass": counts["missing"] == 0 and counts["fail"] == 0,
            "note": "Only the reviewer can approve the phase. 'manual' items need human judgement."}


# --------------------------------------------------------------------------------------------
# Writing records
# --------------------------------------------------------------------------------------------

RECORD_FOLDERS = {"DEC": "records", "NC": "records", "LL": "records", "TST": "records"}


def create_record(root: str | Path, kind: str, title: str, templates_dir: str | Path) -> dict:
    """Create a DEC/NC/LL/TST file from the template with the next free ID. Never overwrites."""
    kind = kind.upper()
    if kind not in RECORD_FOLDERS:
        raise ValueError("kind must be DEC, NC, LL or TST")
    title = " ".join(title.split())
    if not title:
        raise ValueError("title is required")
    tpl = Path(templates_dir) / "records" / f"{kind}.md"
    text = tpl.read_text(encoding="utf-8")
    new = next_id(root, kind)["id"]
    text = re.sub(rf"^# {kind}-nnn — \[[^\]]*\]", f"# {new} — {title}", text, count=1, flags=re.M)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:50]
    folder = Path(root).resolve() / RECORD_FOLDERS[kind]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{new}-{slug}.md"
    if path.exists():
        raise FileExistsError(path)
    path.write_text(text, encoding="utf-8")
    return {"id": new, "path": path.relative_to(Path(root).resolve()).as_posix()}
