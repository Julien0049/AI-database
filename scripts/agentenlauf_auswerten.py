"""Convert agent answers (agententest/ausgabe/vNN_dK.json) into the v19 results format and save to results/.

Same post-processing as the pipeline: aidb.check (quote check) and aidb.render (footnotes).
v22: reports = all 58; v23: reports = the v19 selection per question.
Usage: .venv/bin/python scripts/agentenlauf_auswerten.py v22 "description" <agent workspace folder>
"""
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else pathlib.Path(__file__).resolve().parent / "agententest"
sys.path.insert(0, str(ROOT / "app"))
import aidb  # noqa: E402

version, beschreibung = sys.argv[1], sys.argv[2]
reports, _ = aidb.load_reports(ROOT / "data/synthetic_reports")
v19 = json.load(open(ROOT / "results/ergebnisse_google_gemini-2.5-pro_2026-11-14_v19.json"))
fragen = {e["nr"]: (e["frage"], e["berichte_im_prompt"]) for e in v19["ergebnisse"]}

out = []
for k in (1, 2, 3):
    f = W / "ausgabe" / f"{version}_d{k}.json"
    answers = {a["nr"]: a["antwort"] for a in json.load(open(f))} if f.exists() else {}
    for nr, (frage, auswahl) in sorted(fragen.items()):
        rep = reports if version == "v22" else {rid: reports[rid] for rid in auswahl}
        e = {"durchlauf": k, "nr": nr, "frage": frage,
             "berichte_im_prompt": sorted(rep, key=lambda r: int(r[1:])), "roh": json.dumps(answers.get(nr), ensure_ascii=False)}
        if nr in answers:
            try:
                text, quellen, probleme = aidb.render(aidb.check(json.loads(e["roh"]), rep), rep)
                e["antwort"] = {"text": text, "quellen": quellen, "probleme": probleme}
            except Exception as ex:  # malformed answer counts as unusable
                e["fehler"] = str(ex)
        out.append(e)

d = {"versuch": beschreibung, "modell": "Claude Opus 5.5 (Agent, claude-opus-5-5)", "zeitpunkt": datetime.datetime.now().isoformat(timespec="seconds"),
     "durchlaeufe": 3, "berichte": len(reports), "kosten_usd": 0, "systemprompt": (ROOT / "app/prompt_antwort.txt").read_text(),
     "ergebnisse": out}
target = ROOT / "results" / f"ergebnisse_claude-opus-5-5-agent_{datetime.date.today()}_{version}.json"
assert not target.exists(), f"{target} exists, not overwriting"
target.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(target)
