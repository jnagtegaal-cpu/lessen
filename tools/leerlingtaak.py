#!/usr/bin/env python3
"""Leerlingtaken (leerlingopdrachten) klaarzetten, bekijken en afsluiten vanaf de commandoregel.

Doet hetzelfde als leerlingopdrachten.html, zodat Claude het vanuit een gesprek kan doen.
Zie LESFORMAAT.md ("Leerlingopdrachten").

  python3 tools/leerlingtaak.py lijst                         # wat staat klaar, en voor wie
  python3 tools/leerlingtaak.py klaar <opdracht-id>           # klaarzetten voor iedereen
  python3 tools/leerlingtaak.py klaar <opdracht-id> 7A 7B     # alleen voor deze letters
  python3 tools/leerlingtaak.py voor <kamer> 7A 7B 8C         # andere letters voor een opdracht die klaarstaat
  python3 tools/leerlingtaak.py voor <kamer> iedereen         # weer voor iedereen
  python3 tools/leerlingtaak.py af <kamer>                    # af en archiveren
  python3 tools/leerlingtaak.py archief                       # de laatste rondes, ook afgesloten (met kamercode)
  python3 tools/leerlingtaak.py antwoorden <kamer>            # per vraag de foute en bijna-goede antwoorden
  python3 tools/leerlingtaak.py goed <kamer> 7C 3             # vraag 3 van 7C toch goed rekenen
  python3 tools/leerlingtaak.py fout <kamer> 7C 3             # dat weer terugdraaien
  python3 tools/leerlingtaak.py --proef klaar <id> 7A         # alleen laten zien, niets opslaan

Letters (7A–7P, 8A–8F) staan in opdrachten/klas.json. Nooit namen in de database zetten.
"""
import base64, json, re, secrets, sys, time, unicodedata, urllib.request
from pathlib import Path

MAP = Path(__file__).resolve().parent.parent
PLEK = "KLASTOETS"
TEKENS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def basis():
    t = (MAP / "assets/live-config.js").read_text(encoding="utf-8")
    m = re.search(r'databaseURL:\s*"([^"]*)"', t)
    if not m or not m.group(1):
        sys.exit("De live-functie staat uit (geen databaseURL in assets/live-config.js).")
    return m.group(1).rstrip("/")


PROEF = False


def db(methode, pad, waarde=None):
    url = f"{basis()}/rooms/{pad}.json"
    if PROEF and methode != "GET":
        print(f"  (proef) {methode} rooms/{pad} {json.dumps(waarde, ensure_ascii=False) if waarde is not None else ''}")
        return None
    data = None if methode in ("GET", "DELETE") else json.dumps(waarde).encode()
    req = urllib.request.Request(url, data=data, method=methode, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read() or b"null")


def klas_letters():
    k = json.loads((MAP / "opdrachten/klas.json").read_text(encoding="utf-8"))
    return [l for g in k["groepen"] for l in g["letters"]]


def opdrachten():
    o = json.loads((MAP / "opdrachten/overzicht.json").read_text(encoding="utf-8"))
    return {t["id"]: t for t in o.get("opdrachten", [])}


def check_letters(ruw):
    alle = klas_letters()
    letters = [l.strip().upper() for l in ruw if l.strip()]
    fout = [l for l in letters if l not in alle]
    if fout:
        sys.exit(f"Onbekende letter(s): {', '.join(fout)}. Bestaande letters: {', '.join(alle)}")
    return sorted(set(letters), key=alle.index)


def actief():
    a = db("GET", f"{PLEK}/actief") or {}
    if isinstance(a.get("kamer"), str):  # oud formaat
        a = {a["kamer"]: {"toets": a.get("toets"), "gestart": a.get("gestart")}}
    return a


def lijst():
    ops, a = opdrachten(), actief()
    if not a:
        print("Er staat nu niets klaar.")
        return
    for k, r in sorted(a.items(), key=lambda x: x[1].get("gestart") or 0):
        t = ops.get(r.get("toets"), {})
        kamer = db("GET", k) or {}
        ll = kamer.get("leerlingen") or {}
        klaar = sorted(l for l, d in ll.items() if d.get("ingeleverd"))
        voor = r.get("voor")
        print(f"{k}  {t.get('titel', r.get('toets'))} ({t.get('vak', '?')})"
              f" · {'voor ' + ', '.join(voor) if voor else 'voor iedereen'}"
              f" · ingeleverd: {', '.join(klaar) if klaar else 'nog niemand'}")


def klaar(opdracht_id, letters):
    ops = opdrachten()
    if opdracht_id not in ops:
        sys.exit(f"Onbekende opdracht '{opdracht_id}'. Bestaande: {', '.join(ops) or 'geen'}")
    k = "".join(secrets.choice(TEKENS) for _ in range(8))
    r = {"toets": opdracht_id, "gestart": int(time.time() * 1000)}
    if letters:
        r["voor"] = letters
    oud = db("GET", f"{PLEK}/actief") if not PROEF else None
    if isinstance(oud, dict) and isinstance(oud.get("kamer"), str):  # oud formaat eerst omzetten, net als de app
        db("PUT", f"{PLEK}/actief", {oud["kamer"]: {"toets": oud.get("toets"), "gestart": oud.get("gestart")}})
    db("PUT", f"{k}/info", r)
    db("PUT", f"{PLEK}/geschiedenis/{k}", r)
    db("PUT", f"{PLEK}/actief/{k}", r)
    print(f"✓ '{ops[opdracht_id]['titel']}' staat klaar {'voor ' + ', '.join(letters) if letters else 'voor iedereen'} (kamer {k}).")


def voor(k, letters):
    if k not in actief():
        sys.exit(f"Kamer {k} staat niet klaar. Kijk met 'lijst'.")
    for pad in (f"{k}/info/voor", f"{PLEK}/geschiedenis/{k}/voor", f"{PLEK}/actief/{k}/voor"):
        db("PUT", pad, letters) if letters else db("DELETE", pad)
    print(f"✓ Kamer {k} staat nu klaar {'voor ' + ', '.join(letters) if letters else 'voor iedereen'}.")


def af(k):
    if k not in actief():
        sys.exit(f"Kamer {k} staat niet klaar. Kijk met 'lijst'.")
    nu = int(time.time() * 1000)
    db("PUT", f"{k}/info/gesloten", nu)
    db("PUT", f"{PLEK}/geschiedenis/{k}/af", nu)
    db("DELETE", f"{PLEK}/actief/{k}")
    print(f"✓ Kamer {k} is afgesloten en staat in het archief.")


# ---------- Antwoorden bekijken en goedkeuren (gewone vorm en topo) ----------
def kaal(x):
    return re.sub("[^a-z]", "", unicodedata.normalize("NFD", str(x or "")).encode("ascii", "ignore").decode().lower())


def afstand(a, b):
    v = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        w = [i]
        for j in range(1, len(b) + 1):
            w.append(min(v[j] + 1, w[j - 1] + 1, v[j - 1] + (a[i - 1] != b[j - 1])))
        v = w
    return v[-1]


def ontcijfer(a):
    return json.loads(base64.b64decode(a)[::-1].decode())


def beoordeel(t, v, g, gekeurd):
    """Zoals de app: 'goed', 'spelling', 'goedgekeurd', 'fout' of '' (leeg)."""
    if not str(g or "").strip():
        return ""
    goed = ontcijfer(v["a"])
    norm = lambda x: re.sub(r"\s+", " ", str(x).strip()).lower()
    if any(norm(x) == norm(g) or (t.get("spellingVrij") and kaal(x) == kaal(g)) for x in goed):
        return "goed"
    if t.get("spellingVrij") and kaal(g):
        for x in goed:
            a = kaal(x)
            if afstand(a, kaal(g)) <= (1 if len(a) <= 4 else 2 if len(a) <= 8 else 3):
                return "spelling"
    return "goedgekeurd" if gekeurd else "fout"


def laad_ronde(k):
    kamer = db("GET", k) or {}
    info = kamer.get("info") or {}
    if not info.get("toets"):
        sys.exit(f"Kamer {k} bestaat niet (meer). Kijk met 'lijst' of 'archief'.")
    t = json.loads((MAP / f"opdrachten/{info['toets']}/opdracht.json").read_text(encoding="utf-8"))
    if t.get("soort") in ("woorden", "sommen", "dictee"):
        sys.exit("Dit werkt alleen voor opdrachten in de gewone vorm en voor topografie.")
    return kamer, t


def naam(t, i):
    v = t["vragen"][i]
    return v.get("nr") or str(i + 1)


def antwoorden(k):
    kamer, t = laad_ronde(k)
    ll = kamer.get("leerlingen") or {}
    print(f"{t['titel']} (kamer {k}) · ingeleverd: {', '.join(sorted(l for l, d in ll.items() if d.get('ingeleverd'))) or 'nog niemand'}")
    for i, v in enumerate(t["vragen"]):
        regels = []
        for l, d in sorted(ll.items()):
            g = (d.get("antwoorden") or [""] * len(t["vragen"]))[i] if i < len(d.get("antwoorden") or []) else ""
            b = beoordeel(t, v, g, (d.get("goedgekeurd") or {}).get(f"v{i}"))
            if b and b != "goed":
                regels.append(f"{l}: {g!r} → {b}")
        if regels:
            print(f"\n{naam(t, i)}. {ontcijfer(v['a'])[0]}")
            for r in regels:
                print("   " + r)


def keur(k, letter, nr, aan):
    kamer, t = laad_ronde(k)
    namen = [naam(t, i) for i in range(len(t["vragen"]))]
    if nr not in namen:
        sys.exit(f"Onbekende vraag '{nr}'. Vragen: {', '.join(namen)}")
    letter = check_letters([letter])[0]
    i = namen.index(nr)
    pad = f"{k}/leerlingen/{letter}/goedgekeurd/v{i}"
    db("PUT", pad, True) if aan else db("DELETE", pad)
    print(f"✓ {letter}, vraag {nr}: {'goedgekeurd' if aan else 'weer fout gerekend'}.")


def archief():
    g = db("GET", f"{PLEK}/geschiedenis") or {}
    ops = opdrachten()
    for k, r in sorted(g.items(), key=lambda x: x[1].get("gestart") or 0)[-15:]:
        print(f"{k}  {ops.get(r.get('toets'), {}).get('titel', r.get('toets'))}"
              f" · {time.strftime('%d-%m-%Y %H:%M', time.localtime((r.get('gestart') or 0) / 1000))}{' · af' if r.get('af') else ''}")


def main(a):
    global PROEF
    if a and a[0] == "--proef":
        PROEF, a = True, a[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = a[0], a[1:]
    if cmd == "lijst":
        lijst()
    elif cmd == "klaar" and rest:
        klaar(rest[0], check_letters(rest[1:]))
    elif cmd == "voor" and len(rest) >= 2:
        voor(rest[0], None if rest[1].lower() == "iedereen" else check_letters(rest[1:]))
    elif cmd == "af" and rest:
        af(rest[0])
    elif cmd == "archief":
        archief()
    elif cmd == "antwoorden" and rest:
        antwoorden(rest[0])
    elif cmd in ("goed", "fout") and len(rest) == 3:
        keur(rest[0], rest[1], rest[2], cmd == "goed")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
