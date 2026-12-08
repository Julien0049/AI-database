# AI-Supported Database for After-Action Reports – Technical Report on the Proof of Concept

*Long version accompanying the policy brief. Status: 3 December 2026 (English version of `technischer_bericht_de.md`). For readers who want to follow the architecture, experiments and limits in detail or continue the work. All figures are measured unless marked as an estimate or a proposal. Source code, test reports, raw data and individual evaluations are publicly available on GitHub: https://github.com/Julien0049/AI-database (paths in this report refer to this repository; results are in `results/`). The test reports, questions and answers are in German; quoted examples are translated. Recorded example answers with footnotes and a warning, switchable English/German: https://claude.ai/artifact/Q858wzcfLoHo2rX6qNvSmB*

---

## 1. Summary

After-action reports (AARs) are meant to pass on experience. In practice they are hard to use: nobody reads every report, rules change unnoticed, and differing experiences get lost. This proof of concept (PoC) tests whether an AI assistant can reliably answer questions about a collection of reports: with sources, with the most recent rule, honest about gaps – and in a way that also works for large collections and without an internet connection.

The result is a local browser chat that answers questions about a folder of reports. Over about twenty test rounds it was tested with 58 fictional, unclassified test reports (including ten long reports from a fictional training and exercise environment) and 34 test questions with built-in traps.

Key results:

- **Sources can be checked.** Every statement is backed by a verbatim quote; the program checks each quote against the report and adds title and date as a footnote. Invented sources occurred only once, in a case where no reports were found; that case has been blocked since.
- **The newest rule wins most of the time.** With an established commercial cloud model (Gemini 2.5 Pro), only 5 % of answers were unusable; in each of them an older rule appeared as valid. A program check additionally warns about possibly outdated statements.
- **The approach scales.** Each report is broken down once on arrival into short individual statements ("index cards") at 2–9 US cents per report. After that, a question costs about 3 cents and takes about 20 seconds, regardless of the size of the collection. New reports are picked up automatically.
- **Offline operation is technically proven** – a complete test run without internet and without any connection to the outside. A small model on a laptop, however, gave 59 % unusable answers.
- **Model size decides, but the curve flattens.** Open models that could be self-hosted: 30 % unusable answers at 27 billion parameters, 13 % at about 120 billion (one large graphics card), 11 % at about 400 billion (server with eight cards).
- **With a stronger model, no unusable answers occurred.** A Claude agent (Opus 5.5) without project knowledge gave no unusable answer in 102 answers when given the same selection of reports (Gemini: 5 %). The remaining limit then lies in selecting the reports, not in the model. Claude, however, is available only in the cloud; with the open models that can be run on our own network today (13 % unusable), the model remains the main limit.

Recommendation: prepare a pilot with real, unclassified AARs on own hardware inside the closed network, using an open model of the 120-billion class, a uniform filing format, and mandatory sources and warnings.

---

## 2. Background and Goal

### 2.1 Problem

AARs record what went well and what did not. Their value depends on later readers finding the relevant experience. Three obstacles stand in the way:

1. **Volume:** The number of reports grows faster than anyone can read them.
2. **Change over time:** Rules and procedures change, often only in passing in a report on a different topic. Whoever finds the older report acts on an outdated rule.
3. **Context:** The same terms mean different things in different situations (returning a vehicle in garrison or at the training area).

### 2.2 Requirements

The requirements were gathered at the start in an interview with the project owner and refined during the project (confirmed version in `AGENTS.md`):

- The report collection is the **only source of knowledge**; no additions from model knowledge or the internet.
- For **rules and procedures**, the most recent comparable rule determines the answer; older versions appear only when the question explicitly asks about changes.
- For **experiences**, differing views are given side by side; the date alone does not give one priority.
- Statements from a **different context** than the one asked about only with explicit marking.
- **Missing evidence** is stated openly; gaps are not filled.
- **Sources** with title and date as footnotes; answers precise and concise.
- **New reports** are picked up automatically, without manual import.

### 2.3 Setting

- Fictional, unclassified test data only. For most experiments the PoC sends report text to a cloud model; classified content is therefore excluded.
- Hardware: a standard laptop (Apple M2, 8 GB memory).
- Answer model during development: Gemini 2.5 Pro via the broker service OpenRouter.
- Goal for later use: operation on own hardware inside a closed network, without internet.

---

## 3. Terms in Brief

| Term | Meaning in this report |
|---|---|
| **Language model** | A program that reads and generates text. It was trained on large amounts of text and computes the most likely continuation. |
| **Parameters / weights** | The fixed numbers a model consists of. Set during training, unchanged afterwards. Their number is the model's "size" (e.g. 120 billion). |
| **Layer** | A model consists of many identically built layers in sequence; each processes the text with large tables of numbers – the weights. |
| **Mixture-of-experts model** | A model made of many sub-models, of which only a few compute for each word. Name e.g. "397B-A17B": 397 billion parameters in total, 17 billion active. Memory is needed for all of them, computing time mainly for the active ones. |
| **Compression (bits)** | How precisely each number is stored. 16 bits = 2 bytes per parameter, 8 bits = 1 byte, 4 bits = 0.5 bytes. Fewer bits save memory and cost some quality. |
| **Token** | The text unit models compute with (roughly part of a word). A request in this PoC contains about 6,000 tokens on average. |
| **Prompt** | The instructions and texts the model receives with each question. Here: answer rules plus the selected reports. |
| **Search by meaning** | A small auxiliary model translates texts and the question into series of numbers; similar meaning gives similar numbers. This finds matching passages even without identical words. |
| **Graphics memory** | For a model to answer quickly, all weights must sit in the memory of the graphics card. Graphics memory therefore decides which model a given piece of hardware can carry. |

---

## 4. System Architecture

### 4.1 Data flow

1. **Filing folder:** Reports are stored as Markdown, text, Word or PDF in a designated folder.
2. **Automatic sync:** Before every question the program uses a fingerprint of each file to check what is new, changed or removed. Only new material is processed.
3. **Breakdown into statements:** The model breaks each new report once into individual statements with topic, type (rule, experience, unclear, other), context and verbatim quote. The program reads title and date from the report itself. The result is a persistent database.
4. **Selection:** For each question the program finds the 40 statements that match best in content (search by meaning, local). The reports they come from go to the model in full (on average about 18 to 20 reports).
5. **Answer:** The model answers under fixed rules and backs every sentence with a report ID and a verbatim quote.
6. **Program checks:** Each quote is checked against the report; title and date are added as footnotes. In addition, the program checks whether a newer rule exists on the same topic in the same context and warns if so.
7. **Interface:** Browser chat with footnotes, warnings and a log of all questions.

### 4.2 Components

| File | Task |
|---|---|
| `app/app.py` | Interface (Streamlit), automatic sync before every question |
| `app/aidb.py` | Read reports (Markdown, text, Word, PDF), detect title and date, request the answer, check quotes, add footnotes |
| `app/aussagen.py` | Statement database (SQLite), sync via fingerprints, breakdown by the model |
| `app/suche.py` | Selection of reports, check for possibly outdated statements |
| `app/prompt_antwort.txt`, `prompt_aussagen.txt` | Answer rules (8 rules) and instructions for the breakdown |

### 4.3 Hard program rules instead of trusting the model

One principle emerged over the course of the project: **Whatever can be verified belongs in the program, not in the instructions to the model.** Implemented:

- The program, not the model, reads title and date.
- Every quote is checked for verbatim occurrence.
- Without matching reports the model is not asked at all (otherwise, in one experiment, it invented a rule including a quote).
- New files are detected via fingerprints.
- Possibly outdated statements are detected and flagged using the date, topic and context stored in the database.

Language understanding – meaning, context, summarising – stays with the model.

---

## 5. Test Data and Evaluation

### 5.1 Test reports

The test data were extended step by step and frozen at each stage:

| Version | Reports | Content |
|---|---|---|
| dataset-v1 | 5 | Return of equipment |
| dataset-v2 | 13 | plus vehicle loans, experiences with winter clothing |
| dataset-v3 | 48 | plus distractor reports (similar words, unrelated topics), several versions of a rule on one topic, longer seminar reports, format variants |
| dataset-v4 | 58 | plus ten long reports (241–1,125 words) from a fictional training and exercise environment: vehicle service, rations, winter bivouac, visitors' day, medical cover for range training, radios, barracks room inspection, external instructors, classroom equipment |

Built-in traps (catalogue in `data/synthetic_reports/README.md`):

- Rules that change, sometimes without any linguistic hint; the newer report comes before the older one in the collection.
- A new rule mentioned only in passing, e.g. in section 4.3 of a long report.
- "Previously …" phrasing and sentences that only make sense with the preceding paragraph.
- Restrictions placed far away from the rule ("applies to exercises only").
- Similar words in a different context (room keys after evening seminars vs. barracks room keys).
- Differing experiences (down jacket vs. layering).
- Missing dates, dates only in the signature, reference lines with an older date.
- Questions the reports do not answer.

All reports are explicitly fictional. Weapons and tactics appear only at a general, publicly known level.

### 5.2 Test questions

34 test questions (`data/synthetic_reports/test_questions.md`), each with expected sources, a draft answer and criteria: targeted questions, summaries, questions about changes, and questions the reports cannot answer. For the add-on test, three questions have adjusted expectations from dataset-v4 onwards, because new reports change the current rule.

### 5.3 Evaluation

- **Manual grading (v1–v20):** each answer as met, partly met or not met. "Not met" means a critical error: an outdated rule presented as valid, an invented rule or no usable answer. Such answers are called *unusable* in this report. From v11 onwards, distractor content (related but not asked-for content) also counts as "partly met".
- **Rule-based grading (v21):** required and forbidden content per question (`scripts/regelbewertung.py`). For "not met" it matches the manual grading exactly (checked on two runs); for "met" it is more lenient because it does not detect distractor content. The hard metric in the model comparison is therefore the share of unusable answers.
- Each version usually ran three times to make variation visible.
- Grading was done by an AI agent (Claude) against fixed criteria; the project owner spot-checks.

---

## 6. Experiments

### Phase A – Answer rules and sources (v1–v10, 5 to 13 reports)

*Question:* Does a model follow rules on recency, context and gaps when it sees all reports?

- The basic function worked from the start: 5 of 6 (v1) up to 11 of 13 (v4) questions met.
- A rule distinguishing rules from experiences was effective (v5): views were placed side by side.
- **A verbatim quote for every sentence (v7):** 213 of 213 quotes were genuine. Since then the program adds title and date.
- Shorter answers through a rule "precise and concise" (v8: 11 % shorter).
- The program read differing formats correctly (date in the signature, missing heading) (v9).
- **Date test (v10):** Two reports contradict each other without any linguistic hint; the newer one comes first and has the lower ID. The model chose the newer rule in 6 of 6 cases.

*Conclusion:* With all reports in view, a strong commercial model (Gemini 2.5 Pro) follows the rules. What happens with large collections remained open.

### Phase B – Search with more reports (s1–s5, v11–v13, 48 reports)

*Question:* Large collections do not fit into one request. Does a search step in front of the model find the necessary reports?

- **Search tests without a model (s1–s5):** Search by meaning found all necessary reports among the top five for 79 % of questions, keyword search only for 50 %. Smaller search units, topic expansion and a larger search model brought no gain. Failures always concerned summaries and new rules mentioned only in passing.
- **Answer runs:** all 48 reports in the prompt: 64 of 75 met (v11); only the top five hits: 51 of 75, three of them with an outdated rule presented as valid (v12). Having the model screen all reports in batches found 129 of 132 necessary reports, but cost 10 cents and 35 seconds per question and brought in plenty of distractor content (v13: 57 of 75).

*Conclusion:* Incomplete selection is the critical risk: if the newer report is missing, the model convincingly reproduces the older rule – with a valid footnote. A plain search over whole reports is not enough; a full screening does not scale.

### Phase C – Statement database (v14–v16)

*Question:* Can the work be shifted from question time to the moment a report arrives?

- **Breakdown on arrival (v14):** 48 reports yielded 160 statements with topic, type, context and quote (1.01 USD once). Rules mentioned in passing were captured as rules in their own right; the model marked uncertain cases as "unclear".
- **Answers from statements only (v15):** cheap (about 3 cents per question) but weaker (50 of 75): sub-steps of old procedures, taken out of context, were mixed in.
- **Statements for finding, reports for answering (v16):** The top 40 statements determine the reports, and the model receives those in full. Result 58 of 75, no outdated rule presented as valid, 2.4 cents per question.

*Conclusion:* The v16 architecture combines the precision of short statements with the context of whole reports. It has been the basis of all experiments and of the interface since.

### Phase D – Long military reports and add-on test (dataset-v4, v17)

*Question:* Does the architecture hold up with long, more realistic reports, and are new reports included without a rebuild?

- **Add-on test during ingestion:** The sync processed only the ten new reports, not the 48 existing ones again (0.82 USD). All buried rule changes (vehicles only via a portal with three working days' notice; digital defect report instead of a form; projector via IT ticket; new rations registration) were captured as rules with the right context, and the search found each of them as the top hit.
- **Date detection:** For 3 of 10 long reports the program initially read the date of a reference line or an exercise day instead of the report date. Fixed (priority for a "Date:" line, then for the signature). In practice, with proper staff work the date sits in the letterhead; the case underlines the value of a uniform filing format.
- **Answer run (v17):** New questions on the long reports: 26 of 27 met. For the older questions a new type of error appeared: **context mixing** – bivouac experiences flowed unmarked into answers about winter seminars.

### Phase E – Context and answer length (v18–v19)

- **Rule 8 (v18):** Statements from another context only with explicit marking. The mixing largely disappeared (83 of 102 met, 2 not met).
- **Length measurement:** As the collection grew, answers became much longer (summaries 109 words with 48 reports → 175 words with 58 reports), because the model includes related material.
- **Rule 8 tightened (v19):** Only the context asked about; one marked sentence only if the question leaves the context open or nothing exists for the context asked about. Summaries became 23 % shorter (135 words). But: in 5 of 102 answers an outdated rule appeared as valid, because the model sometimes dismissed a new rule as "a different context".

*Conclusion:* Context and recency are in tension. Whether a newer report governs the same case is exactly the distinction the model is unsure about – an argument for an additional check in the program.

### Phase F – Program check for outdated statements

- Each source is matched to the corresponding statement in the database. If there is a newer rule with different content on the same topic in the same context, a warning is shown.
- On 288 existing answers (v17–v19): all 10 known errors detected, 7 % false alarms (without the context and confirmation filters: 46 %).
- On answers from other models (v21) the check detected only 30–56 % of errors, because its thresholds were tuned on Gemini answers.
- Tested in the interface: for a wrong answer the warning appeared with title and date of the newer report; for a correct answer no warning appeared.

*Conclusion:* The check is a useful safeguard, not a replacement for a good model.

### Phase G – Offline operation and model size (v20–v21)

- **Offline run (v20):** Gemma 3 4B (Google, 3.4 GB, 4-bit) via the Ollama software on the laptop. The entire run took place with the internet disconnected; a log checked reachability and connections every ten seconds: **0 connections to the outside**. Quality: 59 % unusable answers (35 % wrong in content, 24 % without a usable answer), 74 seconds per question on average.
- **Size ladder (v21):** Open models whose weights are freely available and that could be self-hosted inside a closed network, measured via OpenRouter (quality in self-hosting is the same, provided the same compression is used).

| Model | Parameters (total / active) | Licence | Unusable | of which wrong in content | Cost of 102 answers |
|---|---|---|---|---|---|
| Gemma 3 4B (local, 1 run) | 4 bn | Gemma | 59 % | 35 % | 0 |
| Gemma 3 27B | 27 bn | Gemma | 30 % | 29 % | 0.07 USD |
| gpt-oss-120b | 117 / 5 bn | Apache 2.0 | 13 % | 11 % | 0.06 USD |
| Qwen3.5-397B-A17B | 403 / 17 bn | Apache 2.0 | 11 % | 9 % | 1.56 USD |
| Gemini 2.5 Pro (v19) | not published | proprietary | 5 % | 5 % | 3.14 USD |

The most frequent error across all models: an older rule presented as valid or as an equal alternative ("two working days", "download or USB stick"). Smaller models also mixed up rules from different topics and carried over numbers from an unrelated context.

### Phase H – Comparison with a Claude agent (v22–v23)

*Question (suggested by the course instructor):* Does a current leading model without project knowledge reach 100 % at the first attempt, and is it better than Gemini 2.5 Pro?

- **Setup:** A Claude agent (Opus 5.5) without conversation history received only the 58 reports (file names `B1` … `B58`, without dates), the 34 questions and answer rules 1–8; no criteria, no earlier results. Three independent agents per variant. The answers went through the same quote check and grading as Gemini's.
- **v23 – same selection as Gemini:** for each question exactly the reports Gemini received in v19.
- **v22 – free search:** the agent searched and read all 58 reports itself.

| Run | Unusable | Manual: met / partly / not met | Unconfirmed quotes |
|---|---|---|---|
| Gemini 2.5 Pro (v19) | 5 % | 81 / 16 / 5 | 10 |
| Claude agent, same selection (v23) | 0 % | 93 / 9 / 0 | 0 |
| Claude agent, free search (v22) | 0 % | 96 / 6 / 0 | 0 |

- None of the 204 answers presented an outdated rule as valid; Gemini's five errors (projector, vehicle booking) did not occur. Responsibility was explicitly stated as open.
- What remains is distractor content (winter road clearing in the winter summary) and, with the same selection, an incomplete summary on guests because the selection did not contain all reports; with free search it was complete.

*Conclusion:* 100 % at the first attempt holds for avoiding unusable answers, not for entirely flawless answers. With a stronger model the outdated rules disappear; the limit then lies in selecting the reports. With the open models that can be run on our own network today, by contrast, the model remains the main limit (Phase G). Caveats: the agent worked with tools over several minutes per run instead of a single request per question; free search across all reports does not scale to thousands of reports; Claude is available only in the cloud; test data, criteria and grading also come from Claude. For these reasons the run is not shown in the model-size figure. Details: `results/bewertung_claude-opus-5-5-agent_2026-11-30_v22_v23.md`.

---

## 7. Results Across Requirements

| Requirement | Result (Gemini 2.5 Pro, v19 architecture) | Remark |
|---|---|---|
| Only source of knowledge, sources | every statement with checked quote and footnote | invented sources only when no reports were found, blocked since |
| Newest rule for rules | 5 % unusable | residual risk ~5 %; program warning in addition |
| Views on experiences | differing experiences side by side | down jacket vs. layering correct throughout |
| Context | largely separated after rule 8 | tension with recency (Phase E) |
| State gaps openly | throughout | no deadlines carried over from other topics |
| Concise answers | targeted questions ~37 words, summaries ~135 words | without the context rule, answers grow with the collection |
| Automatic ingestion | only new/changed reports, 2–9 cents once per report | add-on test passed |
| Cost and time per question | approx. 3 cents, approx. 20 seconds | independent of collection size |

Comparison with a manual search (the project owner's assessment, not measured): finding and reading all relevant reports by hand easily takes an hour, if they are found at all; under time pressure, people also miss the newest rule. The assistant answers in about 20 seconds. Its errors look different, though: it states an outdated rule with full confidence. That is why footnotes and warnings are central – checking a source takes seconds, so the time saving remains.

Known weaknesses across all runs:

- Responsibility is usually denied only indirectly ("no personal responsibility is derived from the absence alone") instead of being stated explicitly as open.
- Cross-topic collective questions ("everything on guests and visitors") do not find all reports, because the statements are spread over many topics. This is due to the selection, not the model: with free search the Claude agent answered the question completely (Phase H).
- Distractor reports with related content (winter road clearing in winter summaries) occasionally end up in summaries.

---

## 8. Forecast for Self-Hosting

### 8.1 Quality by model size

![Unusable answers by model size](abbildungen/modellgroesse_fehler_en.png)

The largest gain lies between 27 and about 120 billion parameters; above that the curve flattens. A model of the 120-billion class gives more than twice as many unusable answers as the cloud model (Gemini 2.5 Pro), but hardly more than an open model three times its size.

### 8.2 Memory requirements and hardware (estimate)

Memory for the weights ≈ parameters × bytes per parameter, plus 20–50 % for the processed text and simultaneous users.

| Model class | Memory for weights | Hardware (rough) | Graphics card cost (rough) |
|---|---|---|---|
| ~27 bn | approx. 28 GB (8 bit) | 1 card with 48 GB (e.g. L40S) | approx. 7,000–10,000 USD |
| ~120 bn, mixture of experts | approx. 61–65 GB (manufacturer's 4-bit format) | 1 card with 80–96 GB (e.g. H100, RTX PRO 6000) | approx. 15,000–25,000 USD per card |
| ~400 bn, mixture of experts | approx. 400 GB (8 bit) | 1 server with 8 cards (H100/H200) | approx. 285,000–530,000 USD (whole server) |
| ~400 bn, alternative | approx. 400 GB (8 bit) | 8 cards with 96 GB each (RTX PRO 6000, server edition) | approx. 130,000 USD (cards only, 8 × approx. 16,000 USD) |

Comparing the cards only: the ~400-billion model needs about eight times as many cards as the ~120-billion model, i.e. roughly eight times the price, for two percentage points fewer unusable answers (13 → 11 %). Server, operation and approval come on top in both cases. In the alternative the cards are connected only via PCIe, not via NVIDIA's fast direct link (NVLink); common software supports this, but it is slower. With only 17 billion active parameters this is probably acceptable, but it was not measured.

The prices come from 2026 retailer and specialist sources and partly contradict each other strongly. Not included are server chassis, operation, staff, approval and maintenance.

### 8.3 Licences

- **gpt-oss-120b, Qwen3.5:** Apache 2.0 – free to use, including commercially and for self-hosting.
- **Gemma, Llama:** the manufacturers' own licence terms with usage restrictions – to be reviewed legally before official use.

### 8.4 What the forecast does not cover

- Own server hardware was not measured; the open models ran at providers whose computing precision cannot be verified.
- Several simultaneous users, response times under load and access rights were not tested.
- The answer rules were refined on the cloud model over three weeks; the open models ran without adjustment. The gap is therefore probably smaller than measured. Tuning for today's open models was deliberately not done, because a then-current model will be used in later operation anyway; tuning for the target model belongs in the pilot.

---

## 9. Limits

- **Data:** 58 fictional reports written by the agent; traps and questions come from the same agent that also grades. Real reports are longer, less uniform and contain errors.
- **Grading:** AI-assisted against fixed criteria, spot checks by the project owner; differences of one to three answers are within the variation between runs.
- **Models:** two commercial cloud models (Gemini; Claude as an agent with a different setup), three open models, one language (German); results apply to the tested dataset size. In the Claude comparison, Claude graded a Claude model.
- **Prices:** orders of magnitude only.
- **Security:** The offline proof is a test on a laptop, not a security certification. In real operation the closed network ensures the separation.

---

## 10. Recommendations and Next Steps

1. **Prepare a pilot:** real, unclassified AARs from one area; an open model of the ~120-billion class on an own server inside the closed network; the same metrics as here (accuracy, newest rule, gaps, sources); the test questions can be reused.
2. **Uniform filing format:** letterhead with title and date in a fixed position, author at the end, context (unit, situation, type of training); no scanned PDFs.
3. **Mandatory sources and warnings** as fixed parts of any system.
4. **Brief users:** ask targeted questions, check the footnotes; the assistant leads to the reports, it does not replace them.
5. **Clarification by the responsible offices:** approval of new hardware and software in the closed network, computing capacity, access rights by classification and group of persons, licences.
6. **Multi-user operation** with log-in, access rights and simultaneous requests as a separate step after the pilot.
7. **Involve Universität der Bundeswehr München:** theses (computer science) on server operation and load testing, access rights, a pilot with real data and a user study, fine-tuning an open model or a small classifier; a hackathon for short tasks (text recognition for scanned reports, connection to filing systems, targeted attack and failure tests).

---

## 11. Reproduction and Details

### 11.0 Continuing the work: how the repository is organised

The project is filed so that people and AI agents can continue without a briefing:

- **Entry point for people:** `README.md` in the repository (https://github.com/Julien0049/AI-database) – what the system does, results, quick start, folder map.
- **Handover to AI agents:** `AGENTS.md` – status, confirmed requirements, architecture with file map, commands, rules (fictional or open data only, agree costs beforehand, never overwrite results) and open next steps. Most AI tools read this file automatically when loading the repository (Claude via `CLAUDE.md`, which includes `AGENTS.md`). It is therefore enough to tell an agent: "Load the repository https://github.com/Julien0049/AI-database and continue with step X from AGENTS.md."
- **Demo page:** https://claude.ai/artifact/Q858wzcfLoHo2rX6qNvSmB – seven recorded questions and answers (Gemini 2.5 Pro, 14 November 2026) with sources, the trap each one tests and one case with a program warning; switchable English/German. The page does not answer new questions.
- **Traceability:** Every experiment has its raw answers and an evaluation in `results/`; the test dataset versions are available as Git tags `dataset-v1` to `dataset-v4`; early material is in `verlauf/`.
- **Licence:** not yet chosen (after consultation); until then, please ask before reusing.

### 11.1 Reproduction

All files – program, test reports, test questions, results and evaluations – are in the public repository **https://github.com/Julien0049/AI-database**. Download with `git clone https://github.com/Julien0049/AI-database.git`, then in the project folder:

```bash
python3 -m venv .venv && .venv/bin/pip install -r app/requirements.txt
.venv/bin/streamlit run app/app.py                      # interface (default: free dummy mode)
.venv/bin/python scripts/aussagen_einlesen.py --modell  # sync folder (uses credit)
.venv/bin/python scripts/antwortlauf_aussagen.py --volltext --durchlaeufe 3   # answer run
.venv/bin/python scripts/regelbewertung.py results/ergebnisse_*_v21.json      # grading
.venv/bin/python scripts/grafik_modellgroesse.py        # figure
bash scripts/offline_lauf.sh gemma3:4b v20               # offline run (requires Ollama)
```

Real answers require an OpenRouter key in `.env`; runs with a model use credit.

### 11.2 Costs

| Item | Cost |
|---|---|
| Experiments v1–v12 (old key, 10 USD/month) | not recorded individually, budget exhausted in November |
| Experiments from v13 (new key, 50 USD for 30 days) | about 24 USD measured, plus at most approx. 3 USD for an aborted run |
| Ingesting 58 reports into the statement database | 1.88 USD once |
| One question in the final architecture (Gemini 2.5 Pro) | approx. 3 cents |
| Offline run on the laptop | 0 USD |

### 11.3 Overview of experiments

Full table of all versions with change and result: `notes/policy_brief_notes.md`, section "Versuchsübersicht"; individual evaluations in `results/bewertung_*.md`. Early working material (raw interview notes, first architecture proposal, Colab notebooks of experiments v1–v13) is in the `verlauf/` folder (all in German).

### 11.4 Network log of the offline run

`results/netzprotokoll_v20_2026-11-14.txt`: run from 21:38 to 22:30 with the internet connection disconnected, checks every ten seconds, 0 connections to the outside, internet reachable 0 times.

---

*Drafted by Claude (Anthropic), based on the direction of Julien.*
