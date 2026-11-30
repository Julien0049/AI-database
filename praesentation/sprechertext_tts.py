"""Narration for the film: one clip per sentence (Kokoro, voice af_heart), placed into scenes; writes narration.wav and timing.json."""
import json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

DUR0 = [8, 24, 28, 25, 35, 29, 33, 10, 18, 10]
LEAD, GAP, TAIL = 0.7, 0.35, 1.2
# (display text, spoken text or None)
S = [
    [("The Librarian. An AI assistant for our after-action reports.", None)],
    [("It's late. A squad leader gets a task: book two vehicles for Monday's field training.", None),
     ("Simple, if he knows the current rule.", None),
     ("Every exercise ends with an after-action report.", None),
     ("Hundreds of them. Nobody can read them all.", None),
     ("And time is short.", None)],
    [("He finds a report: book two working days ahead, at the motor pool.", None),
     ("Done? Not quite. The rule had changed.", None),
     ("The new one, three working days and only through the intranet portal, was buried in section 4.3 of a long report about something else.",
      "The new one, three working days and only through the intranet portal, was buried in section four point three of a long report about something else."),
     ("Acting on the old rule wastes time at best. At worst, it creates a safety risk.", None)],
    [("What if every soldier had a librarian?", None),
     ("One who finds the newest rule, cites the exact source word for word, says openly when there is nothing, and never leaves our closed network.", None),
     ("The librarian finds. The decision stays with the soldier.", None)],
    [("Here is how it works. Every new report is broken down once into short index cards: topic, type, context, and a word-for-word quote.", None),
     ("That costs two to nine cents per report.", None),
     ("When a question comes in, the forty best-matching cards point to the right reports, and those reports are read in full.", None),
     ("Every sentence of the answer is checked against its source, and the program warns if a newer rule exists.", None),
     ("One question takes about twenty seconds and costs about three cents.", None)],
    [("These are real answers from the prototype.", None),
     ("Asked about booking a vehicle, it gives the newest rule, names the report and its date, and says openly that the reports contain nothing about cost.", None),
     ("And when the model slips and names an outdated procedure, the program flags it.", None),
     ("Checking the source takes seconds.", None)],
    [("We tested it with 58 fictional reports and 34 questions, each asked three times.", "We tested it with fifty-eight fictional reports and thirty-four questions, each asked three times."),
     ("With a leading cloud model, 95 % of the answers were free of critical errors.", "With a leading cloud model, ninety-five percent of the answers were free of critical errors."),
     ("A full test run with the network unplugged made zero outside connections.", None),
     ("On our own hardware, size matters.", None),
     ("A freely available model with about 120 billion parameters runs on a single graphics card of around 16,000 dollars, with 13 % unusable answers.",
      "A freely available model with about one hundred and twenty billion parameters runs on a single graphics card of around sixteen thousand dollars, with thirteen percent unusable answers."),
     ("Eight cards cost eight times as much, for only two points fewer errors.", None),
     ("And in a follow-up test, a stronger cloud model made no critical errors at all.", None)],
    [("This is a proof of concept.", None),
     ("The reports are fictional, the grading was AI-assisted, and many users at once have not been tested yet.", None)],
    [("The way ahead: endorse the idea, run a pilot with real, unclassified reports on our own hardware, and make sources and warnings mandatory.", None),
     ("The librarian finds. The soldier decides.", None)],
    [],
]

k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
clips = []  # per scene list of (display, audio)
sr = 24000
for scene in S:
    row = []
    for disp, spoken in scene:
        a, sr = k.create(spoken or disp, voice="af_heart", speed=1.0, lang="en-us")
        row.append((disp, a))
    clips.append(row)

dur, subs, track = [], [], []
t0 = 0.0
for i, row in enumerate(clips):
    speech = sum(len(a) / sr for _, a in row) + GAP * max(0, len(row) - 1)
    d = max(DUR0[i], round(LEAD + speech + TAIL + 0.5)) if row else DUR0[i]
    dur.append(d)
    t = t0 + LEAD
    for disp, a in row:
        subs.append([round(t, 2), round(t + len(a) / sr, 2), disp])
        start = int(t * sr)
        track.append((start, a))
        t += len(a) / sr + GAP
    t0 += d

total = sum(dur)
out = np.zeros(int((total + 1) * sr), dtype=np.float32)
for start, a in track:
    out[start:start + len(a)] += a
sf.write("narration.wav", out, sr)
json.dump({"dur0": DUR0, "dur": dur, "subs": subs, "total": total}, open("timing.json", "w"), indent=1)
print("durations", dur, "total", total)
