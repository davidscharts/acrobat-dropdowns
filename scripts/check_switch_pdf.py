"""Check the Acrobat dropdown switches of a compiled PDF, without Acrobat

A switch is a set of combo boxes named <label>A, <label>B, ... whose validate scripts turn on one PDF layer
<label>-<i1>-<i2>-... (acroswitch.sty, or write_ocg_switch() in R). For every switch this script checks:
  - the menus: one field per menu, all on one page, choices equal to the script's list, the first choice shown,
    each script reads its own pick from event.value and every other menu by name
  - the layers: one per combination of choices, no layer missing (a pick would blank the table) and none extra
  - the defaults at opening: exactly one layer of the switch on, the baseline <label>-1-1-...
  - the page: every layer of the switch is drawn on the menus' page, inside a marked-content block
Optionally it reads the LaTeX log (Overfull boxes, rerun requests) and renders pages: the baseline as the file
opens, and any state you name, with only that state's layer on.

usage:
  python -X utf8 check_switch_pdf.py deck.pdf [--log deck.log] [--render out_dir] [--state label=2-1-1 ...]
exit code 0 when every check passes, 1 otherwise
"""

import argparse
import ast
import itertools
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF

# print labels with accents or symbols without a console codec crash (Python lesson 1.6)
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

LAYER_RE = re.compile(r"^([A-Za-z]+)((?:-\d+)+)$")


def ref_list(text):
    """Return the object numbers of every 'n 0 R' reference in a PDF object's text"""
    return [int(x) for x in re.findall(r"(\d+) 0 R", text)]


def resolve(doc, xref, key):
    """Return the text of a dictionary entry, following one indirect reference"""
    kind, val = doc.xref_get_key(xref, key)
    if kind == "xref":
        return doc.xref_object(int(val.split()[0]))
    return val if kind != "null" else ""


def default_off(doc):
    """Return the layers off when the file opens, from the catalog's default configuration"""
    cat = doc.pdf_catalog()
    base = doc.xref_get_key(cat, "OCProperties/D/BaseState")[1]
    ocgs = set(doc.get_ocgs())
    kind, val = doc.xref_get_key(cat, "OCProperties/D/OFF")
    off = set(ref_list(doc.xref_object(int(val.split()[0])) if kind == "xref" else val))
    kind, val = doc.xref_get_key(cat, "OCProperties/D/ON")
    on = set(ref_list(doc.xref_object(int(val.split()[0])) if kind == "xref" else val))
    # with BaseState /OFF every layer is off unless listed in /ON
    if base == "/OFF":
        return ocgs - on
    return off


def page_layer_use(doc, page):
    """Return {layer xref: number of marked-content blocks} for the layers drawn on a page"""
    props = resolve(doc, page.xref, "Resources/Properties")
    # map each resource name (/rm@oc0) to its layer
    names = dict((n, int(x)) for n, x in re.findall(r"/(\S+?)\s+(\d+) 0 R", props))
    content = b"".join(doc.xref_stream(x) or b"" for x in page.get_contents())
    use = {}
    for n in re.findall(rb"/OC\s*/(\S+?)\s*BDC", content):
        x = names.get(n.decode("latin-1"))
        if x is not None:
            use[x] = use.get(x, 0) + 1
    return use


def parse_script(js):
    """Read a switch script: its label, its option lists, and which menu reads event.value"""
    m_label = re.search(r"var w='([A-Za-z]+)-'\+v\.join\('-'\)", js)
    m_list = re.search(r"var L=(\[.*?\]\]);", js)
    m_v = re.search(r"var v=\[(.*?)\];", js)
    if not (m_label and m_list and m_v):
        return None
    items = re.findall(r"ix\((\d+),(event\.value|this\.getField\('([A-Za-z]+)'\)\.value)\)", m_v.group(1))
    return {
        "label": m_label.group(1),
        "L": ast.literal_eval(m_list.group(1)),
        "self": [int(i) for i, src, _ in items if src == "event.value"],
        "reads": {int(i): f for i, src, f in items if f},
        "n_items": len(items),
    }


def check(pdf, log=None):
    """Run every check; return (problems, switches) where switches maps a label to its facts"""
    doc = fitz.open(pdf)
    ocgs = doc.get_ocgs()
    off = default_off(doc)
    problems = []
    switches = {}
    # every combo box with a switch script, grouped by label
    for page in doc:
        for w in page.widgets():
            js = w.script_change or ""
            info = parse_script(js) if "getOCGs" in js else None
            if info is None:
                continue
            s = switches.setdefault(info["label"], {"fields": {}, "pages": set(), "L": info["L"]})
            s["pages"].add(page.number)
            if info["L"] != s["L"]:
                problems.append(f"{info['label']}: field {w.field_name} carries another option list than its sibling menus")
            s["fields"][w.field_name] = {"info": info, "choices": list(w.choice_values or []), "value": w.field_value}
    if not switches:
        problems.append("no switch menus found (no combo box whose script calls getOCGs)")

    for label, s in sorted(switches.items()):
        L = s["L"]
        n = len(L)
        want_fields = [label + chr(ord("A") + i) for i in range(n)]
        if sorted(s["fields"]) != want_fields:
            problems.append(f"{label}: fields {sorted(s['fields'])}, expected {want_fields}")
        if len(s["pages"]) != 1:
            problems.append(f"{label}: menus on several pages {sorted(p + 1 for p in s['pages'])} (a frame with overlays?)")
        for i, f in enumerate(want_fields):
            fd = s["fields"].get(f)
            if fd is None:
                continue
            info = fd["info"]
            if fd["choices"] != L[i]:
                problems.append(f"{label}: menu {f} lists {fd['choices']}, its script expects {L[i]}")
            if fd["value"] != L[i][0]:
                problems.append(f"{label}: menu {f} opens on '{fd['value']}', not its first option '{L[i][0]}'")
            if info["self"] != [i] or info["n_items"] != n:
                problems.append(f"{label}: menu {f}'s script reads its own pick as menu {info['self']} of {info['n_items']}")
            others = {j: label + chr(ord("A") + j) for j in range(n) if j != i}
            if info["reads"] != others:
                problems.append(f"{label}: menu {f}'s script reads {info['reads']}, expected {others}")
        # the layers of this switch: exactly one per combination of choices
        mine = {x: v["name"] for x, v in ocgs.items() if LAYER_RE.match(v["name"]) and LAYER_RE.match(v["name"]).group(1) == label}
        want = {label + "-" + "-".join(str(k) for k in combo) for combo in itertools.product(*[range(1, len(l) + 1) for l in L])}
        have = set(mine.values())
        if len(have) != len(mine):
            problems.append(f"{label}: two layers share a name")
        if want - have:
            miss = sorted(want - have)
            problems.append(f"{label}: {len(miss)} combinations have no layer, e.g. {miss[:3]} (picking them blanks the content)")
        if have - want:
            problems.append(f"{label}: {len(have - want)} layers match no combination, e.g. {sorted(have - want)[:3]}")
        on = sorted(nm for x, nm in mine.items() if x not in off)
        base = label + "-" + "-".join("1" * n)
        if on != [base]:
            problems.append(f"{label}: layers on at opening {on[:5]}{'...' if len(on) > 5 else ''}, expected only {base}")
        # every layer is drawn on the menus' page
        if len(s["pages"]) == 1:
            pno = next(iter(s["pages"]))
            use = page_layer_use(doc, doc[pno])
            undrawn = sorted(nm for x, nm in mine.items() if use.get(x, 0) == 0)
            if undrawn:
                problems.append(f"{label}: {len(undrawn)} layers not drawn on page {pno + 1}, e.g. {undrawn[:3]}")
            s["blocks"] = sorted(set(use.get(x, 0) for x in mine))
        s["n_states"] = len(want)
        s["n_layers"] = len(mine)

    # layers that look like switch layers but have no menus
    orphan = sorted({LAYER_RE.match(v["name"]).group(1) for v in ocgs.values() if LAYER_RE.match(v["name"])} - set(switches))
    if orphan:
        problems.append(f"layers without menus for labels {orphan}")

    if log:
        txt = Path(log).read_text(encoding="latin-1")
        n_over = len(re.findall(r"^Overfull", txt, flags=re.M))
        if n_over:
            problems.append(f"{log}: {n_over} Overfull box lines")
        if re.search(r"Rerun to get|may have changed\. Rerun", txt):
            problems.append(f"{log}: LaTeX asks for another run (compile again)")
        if re.search(r"Package acroswitch Warning", txt):
            problems.append(f"{log}: acroswitch warnings (read them: too many states?)")
    return problems, switches, doc


def render(doc, pdf, out_dir, states):
    """Write a PNG of every switch page as it opens, and of each named state with only that layer on"""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(pdf).stem
    ocgs = doc.get_ocgs()
    by_name = {v["name"]: x for x, v in ocgs.items()}
    pages = sorted({p.number for p in doc for w in p.widgets() if "getOCGs" in (w.script_change or "")})
    written = []
    for pno in pages:
        f = out / f"{stem}_p{pno + 1}_opening.png"
        doc[pno].get_pixmap(dpi=110).save(f)
        written.append(f)
    for spec in states:
        label, idx = spec.split("=")
        name = f"{label}-{idx}"
        if name not in by_name:
            raise SystemExit(f"--state {spec}: no layer named {name}")
        # turn on this layer, keep every other switch at its opening state, then save and reopen: MuPDF draws a
        # changed layer configuration only in a reopened file
        d = fitz.open(pdf)
        off = default_off(d)
        on_x = [x for x, v in ocgs.items() if (v["name"] == name) or (x not in off and not v["name"].startswith(label + "-"))]
        d.set_layer(-1, on=on_x, off=[x for x in ocgs if x not in on_x])
        d2 = fitz.open("pdf", d.tobytes())
        pno = next(p.number for p in d2 for w in p.widgets() if w.field_name == label + "A")
        f = out / f"{stem}_p{pno + 1}_{label}_{idx.replace('-', '_')}.png"
        d2[pno].get_pixmap(dpi=110).save(f)
        written.append(f)
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--log", help="the LaTeX log of the same build")
    ap.add_argument("--render", metavar="DIR", help="write PNGs of the switch pages here")
    ap.add_argument("--state", action="append", default=[], help="label=i1-i2-..., a state to render (needs --render)")
    a = ap.parse_args()
    problems, switches, doc = check(a.pdf, a.log)
    for label, s in sorted(switches.items()):
        sizes = [len(l) for l in s["L"]]
        print(f"{label} (page {', '.join(str(p + 1) for p in sorted(s['pages']))}): {len(sizes)} menus {sizes}, "
              f"{s.get('n_states', 0)} states, {s.get('n_layers', 0)} layers, blocks per layer {s.get('blocks', [])}")
    print(f"{len(switches)} switches, {doc.page_count} pages, {len(doc.get_ocgs())} layers in the file")
    if a.render:
        for f in render(doc, a.pdf, a.render, a.state):
            print(f"rendered {f}")
    if problems:
        print(f"\nFAILED: {len(problems)} problems")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("\nPASSED: every switch has its menus, one layer per combination, and only the baseline on at opening")


if __name__ == "__main__":
    main()
