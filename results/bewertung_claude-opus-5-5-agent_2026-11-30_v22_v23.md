# Bewertung: Claude-Agent (Opus 5.5), v22 und v23 – geht es besser als Gemini 2.5 Pro?

**Status:** Agentenbewertung (Claude), vom Nutzer noch zu prüfen.
**Anlass:** Idee der Kursleitung (30.11.2026): Ein Agent ohne Projekthistorie bekommt nur die Berichte und die Fragen. Erreicht er auf Anhieb 100 %, und ist er besser als Gemini 2.5 Pro (v19)?
**Läufe:** [v22](./ergebnisse_claude-opus-5-5-agent_2026-11-30_v22.json) und [v23](./ergebnisse_claude-opus-5-5-agent_2026-11-30_v23.json), 30.11.2026, je drei Durchläufe (drei unabhängige Agenten), 34 Fragen, 58 Berichte (`dataset-v4`).

## Aufbau

- **Agent:** Claude Opus 5.5 (`claude-opus-5-5`) als Unteragent in Claude Code, ohne Gesprächsverlauf. Jeder Durchlauf ein eigener Agent, der alle 34 Fragen nacheinander beantwortet.
- **Arbeitsordner außerhalb des Repositorys:** die 58 Berichte als `B1.md` … `B58.md` (Kennungen wie im Programm, Dateinamen ohne Datum oder Thema), `fragen.json` (nur Fragetext, wie in v19) und `regeln.txt` (= `app/prompt_antwort.txt`, Antwortregeln 1–8 mit JSON-Format). Nicht im Ordner: Kriterien, Fallenkatalog, nötige Berichte, frühere Ergebnisse.
- **v22 – freie Suche:** Der Agent durchsucht und liest alle 58 Berichte selbst. Alle drei Agenten lasen nach eigener Angabe alle Berichte vollständig (zusammen rund 65 KB).
- **v23 – gleiche Auswahl wie Gemini:** Je Frage ein Ordner mit genau den Berichten, die Gemini in v19 erhielt (Berichte der 40 besten Aussagen, im Mittel 18,5). Einzige Abweichung zu v19: das Modell (und dass es als Agent mit Werkzeugen statt in einer einzelnen Anfrage arbeitet).
- **Auswertung wie im Programm:** Die JSON-Antworten durchlaufen `aidb.check` (Zitatprüfung) und `aidb.render` (Fußnoten); Skript `scripts/agentenlauf_auswerten.py`.

## Maßstab

- Regelbasiert: `scripts/regelbewertung.py` (Pflicht-/verbotene Inhalte, wie v21).
- Handbewertung wie v19 (erfüllt / teilweise / nicht erfüllt; Störinhalte = teilweise; kritischer Fehler = nicht erfüllt).

## Kennzahlen (je 102 Antworten)

| Kennzahl | Gemini 2.5 Pro (v19) | Claude-Agent, gleiche Auswahl (v23) | Claude-Agent, freie Suche (v22) |
|---|---|---|---|
| Regelbasiert erfüllt | 97 (95 %) | 102 (100 %) | 102 (100 %) |
| Hand: erfüllt / teilweise / nicht erfüllt | 81 / 16 / 5 | **93 / 9 / 0** | **96 / 6 / 0** |
| Unbrauchbar (kritischer Fehler) | 5 % | **0 %** | **0 %** |
| Nicht bestätigte Zitate | 10 | 0 (von 400+) | 0 (von 413) |
| Wörter je Antwort (Median) | 43,5 | 42,5 | 40 |
| Dauer | ~6 s je Frage | ~4–6 min je 34 Fragen | ~3–4 min je 34 Fragen |
| Kosten | 3,14 USD | über Claude-Abo, nicht gemessen | über Claude-Abo, nicht gemessen |

**„Teilweise“ im Einzelnen:**
- v22: Frage 15 (3×) Winterdienst in der Winter-Zusammenfassung (Störinhalt, bei Gemini ebenso); Frage 25 (3×) allgemeine Fundsachen-Regel in der Gäste-Zusammenfassung.
- v23: Frage 15 (3×) Winterdienst; Frage 25 (3×) unvollständig (WLAN-Gültigkeit, Verlustmeldung, Freigabe ab 9 Uhr fehlen, weil die Auswahl diese Berichte nicht enthielt); Frage 27 (2×) zusätzlich die Standortregel, obwohl nur nach der Übung gefragt war; Frage 4 (1×) Zusatz zum Verfahren für Materialsets.

## Beobachtungen

- **Keine überholte Regel als gültig.** Die fünf v19-Fehler (Fragen 10b, 21b) traten in keiner der 204 Claude-Antworten auf: Beamer immer über das IT-Ticket, Fahrzeug immer drei Werktage über das Portal, ohne „vollgetankt“ als Standortregel.
- **Verantwortung jetzt ausdrücklich offen** („wer verantwortlich ist, sagen die Berichte nicht“) statt nur indirekt verneint – eine bekannte Schwäche aller früheren Läufe.
- **Die Auswahl begrenzt:** Mit derselben Auswahl wie Gemini fehlt bei der Gäste-Frage (25) Inhalt; mit freier Suche ist die Checkliste vollständig. Die bekannte Schwäche bei themenübergreifenden Sammelfragen liegt also an der Auswahl, nicht am Modell.
- **100 % auf Anhieb:** bei kritischen Fehlern ja (0 von 204), bei vollständig fehlerfreien Antworten nein (94 % bzw. 91 %). Die Reste sind Störinhalte und Auswahllücken, keine falschen Regeln.

## Grenzen

- **Befangenheit:** Testberichte, Fallen, Kriterien und Bewertung stammen von Claude; hier wurde ein Claude-Modell bewertet. Die regelbasierte Bewertung (100 %) ist unabhängig vom bewertenden Modell, aber großzügiger.
- **Anderer Aufbau:** Der Agent arbeitet mit Werkzeugen, prüft seine Zitate selbst per Skript und liest in v22 die ganze Sammlung. Das geht bei 58 kurzen Berichten, nicht bei Tausenden. v22 zeigt die Obergrenze, nicht ein skalierbares Verfahren.
- **Nicht im geschlossenen Netz betreibbar:** Claude läuft nur in der Cloud. Für die Empfehlung (offenes Modell auf eigener Hardware) zeigt der Lauf, was mit einem Spitzenmodell erreichbar ist, nicht was im Eigenbetrieb erreichbar ist.
- **Einhaltung der Grenzen nur angewiesen:** Dass die Agenten nur den Arbeitsordner lasen, beruht auf ihrer Anweisung und eigenen Angaben, nicht auf technischer Sperre. In v23 lasen zwei Agenten jeden Bericht nur einmal (gleicher Inhalt in allen Ordnern), belegten aber nur aus dem Ordner der jeweiligen Frage (per Skript geprüft).
- **Kosten und Zeit nicht vergleichbar:** über das Claude-Abo, nicht über OpenRouter; ein Durchlauf benötigte rund 100.000–120.000 Token.
- Ein Lauf mit je drei Durchläufen; 58 fiktive Berichte, 34 Fragen; Ergebnisse gelten nur für diese Datensatzgröße.
