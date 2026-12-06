#!/usr/bin/env python3
"""
bptools – verktøy for Blue Prism-eksport i Git. Bare standardbiblioteket.

  python tools/bptools.py normalize   raw-export/  ->  src/          (rydder XML, én fil per prosess/objekt)
  python tools/bptools.py docs        src/         ->  docs/         (Markdown + Mermaid + avhengigheter)
  python tools/bptools.py validate    src/                           (strukturelle sjekker + lint)
  python tools/bptools.py test        tests/                         (logikksimulering mot testcaser)
  python tools/bptools.py all                                        (validate + docs – kjøres etter hver endring)

XML-formatet er rekonstruert fra offentlige eksempler. Verifiser mot ekte 7.4-eksport.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, SRC, DOCS, TESTS = ROOT / "raw-export", ROOT / "src", ROOT / "docs", ROOT / "tests"
VOLATILE = {"view"}  # kamera/zoom i Studio – endres hver gang noen scroller
TERMINAL = {"End", "Exception", "Data", "Collection", "Note", "Block"}
BUILTIN_OBJECTS = {"Work Queues", "Environment", "Credentials"}  # interne BP-objekter


def slug(s):
    s = s.lower().replace("æ", "ae").replace("ø", "o").replace("å", "a")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ----------------------------------------------------------------- normalize
def _sort_attrs(el):
    items = sorted(el.attrib.items())
    el.attrib.clear()
    el.attrib.update(items)
    for c in el:
        _sort_attrs(c)


def normalize():
    out = 0
    for kind in ("processes", "objects"):
        (SRC / kind).mkdir(parents=True, exist_ok=True)
    for f in sorted(RAW.glob("*.bp*")):
        text = f.read_text(encoding="utf-8-sig")
        root = ET.fromstring(text)
        for parent in [root] + root.findall("subsheet"):
            for v in parent.findall("view"):
                parent.remove(v)
        _sort_attrs(root)
        ET.indent(root, space="  ")
        kind = "objects" if root.get("type") == "object" else "processes"
        dest = SRC / kind / f"{slug(root.get('name'))}.{'bpobject' if kind == 'objects' else 'bpprocess'}"
        dest.write_text(ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8", newline="\n")
        out += 1
    env = RAW / "miljovariabler.json"
    if env.exists():
        (ROOT / "config").mkdir(exist_ok=True)
        data = json.loads(env.read_text(encoding="utf-8"))
        (ROOT / "config" / "miljovariabler.dev.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"normalize: {out} filer -> src/, miljøvariabler -> config/")


# ----------------------------------------------------------------- model
class Item:
    def __init__(self, path):
        self.path = path
        self.root = ET.parse(path).getroot()
        self.name = self.root.get("name")
        self.is_object = self.root.get("type") == "object"
        main = "Initialise" if self.is_object else "Main Page"
        self.pages = {None: main}
        self.published = {}
        for ss in self.root.findall("subsheet"):
            self.pages[ss.get("subsheetid")] = ss.findtext("name")
            self.published[ss.findtext("name")] = ss.get("published") == "True"
        self.stages = []
        for st in self.root.findall("stage"):
            self.stages.append(Stage(st, self.pages.get(st.findtext("subsheetid"), "?")))
        self.by_id = {s.id: s for s in self.stages}
        self.elements = {e.findtext("id"): e.get("name") for e in self.root.iter("element") if e.findtext("id")}
        self.data = {s.name: s for s in self.stages if s.type in ("Data", "Collection")}

    def page_stages(self, page):
        return [s for s in self.stages if s.page == page]


class Stage:
    def __init__(self, el, page):
        self.el, self.page = el, page
        self.id, self.name, self.type = el.get("stageid"), el.get("name"), el.get("type")
        self.onsuccess = el.findtext("onsuccess")
        self.ontrue, self.onfalse = el.findtext("ontrue"), el.findtext("onfalse")
        r = el.find("resource")
        self.resource = (r.get("object"), r.get("action")) if r is not None else None
        d, c = el.find("decision"), el.find("calculation")
        self.expr = d.get("expression") if d is not None else c.get("expression") if c is not None else None
        self.calc_target = c.get("stage") if c is not None else None
        self.inputs = [(i.get("name"), i.get("expr"), i.get("stage")) for i in el.findall("inputs/input")]
        self.outputs = [(o.get("name"), o.get("stage")) for o in el.findall("outputs/output")]
        self.subpage_id = el.findtext("processid")
        self.datatype = el.findtext("datatype")
        self.initial = el.findtext("initialvalue") or ""
        self.env = el.findtext("exposure") == "Environment"

    def links(self):
        return [x for x in (self.onsuccess, self.ontrue, self.onfalse) if x]


def load_all():
    return [Item(p) for p in sorted(SRC.rglob("*.bp*"))]


REF = re.compile(r"\[([^\]]+)\]")


def refs(expr):
    no_str = re.sub(r'"[^"]*"', "", expr or "")
    return {r.split(".")[0] for r in REF.findall(no_str)}


# ----------------------------------------------------------------- validate
def validate(quiet=False):
    items = load_all()
    names = {i.name for i in items}
    errors, warns = [], []
    for it in items:
        loc = lambda s: f"{it.name} / {s.page} / «{s.name}»"
        seen = set()
        for s in it.stages:
            if s.id in seen:
                errors.append(f"E001 duplisert stageid: {loc(s)}")
            seen.add(s.id)
            for l in s.links():
                t = it.by_id.get(l)
                if not t:
                    errors.append(f"E002 lenke til ukjent stage {l}: {loc(s)}")
                elif t.page != s.page:
                    errors.append(f"E003 lenke på tvers av sider: {loc(s)} -> {t.page}")
            if s.type == "Decision" and not (s.ontrue and s.onfalse):
                errors.append(f"E005 Decision mangler ja/nei-gren: {loc(s)}")
            if s.type not in TERMINAL | {"Decision"} and not s.onsuccess:
                errors.append(f"E006 stage uten utgang: {loc(s)}")
            used = refs(s.expr) | {r for _, e, _ in s.inputs for r in refs(e)}
            for r in used:
                if r not in it.data:
                    errors.append(f"E007 ukjent dataelement [{r}]: {loc(s)}")
            for tgt in [s.calc_target] + [o[1] for o in s.outputs if s.type != "End"]:
                if tgt and tgt not in it.data:
                    errors.append(f"E008 resultat skrives til ukjent dataelement «{tgt}»: {loc(s)}")
            if s.resource and s.resource[0] not in names | BUILTIN_OBJECTS:
                warns.append(f"W102 kaller objekt som ikke finnes i repo («{s.resource[0]}»): {loc(s)}")
            if s.type == "Decision" and re.search(r"[<>=]\s*\d", re.sub(r'"[^"]*"', "", s.expr or "")):
                warns.append(f"L201 hardkodet tall i beslutning (bruk dataelement/miljøvariabel): {loc(s)}")
            if s.type == "Data" and not s.env and re.search(r"@\w", s.initial):
                warns.append(f"L202 hardkodet e-postadresse, bør være miljøvariabel: {loc(s)}")
        for page in it.pages.values():
            starts = [s for s in it.page_stages(page) if s.type == "Start"]
            if len(starts) != 1:
                errors.append(f"E004 side «{page}» har {len(starts)} Start-stages: {it.name}")
            entry = starts + [s for s in it.page_stages(page) if s.type == "Recover"]
            reach, todo = set(), [s.id for s in entry]
            while todo:
                x = todo.pop()
                if x in reach or x not in it.by_id:
                    continue
                reach.add(x)
                todo += it.by_id[x].links()
            for s in it.page_stages(page):
                if s.id not in reach and s.type not in ("Data", "Collection", "Note", "Block"):
                    warns.append(f"W101 stage kan ikke nås: {loc(s)}")
        reads = set()
        for s in it.stages:
            reads |= refs(s.expr) | {r for _, e, _ in s.inputs for r in refs(e)}
            if s.type == "End":
                reads |= {o[1] for o in s.outputs}
            for step in s.el.findall("steps/step"):
                reads |= refs(step.get("expr"))
        for d in it.data.values():
            if d.type == "Data" and d.name not in reads:
                warns.append(f"W103 dataelement leses aldri (hentes/settes men brukes ikke): {it.name} / {d.page} / «{d.name}»")
    if not quiet:
        for e in errors:
            print("  FEIL   ", e)
        for w in warns:
            print("  ADVARSEL", w)
        print(f"validate: {len(items)} filer, {len(errors)} feil, {len(warns)} advarsler")
    return errors, warns


# ----------------------------------------------------------------- docs
def describe(it, s):
    if s.resource:
        args = ", ".join(f"{n}={e}" for n, e, _ in s.inputs)
        outs = ", ".join(f"{n}→[{t}]" for n, t in s.outputs)
        return f"`{s.resource[0]}` → **{s.resource[1]}**({args})" + (f" ⇒ {outs}" if outs else "")
    if s.type == "Decision":
        return f"Beslutning: `{s.expr}`"
    if s.type == "Calculation":
        return f"`[{s.calc_target}] = {s.expr}`"
    if s.type == "SubSheet":
        return f"Kaller side «{it.pages.get(s.subpage_id)}»"
    if s.type in ("Write", "Read", "Navigate"):
        bits = []
        for step in s.el.findall("steps/step"):
            el = it.elements.get(step.find("element").get("id"), "?")
            act = step.findtext("action/id")
            if step.get("expr"):
                bits.append(f"skriv `{step.get('expr')}` til element «{el}»")
            elif step.get("stage"):
                bits.append(f"les «{el}» ({act}) til [{step.get('stage')}]")
            else:
                bits.append(f"{act} på «{el}»")
        return "; ".join(bits)
    if s.type == "Start" and s.inputs:
        return "Input: " + ", ".join(n for n, _, _ in s.inputs)
    if s.type == "End" and s.outputs:
        return "Output: " + ", ".join(n for n, _ in s.outputs)
    return ""


def flow(it, page):
    """Lesbar pseudo-kode: følger lenker fra Start (og Recover) i dybden."""
    entries = [s for s in it.page_stages(page) if s.type in ("Start", "Recover")]
    num, lines = {}, []

    def visit(sid, depth):
        s = it.by_id.get(sid)
        if not s:
            return
        ind = "   " * depth
        if sid in num:
            lines.append(f"{ind}↪ gå til {num[sid]}. «{s.name}»")
            return
        num[sid] = len(num) + 1
        d = describe(it, s)
        lines.append(f"{ind}{num[sid]}. **[{s.type}] {s.name}**" + (f" — {d}" if d else ""))
        if s.type == "Decision":
            lines.append(f"{ind}   - Ja:")
            visit(s.ontrue, depth + 2)
            lines.append(f"{ind}   - Nei:")
            visit(s.onfalse, depth + 2)
        elif s.onsuccess:
            visit(s.onsuccess, depth)

    for e in entries:
        if e.type == "Recover":
            lines.append("\n_Feilhåndtering:_")
        visit(e.id, 0)
    return "\n".join(lines)


def mermaid(it, page):
    shape = {"Start": ("([", "])"), "End": ("([", "])"), "Decision": ("{", "}"), "Recover": ("[/", "/]"),
             "Resume": ("[/", "/]"), "SubSheet": ("[[", "]]"), "Exception": ("[\\", "\\]")}
    out = ["```mermaid", "flowchart TD"]
    ids = {}
    for s in it.page_stages(page):
        if s.type in ("Data", "Collection", "Note", "Block"):
            continue
        ids[s.id] = f"s{len(ids)}"
        a, b = shape.get(s.type, ("[", "]"))
        out.append(f'  {ids[s.id]}{a}"{s.name.replace(chr(34), "#quot;")}"{b}')
    for s in it.page_stages(page):
        if s.id not in ids:
            continue
        if s.onsuccess in ids:
            out.append(f"  {ids[s.id]} --> {ids[s.onsuccess]}")
        if s.ontrue in ids:
            out.append(f"  {ids[s.id]} -->|Ja| {ids[s.ontrue]}")
        if s.onfalse in ids:
            out.append(f"  {ids[s.id]} -->|Nei| {ids[s.onfalse]}")
    out.append("```")
    return "\n".join(out)


def docs():
    items = load_all()
    _, warns = validate(quiet=True)
    for d in ("processes", "objects"):
        (DOCS / d).mkdir(parents=True, exist_ok=True)
    uses = defaultdict(list)   # "Obj.Action" -> [(prosess, side, stage)]
    for it in items:
        for s in it.stages:
            if s.resource:
                uses[f"{s.resource[0]} → {s.resource[1]}"].append((it.name, s.page, s.name))
    env_uses = defaultdict(list)
    for it in items:
        for d in it.data.values():
            if d.env:
                env_uses[d.name].append(it.name)

    for it in items:
        kind = "objects" if it.is_object else "processes"
        md = [f"<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->",
              f"# {it.name}", "", f"> {it.root.get('narrative') or '_(ingen beskrivelse)_'}", "",
              f"| | |\n|---|---|\n| Type | {'Objekt (VBO)' if it.is_object else 'Prosess'} |\n"
              f"| Kildefil | `{it.path.relative_to(ROOT)}` |\n| BP-versjon | {it.root.get('bpversion')} |\n"
              f"| Sider | {len(it.pages)} |\n| Stages | {len(it.stages)} |", ""]
        if it.is_object:
            app = it.root.find("appdef/apptypeinfo")
            md += ["## Applikasjonsmodell", "",
                   f"Applikasjon: `{app.findtext('parameters/parameter/value') if app is not None else '?'}`", "",
                   "| Element | Attributter i bruk |", "|---|---|"]
            for e in it.root.iter("element"):
                if e.findtext("id"):
                    at = ", ".join(f"{a.get('name')}=`{a.find('ProcessValue').get('value')}`"
                                   for a in e.findall("attributes/attribute") if a.get("inuse") == "True")
                    md.append(f"| {e.get('name')} | {at} |")
            md += ["", "## Actions (publiserte sider)", ""]
            for page, pub in it.published.items():
                if not pub:
                    continue
                st = next(s for s in it.page_stages(page) if s.type == "Start")
                en = [s for s in it.page_stages(page) if s.type == "End"]
                callers = uses.get(f"{it.name} → {page}", [])
                md += [f"### {page}", "",
                       f"- **Input:** {', '.join(f'{n}' for n, _, _ in st.inputs) or '–'}",
                       f"- **Output:** {', '.join(n for e in en for n, _ in e.outputs) or '–'}",
                       f"- **Brukes av:** " + (", ".join(f"[{p}](../processes/{slug(p)}.md) («{pg}»)" for p, pg, _ in callers) or "_ingen i repo_"), ""]
        md += ["## Data og konfigurasjon", "", "| Dataelement | Side | Type | Startverdi | Kilde |", "|---|---|---|---|---|"]
        for d in it.data.values():
            md.append(f"| {d.name} | {d.page} | {d.datatype} | {('`'+d.initial+'`') if d.initial else ''} | "
                      f"{'**Miljøvariabel**' if d.env else 'Lokal'} |")
        called = sorted({s.resource for s in it.stages if s.resource})
        if called:
            md += ["", "## Avhengigheter", "", "| Objekt | Action |", "|---|---|"]
            for o, a in called:
                link = f"[{o}](../objects/{slug(o)}.md)" if any(i.name == o for i in items) else f"{o} _(innebygd)_" if o in BUILTIN_OBJECTS else f"{o} ⚠️ _(ikke i repo)_"
                md.append(f"| {link} | {a} |")
        for page in it.pages.values():
            md += ["", f"## Side: {page}", "", flow(it, page), "", mermaid(it, page)]
        mine = [w for w in warns if f" {it.name} /" in w or w.endswith(it.name)]
        if mine:
            md += ["", "## Funn fra validator", ""] + [f"- {w}" for w in mine]
        (DOCS / kind / f"{slug(it.name)}.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    dep = ["<!-- GENERERT – ikke rediger -->", "# Avhengighetskart", "",
           "Hvem bruker hva. Brukes til konsekvensanalyse før endringer.", "",
           "## Object-actions", "", "| Objekt → action | Brukt av (prosess / side / stage) |", "|---|---|"]
    for k in sorted(uses):
        dep.append(f"| {k} | " + "<br>".join(f"{p} / {pg} / «{st}»" for p, pg, st in uses[k]) + " |")
    dep += ["", "## Miljøvariabler", "", "| Miljøvariabel | Brukt av |", "|---|---|"]
    for k in sorted(env_uses):
        dep.append(f"| {k} | {', '.join(env_uses[k])} |")
    (DOCS / "avhengigheter.md").write_text("\n".join(dep) + "\n", encoding="utf-8")

    idx = ["<!-- GENERERT – ikke rediger -->", "# Robotkatalog", "", "| Navn | Type | Beskrivelse |", "|---|---|---|"]
    for it in items:
        kind = "objects" if it.is_object else "processes"
        idx.append(f"| [{it.name}]({kind}/{slug(it.name)}.md) | {'Objekt' if it.is_object else 'Prosess'} | {it.root.get('narrative')} |")
    idx += ["", "Se også [avhengighetskart](avhengigheter.md)."]
    (DOCS / "README.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print(f"docs: {len(items)} sider + avhengighetskart -> docs/")


# ----------------------------------------------------------------- test (logikksimulering)
class BPException(Exception):
    pass


def bp_eval(expr, vars_):
    """Minimal tolk for BP-uttrykk brukt i demoen: [x], tall, "tekst", & , = <> > >= < <= AND OR NOT."""
    def val(part):
        py = re.sub(r"\[([^\]]+)\]", lambda m: f"__v({m.group(1)!r})", part)
        py = re.sub(r"(?<![<>!=])=(?!=)", "==", py).replace("<>", "!=")
        py = re.sub(r"\bAND\b", " and ", py)
        py = re.sub(r"\bOR\b", " or ", py)
        py = re.sub(r"\bNOT\b", " not ", py)
        py = py.replace("ExceptionDetail()", "__exc")
        return eval(py, {"__builtins__": {}, "Trim": lambda x: str(x or "").strip(), "Chr": chr},
                    {"__v": vars_.get, "True": True, "False": False, "__exc": vars_.get("__exc", "")})
    parts, buf, q = [], "", False
    for ch in expr:
        if ch == '"':
            q = not q
        if ch == "&" and not q:
            parts.append(buf)
            buf = ""
        else:
            buf += ch
    parts.append(buf)
    return val(parts[0]) if len(parts) == 1 else "".join(str(val(p)) for p in parts)


class Vars(dict):
    def get(self, k, d=None):
        if "." in k:
            c, f = k.split(".", 1)
            return super().get(c, {}).get(f)
        return super().get(k, d)


def simulate(it, case, env):
    v = Vars()
    for d in it.data.values():
        raw = env.get(d.name, d.initial) if d.env else d.initial
        v[d.name] = (float(raw) if d.datatype == "number" and raw not in ("", None)
                     else raw == "True" if d.datatype == "flag" else raw)
    queue = [dict(case["saksdata"])]
    calls, result = [], {"status": None}
    stubs = case.get("stubs", {})

    def run_page(page):
        # Recover gjelder hele siden: feil på siden fanges her, ellers sendes den videre til kallende side
        try:
            run_from(next(s for s in it.page_stages(page) if s.type == "Start"))
        except BPException as e:
            rec = next((s for s in it.page_stages(page) if s.type == "Recover"), None)
            if rec is None:
                raise
            v["__exc"] = str(e)
            run_from(rec)

    def run_from(cur):
        for _ in range(500):
            t = cur.type
            if t == "End":
                return
            nxt = cur.onsuccess
            if t == "Decision":
                nxt = cur.ontrue if bp_eval(cur.expr, v) else cur.onfalse
            elif t == "Calculation":
                v[cur.calc_target] = bp_eval(cur.expr, v)
            elif t == "SubSheet":
                run_page(it.pages[cur.subpage_id])
            elif t == "Exception":
                raise BPException(cur.name)
            elif t == "Action":
                obj, act = cur.resource
                args = {n: bp_eval(e, v) for n, e, _ in cur.inputs}
                key = f"{obj}.{act}"
                if obj == "Work Queues":
                    if act == "Get Next Item":
                        item = queue.pop(0) if queue else None
                        outs = {"Item Found": item is not None, "Item ID": "TEST" if item else "", "Data": item or {}}
                    else:
                        result["status"] = "Completed" if act == "Mark Completed" else "Exception"
                        result["reason"] = args.get("Exception Reason")
                        outs = {}
                else:
                    calls.append(key)
                    outs = stubs.get(key, {})
                    if "__unntak" in outs:  # stub som simulerer at objektet kaster unntak
                        raise BPException(outs["__unntak"])
                for n, target in cur.outputs:
                    if n in outs:
                        v[target] = outs[n]
            cur = it.by_id[nxt]
        raise RuntimeError("uendelig løkke?")

    try:
        run_page(it.pages[None])
    except BPException as e:
        result["status"], result["reason"] = "Exception", str(e)
    result["kall"] = calls
    return result


def test():
    items = {i.name: i for i in load_all()}
    env_file = ROOT / "config" / "miljovariabler.dev.json"
    env = json.loads(env_file.read_text(encoding="utf-8")) if env_file.exists() else {}
    ok = fail = 0
    for f in sorted(TESTS.rglob("*.json")):
        case = json.loads(f.read_text(encoding="utf-8"))
        it = items[case["prosess"]]
        r = simulate(it, case, env)
        exp, problems = case["forventet"], []
        if exp.get("status") and r["status"] != exp["status"]:
            problems.append(f"status {r['status']} ≠ forventet {exp['status']}")
        if exp.get("begrunnelse_inneholder") and exp["begrunnelse_inneholder"] not in (r.get("reason") or ""):
            problems.append(f"begrunnelse «{r.get('reason')}» mangler «{exp['begrunnelse_inneholder']}»")
        for c in exp.get("kall", []):
            if c not in r["kall"]:
                problems.append(f"forventet kall til {c}")
        for c in exp.get("ikke_kall", []):
            if c in r["kall"]:
                problems.append(f"skulle IKKE kalle {c}")
        tag = "OK  " if not problems else "FEIL"
        ok, fail = ok + (not problems), fail + bool(problems)
        print(f"  {tag} {case['id']} {case['beskrivelse']}")
        for p in problems:
            print(f"         - {p}   (faktiske kall: {', '.join(r['kall']) or 'ingen'})")
    print(f"test: {ok} ok, {fail} feil  (logikksimulering – erstatter ikke kjøring i Blue Prism)")
    return fail


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "normalize":
        normalize()
    elif cmd == "docs":
        docs()
    elif cmd == "validate":
        sys.exit(1 if validate()[0] else 0)
    elif cmd == "test":
        sys.exit(1 if test() else 0)
    elif cmd == "all":
        e, _ = validate()
        docs()
        sys.exit(1 if e else 0)
    else:
        print(__doc__)
