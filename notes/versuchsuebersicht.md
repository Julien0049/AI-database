# Versuchsübersicht

Alle Versionen mit Änderung und Ergebnis (Kurzfassung; Einzelbewertungen in `results/bewertung_*.md`, Einordnung im technischen Bericht, Abschnitt 6). Bis v21 aus den Policy-Brief-Notizen übernommen (vollständige Notizen: `verlauf/policy_brief_notes.md`).

| Version | Änderung | Ergebnis |
|---|---|---|
| v1 | 5 Berichte, 6 Fragen, alle Berichte im Prompt | 5/6 erfüllt |
| v2 | 10 Berichte (Fahrzeuge dazu), 10 Fragen | 7/10 |
| v3 | Regel: Lücken auch je Teilfrage benennen | 7/10, Regel ohne sichtbare Wirkung |
| v4 | 13 Berichte, Erfahrungsberichte dazu | 11/13 |
| v5 | Regel Erfahrungen vs. Regeln; Quellen mit Titel und Datum; 3 Durchläufe | 31/39; je Durchlauf 9–12 von 13 |
| v6 | Zusammenfassungen und Änderungsverlauf (17 Fragen) | 41/51 |
| v7 | Belege je Satz mit wörtlichem Zitat, automatische Prüfung, Quellen vom Programm | 213/213 Zitate gültig; 44/51 |
| v8 | Regel: exakt und knapp | 45/51; 11 % kürzer |
| v9 | 4 Berichte mit abweichendem Format | 43/51; Metadaten korrekt ausgelesen |
| v10 | Widerspruch nur über das Datum auflösbar | 6/6 |
| s1 | Suchtest ohne Sprachmodell, 48 Berichte, 25 Fragen: Stichwort vs. Bedeutung vs. Kombination | alle nötigen Berichte unter den ersten 5: 50 % / 79 % / 67 %; unter den ersten 10: 58 % / 88 % / 83 % |
| s2 | Suche nach Abschnitten aus zwei Sätzen statt ganzer Berichte | Bedeutung: unter den ersten 5: 79 % → 83 %, unter den ersten 10: 88 % → 83 %; kein klarer Gewinn |
| s3 | Thema erweitern: zu den besten Treffern ihre ähnlichsten Berichte dazunehmen (gleiche Trefferzahl) | kein Gewinn; unter den ersten 3: 71 % → 62 % bzw. 46 % |
| s4 | größeres Embedding-Modell (e5-large, ca. 2,2 GB statt 470 MB) | kein Gewinn; unter den ersten 5: 79 % wie das kleine Modell, unter den ersten 10: 83 % statt 88 % |
| s5 | Rang aller nötigen Berichte in der ganzen Rangliste (bis k = 30) | Bedeutung: @20 92 %, @30 96 %; Gäste-Zusammenfassung: nötige Berichte auf Platz 23–42 von 48 |
| v11 | Antwortlauf: alle 48 Berichte im Prompt, 25 Fragen (Vergleichsbasis) | 64/75 erfüllt, 0 falsch; 277 s |
| v12 | wie v11, aber je Frage nur die 5 besten Treffer der Suche nach Bedeutung | 51/75 erfüllt, 3 mit überholtem Stand als aktuell; 269 s |
| Import | 6 Berichte als Word und PDF erzeugt und wieder eingelesen | Word wie Markdown; PDF: Text und Datum vollständig, Titel in 4 von 4 Fällen verloren (nur Dateiname) |
| v13 | statt Suche: Modell sichtet alle Berichte in Paketen zu 10 auf Relevanz, antwortet nur aus den ausgewählten | 57/75 erfüllt, 2 nicht erfüllt; nötige Berichte in 129 von 132 Fällen dabei; 35 s je Frage, 7,36 USD |
| v14 | Aussagen-Datenbank: jeder Bericht einmal beim Eingang in Einzelaussagen (Thema, Art, Kontext, Zitat) zerlegt; Suche über Aussagen; kein Antwortlauf | 48 Berichte → 160 Aussagen, 55 Themen; 1,01 USD einmalig, ca. 16 s je Bericht; 157/160 Zitate bestätigt; Suche @5 83 % (s5: 79 %), @3 58 % (71 %); Themen meist einheitlich, Beamer und Gäste zersplittert |
| v14b | Themensuche: alle Aussagen der Themen der besten Treffer; Zitatprüfung mit Auslassungen (kostenlos) | 160/160 Zitate bestätigt; Themensuche findet nicht mehr als die Suche nach besten Aussagen (Themen der besten 10: 88 % bei 8,4 Berichten), liefert aber alle Stände eines Themas mit; beste 40 Aussagen: 96 %; Gäste-Zusammenfassung von keiner Variante vollständig gefunden |
| v15 | Antwortlauf: statt ganzer Berichte die 40 besten Aussagen (mit Titel, Datum, Art, Originalstelle) | 50/75 erfüllt, 0 nicht erfüllt (v11 64, v12 51, v13 57); 2,18 USD (ca. 3 Cent je Frage statt 10 in v13); Teilschritte alter Verfahren beigemischt (Fragen 1, 2, 16), Störinhalte bei gezielten Fragen |
| v16 | Aussagen zum Finden, Berichte zum Antworten: die 40 besten Aussagen bestimmen die Berichte, das Modell bekommt diese vollständig (im Mittel 20 von 48) | **58/75** erfüllt, 0 nicht erfüllt (v11 64, v13 57, v15 50); 1,78 USD (ca. 2,4 Cent je Frage); alte Teilschritte nicht mehr beigemischt; Verluste durch Störberichte (Fragen 14, 15) und die nicht gefundenen Gäste-Berichte (Frage 25) |
| dataset-v4 | 10 lange, fiktive Berichte aus militärischem Lehrgangs- und Übungsbetrieb (241–1.125 Wörter, zusammen 6.113 Wörter), Fragen 26–34, Varianten 10b/14b/21b; Nachtragstest: nur neue Berichte eingelesen | Nur die 10 neuen Berichte verarbeitet (48 unverändert), 199 Aussagen, 0,82 USD, ca. 58 s je Bericht; alle versteckten Regeln mit Kontext erfasst; Suche: nötige Berichte der Fragen 26–34 jeweils auf Platz 1, insgesamt @10 94 % |
| v17 | Aufbau v16 auf dataset-v4 (58 Berichte, 34 Fragen) | Neue Fragen zu langen Berichten 26/27 erfüllt; Nachtragstest: neue Stände (Fahrzeugportal, VA-3, Mängelmeldung) sofort richtig; Fragen 1–25: 48/75 (v16: 58) wegen Kontextvermischung (Biwak-Erfahrungen in Winterseminar-Antworten) und einem Testfehler (21b); 2,86 USD, ca. 2,8 Cent je Frage |
| v18 | Antwortregel 8: Aussagen aus anderem Kontext nur mit ausdrücklicher Kennzeichnung (Nutzerentscheidung) | **83/102** erfüllt (v17: 74), 2 nicht erfüllt; Kontextvermischung weitgehend behoben (Fragen 11, 12, 14, 31); Nebenwirkung: mehr gekennzeichnete Zusätze, etwas längere Antworten; 3,11 USD |
| v19 | Regel 8 verschärft: nur der gefragte Kontext, Ausnahmen als ein gekennzeichneter Satz (Nutzerentscheidung) | 81/102 erfüllt, **5 nicht erfüllt** (v18: 83/2); Zusammenfassungen 23 % kürzer (135 statt 175 Wörter), Biwak-Inhalte aus Seminarantworten verschwunden; aber neuer Stand (Beamer) als „abweichender Kontext“ abgetan und alter Stand beibehalten; 3,14 USD |
| Aktualitätsprüfung | Programmregel ohne Modell an 288 vorhandenen Antworten (v17–v19): Beleg → Aussage → neuere Regel zu gleichem Thema und Kontext? | Alle 10 bekannten Fehler erkannt; Fehlalarme 7 % (ohne Kontext-/Bestätigungsfilter 46 %); Schwellen an denselben Daten abgestimmt, daher optimistisch; kostenlos |
| v20 | Lokales Modell Gemma 3 4B auf dem eigenen Mac (M2, 8 GB), vollständig offline, sonst wie v19; 1 Durchlauf | **1/34 erfüllt** (inhaltlich 5/34), 23 nicht erfüllt, davon 8 technische Ausfälle (Gemini v19: 79 % erfüllt); 74 s je Frage; 0 Verbindungen nach außen, Internet durchgehend getrennt; 0 USD |
| v21 | Größenleiter offener Modelle über OpenRouter (Gewichte frei verfügbar, im Eigenbetrieb gleiche Qualität), sonst wie v19 | inhaltlich falsch: Gemma 3 27B 29 %, gpt-oss-120b 11 %, Qwen3.5-397B 9 %, Gemini 2.5 Pro 5 % (v19); Kosten 0,06–1,56 USD je Lauf; Programmprüfung erkennt bei offenen Modellen nur 30–56 % der Fehler |
| v22/v23 | Claude-Agent (Opus 5.5) ohne Projektwissen, nur Berichte, Fragen und Regeln 1–8; v22 freie Suche in allen Berichten, v23 gleiche Berichtsauswahl wie Gemini | 0 % unbrauchbar in beiden Läufen (Gemini v19: 5 %); Hand v23 93/9/0, v22 96/6/0; Reste: Störinhalte, Auswahllücke bei der Gäste-Frage (v23); nur Cloud, Claude hat Daten und Bewertung selbst erstellt |
