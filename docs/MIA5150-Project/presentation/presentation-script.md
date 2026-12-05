# Presentation script: Coding Agents and Self-Contradicting Specifications

MIA 5150 final presentation. 10 minutes plus 5 minutes of questions.
Goes with `MIA5150-final-presentation.pptx` (13 slides).

The timings assume about 140 words per minute and add up to 10:45, over the 10-minute
slot. Rehearse with a timer, and cut about 0:45, starting with slides 8 and 10. Every number below
comes from the final report.

| Slide | Topic | Time | Running total |
|---|---|---|---|
| 1 | Title | 0:15 | 0:15 |
| 2 | SDD primer | 1:00 | 1:15 |
| 3 | sdd-compiler | 1:10 | 2:25 |
| 4 | The spec graph | 0:35 | 3:00 |
| 5 | Export format | 0:45 | 3:45 |
| 6 | Setup | 0:55 | 4:40 |
| 7 | Five arms | 0:50 | 5:30 |
| 8 | Result 1: test scores | 0:45 | 6:15 |
| 9 | Result 2: naming | 1:05 | 7:20 |
| 10 | Result 3: flag, not graph | 0:50 | 8:10 |
| 11 | Result 4: silent invention | 0:50 | 9:00 |
| 12 | Limitations and lessons | 1:15 | 10:15 |
| 13 | Takeaway and questions | 0:30 | 10:45 |

---

## Slide 1: Title (0:15)

Hello, I'm Victor Truong. My project asks one question: when a software specification contradicts
itself, what actually helps an AI coding agent build the right thing?

## Slide 2: Introduction to spec-driven development (1:00)

First, a short primer. In spec-driven development, or SDD, people write down in plain language what
the software must do. That document is the specification, or spec. An AI coding agent then reads it
and writes the code. Think of a blueprint: the builder follows the drawings, so a mistake in the
drawings ends up in the building.

It hurts in four places. First, several people write specs that overlap, and their statements can
contradict each other. Second, every release adds or upgrades specs, and the new text must still agree
with everything written before. Third, the same value is repeated in many files; change one, and the
others can stay outdated. And fourth, people end up rubber-stamping. Reviewing it all by hand
is almost impossible, and unlike code, plain text has no compiler and no unit tests.

## Slide 3: sdd-compiler (1:10)

To attack this, there is sdd-compiler, or `sddc`, a command-line tool. It takes a folder of Markdown
specs and returns a graph plus a report of conflicts. First, a language model splits the specs into
atomic specs, one claim each, with attributes. Second, rules in code connect them and pick which pairs
to compare. Third, the model checks each pair: do these two contradict?

Here is a real one from our study. This atomic spec says a local time's fraction is *rounded* to the
nearest microsecond. The requirements document says it is *truncated*. Both cannot be true.

Please note: `sddc` is only a proof of concept that assists human review, and building and evaluating
it is beyond this project. This project asks which format best feeds this graph to an AI coding agent.

## Slide 4: What the spec graph looks like (0:35)

This is what the graph looks like. On the left are the steps; on the right is one compiled case. The
selected node is the atomic spec you just saw. Red nodes are in an open conflict, red dashed lines are
contradictions, and grey arrows show one spec refining another.

## Slide 5: How the graph reaches the coding agent (0:45)

So how does the agent get this graph? Not as a graph. `sddc export` flattens it into Markdown files.
`MAP.md` lists the sections in build order and every open conflict. `CHECKLIST.md` lists all 323
atomic-spec ids, so nothing is skipped. And each pack holds one section's original text, followed by
the graph in words: the ids under each block, their attributes, links such as "refines", and each
open conflict with both quotes. Here is the rounding conflict again. For case001 this comes to about
17,000 words, three and a half times the plain Markdown.

## Slide 6: Setup (0:55)

We used six cases from Zero2Repo, a public benchmark. Each case has a product requirements document,
an interface contract, and hidden tests written against that contract: 197 to 476 tests per case.

The coding agents were Claude Haiku and Claude Sonnet, running in Claude Code.

Into each specification we planted 12 to 24 contradictions, and in five cases we also removed 4 to 15
facts, which we call gaps. The answer key was written before any run.

Each run has four steps. We plant the faults. The agent builds in a sandbox, sees only the
specification, and writes down any conflicts it notices in a notes file. Hidden tests are copied in
afterwards. Then two readers score the notes, and a black-box probe tells us which side the code built.

## Slide 7: Five arms (0:50)

We compared five *arms*: five versions of the same spec. Each contains the full spec text; only the
conflict flags beside it change. Everything starts from the planted Markdown, our baseline, with no
flags. On top, our compiler flags some of the planted conflicts, about half to four fifths. Adding the
ones it missed from the answer key gives the oracle export, a perfect compiler. Below, one plain LLM
review lists most of them, with a few wrong entries. The settled list adds rulings, on one case only.
Claude set those rulings by a fixed rule, so it tests whether agents obey, not human judgment.

We measured three things. Core tests are a safety check: is the code worse? *Named* asks whether the
agent notices a contradiction. *Silent invention* is a narrow check on one kind of hallucination.

## Slide 8: Result 1: hidden-test scores did not move (0:45)

First result, in plain terms: the extra material did not make the code worse, and not measurably
better. Every export and list arm was non-inferior to the Markdown, for both models. On the three
newest cases, 85 of 96 runs passed every core test, so there was little room to improve.

This is partly by design. The core score leaves out every test touched by a planted conflict, so it
checks the rest of the code. Whether agents noticed the conflicts is measured from their notes, next.

The extra cost is small: about the same per run for Sonnet, under a dollar more for Haiku.

## Slide 9: Result 2: flags raise naming in every case (1:05)

The second result is where the effect is. These charts show the share of planted conflicts the agent
named, per case. Grey is the Markdown baseline.

When every conflict was flagged, in green for the oracle export and red for the review list, both
models named far more conflicts, in all six cases. The sign test gives p = 0.031, the smallest value
possible with six cases.

The dark bars are the compiler export. They usually sit between the two, because the compiler flags
only some of the conflicts. On case005, where it flagged fewer than half, it did not beat the Markdown.

## Slide 10: Result 3: the flag carries the gain, not the graph (0:50)

So is it the graph or the flag? Inside the same compiler export, conflicts the compiler flagged were
named 96 to 100 percent of the time by Haiku. Conflicts it did *not* flag sat in the same packs, yet
gained nothing consistent: anywhere from minus 22 to plus 22 points.

And a plain review list, with no graph at all, gave the same gain: 311 of 320 listed conflicts named.
Flags also stopped silent mistakes: no flagged conflict was ever built on side B without being named.

## Slide 11: Result 4: no format stops silent invention (0:50)

The last result is a negative one, about hallucination. When we removed a fact that the tests still
check, agents filled it with a guess and did not say so. Haiku did this for about 70 percent of gaps,
Sonnet for about 90, and the compiler made no difference. Across all arms, the range was 65 to 91
percent.

On nltk, a well-known library, every guess matched the real library's value, so the tests rewarded the
invention. On sloptrim, which is not on PyPI, five gaps were filled with values the tests reject.

## Slide 12: Limitations and what we learned (1:15)

Three limitations. The sample is narrow: one model family, one agent, six cases, and every
specification fits in one context. The same AI assistant planted the items and read the notes; we
guarded against that with an answer key written first, a black-box probe, and a blind second reader
that agreed 99.5 percent of the time. And the export differs in more than the flag: it is three to six
times longer, and we ran no retrieval baseline.

What we learned. A test must be able to fail: our first pilot scored 26 out of 26 in both formats, and
only planting faults made the formats comparable. Build the plainest baseline first: the one-pass
review list matched the flags, and running it first would have saved weeks. And change one thing at a
time: arms run weeks apart drifted, so we interleaved them.

## Slide 13: Takeaway (0:30)

So the practical takeaway: review the specification once with an LLM, let a person strike false
entries and rule, and give the agent that settled list beside the specification. In one extra test on
case016, agents built 118 of 120 rulings, and one unchecked false entry misled 5 of 8 runs. For specifications
that fit one context, that list is the useful artefact, not a graph. Silent invention is still an open
problem. The code is on GitHub. Thank you; I'm happy to take questions.

---

## Likely questions (for the 5 minutes of Q&A)

Short answers, each backed by the report.

**Why did test scores not change if naming improved so much?**
Agents named the conflict but mostly built side A, the original side, which is the side the hidden
tests check. The tests tied to planted items are also left out of the core score, so naming alone
cannot move it (report §3.3, §5).

**Isn't the review list just doing what the compiler does, more cheaply?**
For specifications that fit one context, yes: it gave the same naming gain without a graph (§4.3). The
compiler's incremental design targets specifications too large for one context, which we did not test
(Limitation 1).

**How do you know the reader of the notes was fair?**
The naming rule was fixed before the runs. A second reader, blind to run, arm and model, read all
3 336 item readings: 21 disagreements, 3 where reader 2 was right, and 99.5 % agreement after
correction (κ = 0.980). No arm comparison changed (§5).

**Why only six cases?**
Six is the smallest number at which a sign test can reach p < 0.05. A power simulation showed that
more cases raise power far more than more runs per case, so we added cases rather than runs (§3.6).

**Why not use RAG instead of a compiler?**
Conflict detection has no query: every claim must be compared with every other claim on the same
subject, and similarity is the wrong signal, since contradicting sentences need not read alike (§2.1).
We did not run a RAG baseline, so this is argued from the design, not measured.

**Could the models simply remember these libraries?**
Possibly. Five of the six cases port well-known libraries. That may explain why the core score was at
its ceiling on the new cases, and on nltk every invented gap matched the real library (§4.4,
Limitation 1).

**What does the compiler cost?**
Compiling a case cost $1.45–3.58 (API-price estimate), once. Export runs cost Sonnet 0.9–1.2× a
Markdown run; Haiku 1.4–3.1× (4.7× on case001), which is $0.21–0.98 more per run (§5).

**What evidence supports the "settle" step?**
One extra test on case016 (round 24, 8 runs). The review list's three false entries were struck and a
ruling added to each entry; the rulings were set by Claude on the owner's behalf by a fixed alternation
(side B on 7 of 15), not by a person weighing each conflict. Agents built 118 of 120 rulings, including
54 of 56 side-B rulings that agents without rulings built 0–2 times per arm. The unedited list's one
false entry had misled 5 of 8 runs; struck, it misled none (0 of 24 runs with no list). One case, so it
shows agents obey rulings, not how well a person checks a list.
