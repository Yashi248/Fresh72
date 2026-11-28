"""Run-level .docx resume edits plus render-and-measure.

Requires: python-docx, pdfplumber, LibreOffice (soffice) and pdfinfo (poppler).

Library use (keeps the template's formatting):
    import resume_tools as rt
    d = rt.load("base.docx")
    rt.set_paragraph(d, "Data engineer who", "New summary text ...")   # match by start of text
    rt.set_tech_stack(d, "Tech Stack: Python, SQL", "Python, SQL, dbt, Airflow")
    rt.set_skills(d, {"Languages": "Python, SQL", "Backend": "FastAPI, PostgreSQL"})
    rt.fix_months(d)                                                   # "August" -> "Aug"
    d.save("out/resume.docx")
    print(rt.render("out/resume.docx", "out/render", "First_Last_Resume",
                    space_trim_lines=["State University", "Data Analyst"]))

CLI:
    python resume_tools.py render <resume.docx> <outdir> <File_Name> ["Line start 1" "Line start 2" ...]
    python resume_tools.py measure <resume.pdf>

render() writes <outdir>/<File_Name>.pdf (the file to upload) from a TEMP copy with render-only
fixes (skills table at 100% width, optional trim of long space runs). Never ship those fixes in the .docx.
Targets: pages == 1, gap 0.25 to 0.40 in, no widow lines, no banned characters.
"""
import copy
import os
import re
import subprocess
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BANNED = ["\u2014", "\u2013", "--", "\u2192", "\u21d2", "\u2794", "\u2713", "\u2605"]  # em/en dash, --, arrows, check, star
BULLET_GLYPHS = {"", "•", "●", "▪"}


def load(path):
    return docx.Document(path)


def find(d, start):
    for i, p in enumerate(d.paragraphs):
        if p.text.strip().startswith(start):
            return i
    raise KeyError(f"No paragraph starts with: {start!r}")


def set_paragraph(d, key, text):
    """Replace a paragraph's text, keeping the first run's formatting."""
    i = key if isinstance(key, int) else find(d, key)
    runs = d.paragraphs[i].runs
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""
    return i


def set_tech_stack(d, key, items):
    """'Tech Stack: a, b' lines: keep the bold label run, replace the items."""
    i = key if isinstance(key, int) else find(d, key)
    runs = d.paragraphs[i].runs
    if not runs[0].text.startswith("Tech Stack"):
        raise ValueError("Not a Tech Stack line: " + d.paragraphs[i].text)
    # The label run may be "Tech Stack", "Tech Stack:" or "Tech Stack: ", so avoid doubling the colon.
    label = runs[0].text
    if label.endswith(": "):
        runs[1].text = items
    elif label.endswith(":"):
        runs[1].text = " " + items
    else:
        runs[1].text = ": " + items
    for r in runs[2:]:
        r.text = ""
    if "::" in d.paragraphs[i].text or ": :" in d.paragraphs[i].text:
        raise ValueError("Doubled colon in: " + d.paragraphs[i].text)


def _skill_paragraphs(d):
    ps = []
    for t in d.tables:
        for c in t._cells:
            ps.extend(c.paragraphs)
    ps.extend(d.paragraphs)
    return ps


def set_skills(d, spec):
    """spec = {"Languages": "Python, SQL", "GenAI+": "continuation line text", ...}
    A label ending in '+' replaces the paragraph right after that label's line
    (for categories that continue on a second paragraph). Bold label runs are kept."""
    ps = _skill_paragraphs(d)
    for label, items in spec.items():
        if label.endswith("+"):
            idx = next(j for j, p in enumerate(ps) if p.text.startswith(label[:-1])) + 1
            runs = ps[idx].runs
            runs[0].text = items
            for r in runs[1:]:
                r.text = ""
            continue
        p = next(p for p in ps if p.text.startswith(label))
        runs = p.runs
        j = 0
        while j < len(runs) and runs[j].bold:
            j += 1
        pre = "" if (j > 0 and runs[j - 1].text.endswith(" ")) else " "
        runs[j].text = pre + items
        for r in runs[j + 1:]:
            r.text = ""


def delete_paragraph(d, key):
    i = key if isinstance(key, int) else find(d, key)
    el = d.paragraphs[i]._element
    el.getparent().remove(el)


def insert_after(d, key, text):
    """Insert a copy of paragraph `key` (same formatting/bullet style) right after it."""
    i = key if isinstance(key, int) else find(d, key)
    p = d.paragraphs[i]
    p._element.addnext(copy.deepcopy(p._element))
    set_paragraph(d, i + 1, text)


def fix_months(d, mapping=None):
    mapping = mapping or {"January": "Jan", "February": "Feb", "August": "Aug", "September": "Sep",
                          "October": "Oct", "November": "Nov", "December": "Dec"}
    for p in d.paragraphs:
        for r in p.runs:
            for a, b in mapping.items():
                if a in r.text:
                    r.text = r.text.replace(a, b)


def _render_fixes(d, space_trim_lines):
    # Skills table: some Word templates set a width over 100% that Word caps but LibreOffice does not.
    for t in d.tables:
        if "Languages" not in "".join(c.text for c in t._cells):
            continue
        tbl = t._tbl
        w = tbl.tblPr.find(qn("w:tblW"))
        if w is None:
            w = OxmlElement("w:tblW")
            tbl.tblPr.append(w)
        w.set(qn("w:type"), "pct")
        w.set(qn("w:w"), "5000")
        grid = tbl.find(qn("w:tblGrid"))
        ncols = len(grid.findall(qn("w:gridCol"))) if grid is not None else 1
        for row in t.rows:
            tr = row._tr
            tcs = tr.findall(qn("w:tc"))
            hit = [tc for tc in tcs if "Languages" in "".join(x.text or "" for x in tc.iter(qn("w:t")))]
            if not hit:
                continue
            keep = hit[0]
            for tc in tcs:
                if tc is not keep:
                    tr.remove(tc)
            tcPr = keep.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                keep.insert(0, tcPr)
            gs = tcPr.find(qn("w:gridSpan"))
            if gs is None:
                gs = OxmlElement("w:gridSpan")
                tcPr.append(gs)
            gs.set(qn("w:val"), str(ncols))
            tw = tcPr.find(qn("w:tcW"))
            if tw is not None:
                tw.set(qn("w:type"), "pct")
                tw.set(qn("w:w"), "5000")
        break
    # Long space runs used to push dates right can wrap in LibreOffice: trim 10 spaces.
    for p in d.paragraphs:
        if any(p.text.startswith(s) for s in space_trim_lines):
            runs = sorted([r for r in p.runs if r.text.strip() == "" and len(r.text) >= 12],
                          key=lambda r: -len(r.text))
            if runs:
                runs[0].text = runs[0].text[:-10]


def render(src, outdir, name, space_trim_lines=()):
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, name + ".docx")
    d = docx.Document(src)
    _render_fixes(d, space_trim_lines)
    d.save(tmp)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir, tmp],
                   capture_output=True, timeout=180)
    return measure(os.path.join(outdir, name + ".pdf"))


def measure(pdf):
    import pdfplumber
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    out = {"pages": int(re.search(r"Pages:\s+(\d+)", info).group(1))}
    with pdfplumber.open(pdf) as P:
        page = P.pages[0]
        words = [w for w in page.extract_words() if w["text"] not in BULLET_GLYPHS]
        out["bottom_gap_in"] = round((page.height - max(w["bottom"] for w in words)) / 72, 2)
        lines = {}
        for w in words:
            lines.setdefault(round(w["top"] / 2), []).append(w["text"])
        out["short_lines"] = [v for _, v in sorted(lines.items())
                              if len(v) <= 3 and not all(x.isupper() for x in v)]
        text = "\n".join(pg.extract_text() or "" for pg in P.pages)
        out["banned_found"] = [c for c in BANNED if c in text]
        out["max_x"] = round(max(w["x1"] for w in words), 1)
        out["page_width"] = page.width
    out["ok"] = (out["pages"] == 1 and 0.25 <= out["bottom_gap_in"] <= 0.40 and not out["banned_found"])
    return out


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "render":
        print(render(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]))
    elif len(sys.argv) == 3 and sys.argv[1] == "measure":
        print(measure(sys.argv[2]))
    else:
        print(__doc__)
