"""
MOCK: lager "rå" Blue Prism-eksportfiler slik de kunne sett ut rett fra
AutomateC / BPAProcess.processxml. Brukes bare fordi vi ikke har tilgang til
et ekte miljø. I virkeligheten erstattes dette av export/Export-BluePrism.ps1.

XML-formatet er rekonstruert etter offentlige eksempler og er en tilnærming.
Verifiser mot en ekte eksport fra 7.4 før verktøyene tas i bruk.

Kjør:  python demo/build_mock_export.py [--grense 50000] [--op ">"]
"""
import argparse
import json
import uuid
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

NS = uuid.UUID("6f1c3b52-1d0e-4c2a-9a55-0b1e2c3d4e5f")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw-export"


def gid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


class Proc:
    def __init__(self, name, kind, narrative):
        self.name, self.kind, self.narrative = name, kind, narrative
        self.pages = []  # (name, published)
        self.stages = []  # dicts

    def page(self, name, published=False):
        self.pages.append((name, published))

    def pid(self, page):
        return gid(self.name, "page", page)

    def sid(self, page, stage):
        return gid(self.name, page or "MAIN", stage)

    def st(self, page, name, typ, x=0, y=0, nxt=None, body="", ontrue=None, onfalse=None):
        self.stages.append(dict(page=page, name=name, type=typ, x=x, y=y, nxt=nxt,
                                body=body, ontrue=ontrue, onfalse=onfalse))

    def data(self, page, name, dtype, init="", env=False, x=0, y=0):
        b = f"<datatype>{dtype}</datatype>"
        b += f"<initialvalue xml:space=\"preserve\">{escape(str(init))}</initialvalue>" if init != "" else "<initialvalue />"
        b += "<exposure>Environment</exposure>" if env else "<private /><alwaysinit />"
        self.st(page, name, "Data", x, y, body=b)

    def render(self):
        a = f'name={quoteattr(self.name)} version="1.0" bpversion="7.4.0.11512" narrative={quoteattr(self.narrative)} byrefcollection="true"'
        if self.kind == "object":
            a += ' type="object" runmode="Exclusive"'
        x = [f"<process {a} preferredid=\"{gid(self.name, 'pref')}\">",
             "<view><camerax>-312</camerax><cameray>87</cameray><zoom version=\"2\">1.25</zoom></view>",
             "<preconditions /><endpoint narrative=\"\" />"]
        if self.kind == "object":
            x.append(self.appdef)
        for p, pub in self.pages:
            x.append(f'<subsheet subsheetid="{self.pid(p)}" type="{"Normal" if self.kind=="process" else "CleanUp" if p=="Clean Up" else "Normal"}" published="{pub}">'
                     f"<name>{escape(p)}</name><view><camerax>{len(p)*7}</camerax><cameray>0</cameray><zoom version=\"2\">1</zoom></view></subsheet>")
        for s in self.stages:
            pg, nm = s["page"], s["name"]
            parts = [f'<stage stageid="{self.sid(pg, nm)}" name={quoteattr(nm)} type="{s["type"]}">']
            if pg:
                parts.append(f"<subsheetid>{self.pid(pg)}</subsheetid>")
            parts.append("<loginhibit onsuccess=\"true\" />" if s["type"] in ("Data", "Collection") else "")
            parts.append("<narrative></narrative>")
            parts.append(f"<displayx>{s['x']}</displayx><displayy>{s['y']}</displayy><displaywidth>60</displaywidth><displayheight>30</displayheight>")
            parts.append('<font family="Segoe UI" size="10" style="Regular" color="000000" />')
            parts.append(s["body"])
            if s["nxt"]:
                parts.append(f"<onsuccess>{self.sid(pg, s['nxt'])}</onsuccess>")
            if s["ontrue"]:
                parts.append(f"<ontrue>{self.sid(pg, s['ontrue'])}</ontrue><onfalse>{self.sid(pg, s['onfalse'])}</onfalse>")
            parts.append("</stage>")
            x.append("".join(parts))
        x.append("</process>")
        # Rå eksport: alt på én linje, CRLF, BOM – slik diff-er blir uleselige
        return "\ufeff" + "".join(x) + "\r\n"


def action(obj, act, inputs=(), outputs=()):
    i = "".join(f'<input type="{t}" name={quoteattr(n)} expr={quoteattr(e)} />' for t, n, e in inputs)
    o = "".join(f'<output type="{t}" name={quoteattr(n)} stage={quoteattr(s)} />' for t, n, s in outputs)
    return f"<inputs>{i}</inputs><outputs>{o}</outputs><resource object={quoteattr(obj)} action={quoteattr(act)} />"


def subsheet(p, page):
    return f"<processid>{p.pid(page)}</processid>"


def decision(expr):
    return f"<decision expression={quoteattr(expr)} />"


def calc(expr, target):
    return f"<calculation expression={quoteattr(expr)} stage={quoteattr(target)} />"


def build_faktura(grense, op):
    p = Proc("Faktura - Godkjenning", "process",
             "Henter fakturaer fra arbeidskø, sjekker beløp og godkjenner i SAP eller sender til manuell godkjenning.")
    p.page("Behandle faktura")
    M = None
    p.st(M, "Start", "Start", 15, -105, "Hent neste sak")
    p.st(M, "Hent neste sak", "Action", 15, -45, "Sak funnet?", action("Work Queues", "Get Next Item",
         [("text", "Queue Name", "[Kønavn]")],
         [("flag", "Item Found", "Sak funnet"), ("text", "Item ID", "Sak ID"), ("collection", "Data", "Saksdata")]))
    p.st(M, "Sak funnet?", "Decision", 15, 15, body=decision("[Sak funnet]"), ontrue="Behandle faktura", onfalse="Slutt")
    p.st(M, "Behandle faktura", "SubSheet", 15, 75, "Merk fullført", subsheet(p, "Behandle faktura"))
    p.st(M, "Merk fullført", "Action", 15, 135, "Hent neste sak",
         action("Work Queues", "Mark Completed", [("text", "Item ID", "[Sak ID]")]))
    p.st(M, "Slutt", "End", 135, 15)
    p.st(M, "Feil i sak", "Recover", 255, 75, "Fortsett")
    p.st(M, "Fortsett", "Resume", 255, 135, "Merk unntak")
    p.st(M, "Merk unntak", "Action", 255, 195, "Hent neste sak", action("Work Queues", "Mark Exception",
         [("text", "Item ID", "[Sak ID]"), ("text", "Exception Reason", "ExceptionDetail()")]))
    p.data(M, "Kønavn", "text", "Faktura Godkjenning", x=-150, y=-105)
    p.data(M, "Sak funnet", "flag", "False", x=-150, y=-45)
    p.data(M, "Sak ID", "text", x=-150, y=15)
    p.st(M, "Saksdata", "Collection", -150, 75, body="<datatype>collection</datatype><collectioninfo>"
         '<field name="Fakturanr" type="text" /><field name="Leverandørnr" type="text" /><field name="Beløp" type="number" />'
         "</collectioninfo><private /><alwaysinit />")
    P = "Behandle faktura"
    p.st(P, "Start", "Start", 15, -105, "Les beløp")
    p.st(P, "Les beløp", "Calculation", 15, -45, "Hent leverandørstatus", calc("[Saksdata.Beløp]", "Beløp"))
    p.st(P, "Hent leverandørstatus", "Action", 15, 15, "Over grense?", action("SAP - Leverandør", "Hent status",
         [("text", "Leverandørnr", "[Saksdata.Leverandørnr]")], [("text", "Status", "Leverandørstatus")]))
    p.st(P, "Over grense?", "Decision", 15, 75, body=decision(f"[Beløp] {op} [Grense manuell godkjenning]"),
         ontrue="Send til manuell godkjenning", onfalse="Godkjenn i SAP")
    p.st(P, "Send til manuell godkjenning", "Action", 135, 135, "Slutt", action("Outlook - E-post", "Send e-post",
         [("text", "Til", "[Godkjenner e-post]"),
          ("text", "Emne", '"Faktura " & [Saksdata.Fakturanr] & " krever manuell godkjenning"')]))
    p.st(P, "Godkjenn i SAP", "Action", 15, 135, "Slutt", action("SAP - Faktura", "Godkjenn faktura",
         [("text", "Fakturanr", "[Saksdata.Fakturanr]")]))
    p.st(P, "Slutt", "End", 15, 195)
    p.data(P, "Beløp", "number", x=-150, y=-45)
    p.data(P, "Leverandørstatus", "text", x=-150, y=15)
    p.data(P, "Grense manuell godkjenning", "number", grense, x=-150, y=75)
    p.data(P, "Godkjenner e-post", "text", "faktura-godkjenning@firma.no", env=True, x=-150, y=135)
    return p


def build_adresse():
    p = Proc("Kunde - Adresseendring", "process",
             "Oppdaterer kundeadresse i CRM fra arbeidskø og sender bekreftelse på e-post.")
    p.page("Oppdater adresse")
    M = None
    p.st(M, "Start", "Start", 15, -105, "Hent neste sak")
    p.st(M, "Hent neste sak", "Action", 15, -45, "Sak funnet?", action("Work Queues", "Get Next Item",
         [("text", "Queue Name", "[Kønavn]")],
         [("flag", "Item Found", "Sak funnet"), ("text", "Item ID", "Sak ID"), ("collection", "Data", "Saksdata")]))
    p.st(M, "Sak funnet?", "Decision", 15, 15, body=decision("[Sak funnet]"), ontrue="Oppdater adresse", onfalse="Slutt")
    p.st(M, "Oppdater adresse", "SubSheet", 15, 75, "Merk fullført", subsheet(p, "Oppdater adresse"))
    p.st(M, "Merk fullført", "Action", 15, 135, "Hent neste sak",
         action("Work Queues", "Mark Completed", [("text", "Item ID", "[Sak ID]")]))
    p.st(M, "Slutt", "End", 135, 15)
    p.data(M, "Kønavn", "text", "Kunde Adresseendring", x=-150, y=-105)
    p.data(M, "Sak funnet", "flag", "False", x=-150, y=-45)
    p.data(M, "Sak ID", "text", x=-150, y=15)
    p.st(M, "Saksdata", "Collection", -150, 75, body="<datatype>collection</datatype><collectioninfo>"
         '<field name="Kundenr" type="text" /><field name="Ny adresse" type="text" /><field name="E-post" type="text" />'
         "</collectioninfo><private /><alwaysinit />")
    P = "Oppdater adresse"
    p.st(P, "Start", "Start", 15, -105, "Oppdater i CRM")
    p.st(P, "Oppdater i CRM", "Action", 15, -45, "Send bekreftelse", action("CRM - Kunde", "Oppdater adresse",
         [("text", "Kundenr", "[Saksdata.Kundenr]"), ("text", "Adresse", "[Saksdata.Ny adresse]")]))
    p.st(P, "Send bekreftelse", "Action", 15, 15, "Slutt", action("Outlook - E-post", "Send e-post",
         [("text", "Til", "[Saksdata.E-post]"), ("text", "Emne", '"Adressen din er oppdatert"')]))
    p.st(P, "Slutt", "End", 15, 75)
    return p


def build_object(name, narrative, app, actions):
    """actions: list of (page, inputs[(type,name)], outputs[(type,name)], steps[(stagetype, elementname, expr/outstage)])"""
    p = Proc(name, "object", narrative)
    elems = sorted({e for _, _, _, steps in actions for _, e, _ in steps})
    p.appdef = ("<appdef><apptypeinfo><id>Win32Launch</id><parameters>"
                f'<parameter><name>Path</name><value>{escape(app)}</value></parameter></parameters></apptypeinfo>'
                + "".join(f'<element name={quoteattr(e)}><id>{gid(name, "el", e)}</id><type>Edit</type><basetype>Edit</basetype>'
                          f'<datatype>text</datatype><diagnose>False</diagnose><attributes>'
                          f'<attribute name="WindowText" inuse="True"><ProcessValue datatype="text" value={quoteattr(e)} /></attribute>'
                          f'<attribute name="ClassName" inuse="True"><ProcessValue datatype="text" value="Edit" /></attribute>'
                          f"</attributes></element>" for e in elems)
                + "</appdef>")
    p.page("Clean Up")
    p.st(None, "Start", "Start", 15, -105, "Slutt")
    p.st(None, "Slutt", "End", 15, 90)
    p.st("Clean Up", "Start", "Start", 15, -105, "Slutt")
    p.st("Clean Up", "Slutt", "End", 15, 90)
    for page, ins, outs, steps in actions:
        p.page(page, published=True)
        body = "<inputs>" + "".join(f'<input type="{t}" name={quoteattr(n)} stage={quoteattr(n)} />' for t, n in ins) + "</inputs>"
        first = f"{steps[0][0]} {steps[0][1]}"
        p.st(page, "Start", "Start", 15, -105, first, body)
        for i, (typ, el, val) in enumerate(steps):
            nxt = f"{steps[i+1][0]} {steps[i+1][1]}" if i + 1 < len(steps) else "Slutt"
            eid = gid(name, "el", el)
            if typ == "Write":
                b = f'<steps><step expr={quoteattr(val)}><element id="{eid}" /></step></steps>'
            elif typ == "Read":
                b = f'<steps><step stage={quoteattr(val)}><element id="{eid}" /><action><id>GetText</id></action></step></steps>'
            else:
                b = f'<steps><step><element id="{eid}" /><action><id>Press</id></action></step></steps>'
            p.st(page, f"{typ} {el}", typ, 15, -45 + 60 * i, nxt, b)
        ob = "<outputs>" + "".join(f'<output type="{t}" name={quoteattr(n)} stage={quoteattr(n)} />' for t, n in outs) + "</outputs>"
        p.st(page, "Slutt", "End", 15, 90 + 60 * len(steps), body=ob)
        for j, (t, n) in enumerate(ins + outs):
            p.data(page, n, t, x=-150, y=-105 + 60 * j)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grense", default="50000")
    ap.add_argument("--op", default=">")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    items = [
        build_faktura(a.grense, a.op),
        build_adresse(),
        build_object("SAP - Faktura", "Fakturahandlinger i SAP GUI.", r"C:\Program Files\SAP\saplogon.exe",
                     [("Godkjenn faktura", [("text", "Fakturanr")], [],
                       [("Write", "Fakturanr felt", "[Fakturanr]"), ("Navigate", "Godkjenn knapp", "")])]),
        build_object("SAP - Leverandør", "Leverandøroppslag i SAP GUI.", r"C:\Program Files\SAP\saplogon.exe",
                     [("Hent status", [("text", "Leverandørnr")], [("text", "Status")],
                       [("Write", "Leverandørnr felt", "[Leverandørnr]"), ("Navigate", "Søk knapp", ""),
                        ("Read", "Status felt", "Status")])]),
        build_object("Outlook - E-post", "Sender e-post via Outlook.", r"C:\Program Files\Microsoft Office\OUTLOOK.EXE",
                     [("Send e-post", [("text", "Til"), ("text", "Emne")], [],
                       [("Write", "Til felt", "[Til]"), ("Write", "Emne felt", "[Emne]"), ("Navigate", "Send knapp", "")])]),
    ]
    for p in items:
        ext = "bpprocess" if p.kind == "process" else "bpobject"
        (OUT / f"{p.name}.{ext}").write_text(p.render(), encoding="utf-8", newline="")
    env = {"_kilde": "MOCK av BPAEnvironmentVar (DEV)",
           "Godkjenner e-post": "faktura-godkjenning@firma.no"}
    (OUT / "miljovariabler.json").write_text(json.dumps(env, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Skrev {len(items)} rå eksportfiler til {OUT}")


if __name__ == "__main__":
    main()
