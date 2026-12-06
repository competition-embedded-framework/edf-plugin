"""Spreadsheets in and out of the traceability matrix, with no dependencies.

- import_matrix: read a team's own requirement list (XLSX or CSV, any column names in English or
  Portuguese), map its columns to trace/traceability.csv and either preview (default) or write.
  It never overwrites an existing requirement unless asked, and never changes a filled cell
  that the spreadsheet leaves empty.
- export_matrix: write the matrix as an XLSX with the audit's gaps highlighted (for judges,
  advisors or a team that prefers Excel / Google Sheets). The CSV stays the source of truth.

XLSX is read and written with zipfile + xml (Office Open XML, the minimum needed).
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape as _x

from . import core

STANDARD_COLUMNS = ["req_id", "title", "family", "safety_level", "priority", "version", "origin",
                    "planned_method", "allocation_fun", "allocation_mod", "allocation_int", "design_item",
                    "verification_tst", "result", "evidence", "status", "notes"]

SYNONYMS = {
    "req_id": ["id", "req", "req id", "id req", "id requisito", "requisito id", "codigo", "cod",
               "identificador", "requirement id", "numero"],
    "title": ["titulo", "title", "requisito", "requirement", "descricao", "description", "nome", "name",
              "texto", "text", "enunciado"],
    "family": ["familia", "family", "categoria", "category", "tipo", "type", "grupo", "group"],
    "safety_level": ["nivel de seguranca", "safety level", "seguranca", "safety", "nivel seguranca"],
    "priority": ["prioridade", "priority", "criticidade", "importancia"],
    "version": ["versao", "version", "rev", "revisao", "revision"],
    "origin": ["origem", "origin", "fonte", "source", "referencia", "reference", "regulamento", "rule",
               "item do regulamento", "rule item"],
    "planned_method": ["metodo", "method", "metodo de verificacao", "verification method", "metodo previsto",
                       "planned method"],
    "allocation_fun": ["funcao", "function", "fun", "alocacao funcao"],
    "allocation_mod": ["modulo", "module", "mod", "subsistema", "subsystem", "alocacao", "allocation",
                       "alocacao modulo"],
    "allocation_int": ["interface", "int", "alocacao interface"],
    "design_item": ["item de projeto", "design item", "componente", "component", "implementacao"],
    "verification_tst": ["ensaio", "teste", "test", "tst", "verificacao", "verification", "id ensaio", "id teste"],
    "result": ["resultado", "result", "valor medido", "measured", "medicao"],
    "evidence": ["evidencia", "evidence", "prova", "link"],
    "status": ["status", "situacao", "estado", "state"],
    "notes": ["notas", "nota", "observacoes", "observacao", "obs", "notes", "note", "comentarios", "comments"],
}

METHOD_WORDS = {"ensaio": "test", "teste": "test", "testes": "test", "inspecao": "inspection",
                "analise": "analysis", "demonstracao": "demonstration"}
STATUS_WORDS = {"aprovado": "pass", "passou": "pass", "ok": "pass", "reprovado": "fail", "falhou": "fail",
                "nao testado": "not-tested", "nao ensaiado": "not-tested", "pendente": ""}


def _key(text: str) -> str:
    t = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().lower()
    t = t.replace("_", " ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


_LOOKUP = {}
for _col, _words in SYNONYMS.items():
    _LOOKUP[_key(_col)] = _col
    for _w in _words:
        _LOOKUP.setdefault(_key(_w), _col)


def map_headers(headers: list[str]) -> tuple[dict, list]:
    """{source header: matrix column}, [unmapped headers]. First match of each column wins."""
    mapping, used, unmapped = {}, set(), []
    for h in headers:
        col = _LOOKUP.get(_key(h))
        if col and col not in used:
            mapping[h] = col
            used.add(col)
        elif _key(h):
            unmapped.append(h)
    return mapping, unmapped


# --------------------------------------------------------------------------------------------
# Reading
# --------------------------------------------------------------------------------------------

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships"}


def _col_index(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _cell_text(v: str) -> str:
    if re.fullmatch(r"-?\d+\.0", v):
        return v[:-2]
    return v


def read_xlsx(path: Path, sheet: str = "") -> tuple[list[list[str]], list[str]]:
    """(rows of the chosen sheet, all sheet names). Values as text; formulas give their cached value."""
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = {r.get("Id"): r.get("Target") for r in rels.findall("rel:Relationship", NS)}
        sheets = [(s.get("name"), target[s.get(f"{{{NS['r']}}}id")]) for s in wb.find("m:sheets", NS)]
        names = [n for n, _ in sheets]
        chosen = next((t for n, t in sheets if n == sheet), None) if sheet else sheets[0][1]
        if chosen is None:
            raise ValueError(f"No sheet named {sheet!r}. Sheets: {', '.join(names)}")
        chosen = chosen.lstrip("/")
        chosen = chosen if chosen.startswith("xl/") else "xl/" + chosen
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
        root = ET.fromstring(z.read(chosen))
    rows = []
    for row in root.iter(f"{{{NS['m']}}}row"):
        vals: dict[int, str] = {}
        for i, c in enumerate(row.findall("m:c", NS)):
            idx = _col_index(c.get("r")) if c.get("r") else i
            kind = c.get("t")
            if kind == "inlineStr":
                text = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
            else:
                v = c.find("m:v", NS)
                text = v.text if v is not None and v.text is not None else ""
                if kind == "s" and text:
                    text = shared[int(text)]
                elif kind == "b":
                    text = "TRUE" if text == "1" else "FALSE"
                else:
                    text = _cell_text(text)
            vals[idx] = text.strip()
        if vals:
            rows.append([vals.get(i, "") for i in range(max(vals) + 1)])
    return rows, names


def read_csv_any(path: Path) -> list[list[str]]:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    first = text.split("\n", 1)[0]
    delim = max((",", ";", "\t"), key=first.count)
    return [[c.strip() for c in r] for r in csv.reader(io.StringIO(text), delimiter=delim)]


def read_table(path: Path, sheet: str = "") -> tuple[list[str], list[list[str]], list[str]]:
    """(header, data rows, sheet names). The header is the first row with at least two filled cells."""
    if path.suffix.lower() in (".xlsx", ".xlsm"):
        rows, names = read_xlsx(path, sheet)
    elif path.suffix.lower() in (".csv", ".tsv", ".txt"):
        rows, names = read_csv_any(path), []
    else:
        raise ValueError("Use an .xlsx or .csv file (in Google Sheets: File → Download → .xlsx or .csv).")
    start = next((i for i, r in enumerate(rows) if sum(1 for c in r if c) >= 2), None)
    if start is None:
        raise ValueError("The sheet has no header row.")
    header = rows[start]
    data = [r + [""] * (len(header) - len(r)) for r in rows[start + 1:] if any(r)]
    return header, data, names


# --------------------------------------------------------------------------------------------
# Import
# --------------------------------------------------------------------------------------------

def _clean(col: str, value: str) -> str:
    v = (value or "").strip()
    if col == "planned_method" and v:
        parts = [METHOD_WORDS.get(_key(p), p.strip().lower()) for p in re.split(r"[,;/+]| e | and ", v) if p.strip()]
        return ", ".join(dict.fromkeys(parts))
    if col == "status" and v:
        return STATUS_WORDS.get(_key(v), v)
    if col == "req_id":
        return v.upper().replace(" ", "")
    return v


def import_matrix(root, source, sheet: str = "", apply: bool = False, overwrite: bool = False,
                  renumber: bool = False) -> dict:
    """Map a spreadsheet onto trace/traceability.csv. Preview unless apply=True."""
    root = Path(root).resolve()
    proj = core.load_project(root)
    src = Path(source)
    if not src.is_absolute():
        src = root / src
    if not src.is_file():
        raise FileNotFoundError(f"No file {src}")
    header, data, sheets = read_table(src, sheet)
    mapping, unmapped = map_headers(header)
    if "req_id" not in mapping.values():
        raise ValueError("No ID column found. Name it 'ID' or 'req_id' (or tell which column holds the IDs). "
                         f"Columns read: {', '.join(header)}")

    idx = {col: header.index(h) for h, col in mapping.items()}
    existing = {r["req_id"]: r for r in proj.matrix}
    next_n = int(core.next_id(root, "REQ")["id"].split("-")[1]) if renumber else 0
    width = len(core.next_id(root, "REQ")["id"].split("-")[1]) if renumber else 3
    new, updated, skipped_existing, invalid, empty_id, renumbered = [], [], [], [], 0, []
    for raw in data:
        row = {col: _clean(col, raw[i] if i < len(raw) else "") for col, i in idx.items()}
        rid = row.get("req_id", "")
        if not rid:
            if any(row.values()):
                empty_id += 1
            continue
        if not (core.ID_RE.fullmatch(rid) and rid.startswith("REQ-")):
            if not renumber:
                invalid.append(rid)
                continue
            new_id = f"REQ-{next_n:0{width}d}"
            next_n += 1
            renumbered.append(f"{rid} → {new_id}")
            row["notes"] = "; ".join(x for x in (row.get("notes"), f"imported as {rid}") if x)
            rid = row["req_id"] = new_id
        if rid in existing:
            if overwrite:
                changes = {c: v for c, v in row.items() if v and v != existing[rid].get(c, "")}
                if changes:
                    updated.append((rid, changes))
            else:
                skipped_existing.append(rid)
            continue
        if rid in (r["req_id"] for r in new):
            invalid.append(f"{rid} (repeated)")
            continue
        new.append(row)

    result = {
        "source": src.name, "sheets": sheets, "sheet_used": sheet or (sheets[0] if sheets else ""),
        "column_mapping": mapping, "unmapped_columns": unmapped,
        "rows_read": len(data), "new_requirements": len(new),
        "updated_requirements": [r for r, _ in updated],
        "skipped_existing": skipped_existing, "invalid_ids": invalid, "rows_without_id": empty_id,
        "renumbered": renumbered,
        "preview": [{c: r.get(c, "") for c in ("req_id", "title", "origin", "planned_method", "allocation_mod")}
                    for r in new[:5]],
        "applied": False,
    }
    hints = []
    if unmapped:
        hints.append("Unmapped columns are ignored; rename them or put their content in 'notes' if it matters.")
    if invalid and not renumber:
        hints.append("IDs not in the REQ-nnn form were skipped; renumber=True gives them new REQ IDs "
                     "and keeps the old one in 'notes'.")
    if skipped_existing:
        hints.append("Requirements already in the matrix were kept as they are; overwrite=True fills them "
                     "with the spreadsheet's non-empty values.")
    result["hints"] = hints

    if not apply:
        result["note"] = "Preview only: nothing was written. Show it to the team; apply=True writes the matrix."
        return result

    path = proj.matrix_path or root / "trace" / "traceability.csv"
    if proj.matrix_path:
        text = path.read_text(encoding="utf-8-sig")
        cols = next(csv.reader(io.StringIO(text)), []) or list(STANDARD_COLUMNS)
        cols = [c.strip() for c in cols]
        all_rows = list(csv.DictReader(io.StringIO(text)))
        all_rows = [{(k or "").strip(): v for k, v in r.items()} for r in all_rows]
    else:
        cols, all_rows = list(STANDARD_COLUMNS), []
    cols += [c for c in STANDARD_COLUMNS if c not in cols]
    upd = dict(updated)
    for r in all_rows:
        rid = (r.get("req_id") or "").strip()
        if rid in upd:
            r.update(upd[rid])
    all_rows = [r for r in all_rows if any((v or "").strip() for v in r.values())]
    all_rows += sorted(new, key=lambda r: core.id_sort_key(r["req_id"]))   # existing order is kept
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in all_rows:
        w.writerow({c: r.get(c, "") or "" for c in cols})
    path.write_text(buf.getvalue(), encoding="utf-8", newline="")
    result["applied"] = True
    result["written"] = path.relative_to(root).as_posix()
    result["note"] = ("Matrix written. Run trace_audit to see what is still missing, and review the imported "
                      "titles with the team (the four writing rules are a human check).")
    return result


# --------------------------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------------------------

def _col_letter(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _sheet_xml(rows: list[list[tuple[str, int]]], widths: list[int]) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" '
           'state="frozen"/></sheetView></sheetViews><cols>']
    out += [f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths)]
    out.append("</cols><sheetData>")
    for n, row in enumerate(rows, 1):
        out.append(f'<row r="{n}">')
        for i, (v, style) in enumerate(row):
            out.append(f'<c r="{_col_letter(i)}{n}" t="inlineStr" s="{style}"><is><t xml:space="preserve">'
                       f'{_x(str(v))}</t></is></c>')
        out.append("</row>")
    out.append("</sheetData>")
    if rows:
        out.append(f'<autoFilter ref="A1:{_col_letter(len(rows[0]) - 1)}{len(rows)}"/>')
    out.append("</worksheet>")
    return "".join(out)


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
          '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFEEF2F7"/></patternFill></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFFDE8E6"/></patternFill></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFE3F4EA"/></patternFill></fill></fills>'
          '<borders count="2"><border/><border><left style="thin"><color rgb="FFD9DEE7"/></left>'
          '<right style="thin"><color rgb="FFD9DEE7"/></right><top style="thin"><color rgb="FFD9DEE7"/></top>'
          '<bottom style="thin"><color rgb="FFD9DEE7"/></bottom></border></borders>'
          '<cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="4">'
          '<xf borderId="1" applyBorder="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf fontId="1" fillId="2" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>'
          '<xf fillId="3" borderId="1" applyFill="1" applyBorder="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf fillId="4" borderId="1" applyFill="1" applyBorder="1"><alignment vertical="top" wrapText="1"/></xf>'
          '</cellXfs></styleSheet>')

GAP_COLUMNS = {"missing_origin": "origin", "missing_planned_method": "planned_method",
               "unknown_method": "planned_method", "missing_allocation": "allocation_mod",
               "missing_design_item": "design_item", "missing_verification": "verification_tst",
               "not_tested_without_justification": "status", "missing_status": "status",
               "critical_not_passed": "status"}


def export_matrix(root, out: str | Path | None = None, lang: str = "en") -> dict:
    """Write the matrix (gaps in red) and the audit findings to an XLSX file."""
    from . import i18n
    proj = core.load_project(root)
    if not proj.matrix_path:
        raise FileNotFoundError("No trace/traceability.csv to export yet.")
    audit = core.trace_audit(root)
    gaps: dict[str, set] = {}
    for f in audit.get("findings", []):
        col = GAP_COLUMNS.get(f["check"])
        if col:
            for i in f["ids"]:
                gaps.setdefault(str(i).split(" ")[0], set()).add(col)
    text = proj.matrix_path.read_text(encoding="utf-8-sig")
    cols = [c.strip() for c in next(csv.reader(io.StringIO(text)), [])] or STANDARD_COLUMNS
    rows = [[(c, 1) for c in cols]]
    for r in proj.matrix:
        g = gaps.get(r["req_id"], set())
        rows.append([(r.get(c, ""), 2 if c in g else 0) for c in cols])
    widths = [max(10, min(48, max(len(str(row[i][0])) for row in rows) + 2)) for i in range(len(cols))]

    pt = (lang or "").lower().startswith("pt")
    frows = [[("Verificação" if pt else "Check", 1), ("Qtd." if pt else "Count", 1), ("IDs", 1),
              ("Por quê" if pt else "Why", 1)]]
    for f in audit.get("findings", []):
        title, why = i18n.finding(f["check"], f["why"], lang)
        frows.append([(title, 0), (f["count"], 0), (", ".join(map(str, f["ids"])), 2), (why, 0)])
    if len(frows) == 1:
        frows.append([("Nenhuma lacuna" if pt else "No gaps", 3), ("0", 0), ("", 0), ("", 0)])
    sheet_names = ["Matriz" if pt else "Matrix", "Lacunas" if pt else "Gaps"]

    path = Path(out) if out else proj.root / "reports" / "traceability.xlsx"
    if not path.is_absolute():
        path = proj.root / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                   + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/'
                             f'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in (1, 2))
                   + "</Types>")
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                   'relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                   'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   + "".join(f'<sheet name="{_x(n)}" sheetId="{i}" r:id="rId{i}"/>'
                             for i, n in enumerate(sheet_names, 1))
                   + "</sheets></workbook>")
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/'
                             f'2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in (1, 2))
                   + '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                     'relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr("xl/styles.xml", STYLES)
        z.writestr("xl/worksheets/sheet1.xml", _sheet_xml(rows, widths))
        z.writestr("xl/worksheets/sheet2.xml", _sheet_xml(frows, [34, 8, 40, 80]))
    try:
        shown = path.relative_to(proj.root).as_posix()
    except ValueError:
        shown = str(path)
    return {"path": shown, "requirements": len(proj.matrix), "cells_with_gaps": sum(len(v) for v in gaps.values()),
            "note": "A copy for reading and sharing. The source of truth stays trace/traceability.csv: "
                    "changes made in the spreadsheet come back through import_matrix."}
