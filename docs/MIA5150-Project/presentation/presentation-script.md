# Presentation script: Coding Agents and Self-Contradicting Specifications

MIA 5150 final presentation. 10 minutes plus 5 minutes of questions.
Goes with `MIA5150-final-presentation.pptx` (12 slides).

The timings assume about 140 words per minute and add up to 10:00. Rehearse with a timer. If you run
long, shorten slides 5 and 8 first. Every number below comes from the final report.

| Slide | Topic | Time | Running total |
|---|---|---|---|
| 1 | Title | 0:15 | 0:15 |
| 2 | Problem and claim | 1:20 | 1:35 |
| 3 | Setup | 0:55 | 2:30 |
| 4 | Five arms | 0:55 | 3:25 |
| 5 | The compiler | 0:35 | 4:00 |
| 6 | Result 1: test scores | 0:45 | 4:45 |
| 7 | Result 2: naming | 1:05 | 5:50 |
| 8 | Result 3: flag, not graph | 0:50 | 6:40 |
| 9 | Result 4: rulings | 0:45 | 7:25 |
| 10 | Result 5: silent invention | 0:50 | 8:15 |
| 11 | Limitations and lessons | 1:15 | 9:30 |
| 12 | Takeaway and questions | 0:30 | 10:00 |

---

## Slide 1: Title (0:15)

Hello, I'm Victor Truong. My project asks one question: when a software specification contradicts
itself, what actually helps an AI coding agent build the right thing?

## Slide 2: A specification can disagree with itself (1:20)

In spec-driven development, a coding agent builds from a written specification instead of ad-hoc
prompts. A real weakness is drift: two documents, or two paragraphs, say different things.

Here is an example from one of our cases. The product requirements say a local time's fraction is
*truncated* after the sixth digit. The interface contract says it is *rounded* to the nearest
microsecond. Both cannot be true. An agent that doesn't notice simply builds one side, silently.

Our proposal claimed that an agent writes better code from a compiled, graph-based specification
than from the same specification as flat Markdown files.

So, the answer up front: **that claim is not supported**. The graph did not improve the code. What
helped was telling the agent *where* the conflicts are: a flag, whether it came from our compiler or
from a plain LLM review.

## Slide 3: Setup (0:55)

We used six cases from Zero2Repo, a public benchmark. Each case has a product requirements document,
an interface contract, and hidden tests written against that contract: 197 to 476 tests per case.

The coding agents were Claude Haiku and Claude Sonnet, running in Claude Code.

Into each specification we planted 12 to 24 contradictions, and in five cases we also removed 4 to 15
facts, which we call gaps. The answer key was written before any run.

Each run has four steps. We plant the faults. The agent builds in a sandbox, sees only the
specification, and writes down any conflicts it notices in a notes file. Hidden tests are copied in
afterwards. Then two readers score the notes, and a black-box probe tells us which side the code built.

## Slide 4: Five arms (0:55)

We compared five *arms*. As in a clinical trial, an arm is one condition: same case, same agent, same
instruction. Only the specification material changes.

The baseline is the Markdown as given. The compiler export is our compiler's graph. The oracle export
adds every conflict the compiler missed, so it plays a perfect compiler. The review list is the
plainest baseline: the Markdown plus a conflict list from one LLM review. And the settled list is that
review list after a person struck the false entries and added a ruling to each.

We measured three things: core hidden tests passed, conflicts *named* in the notes, and *silent
invention*, meaning a removed fact the code fills in without saying so.

## Slide 5: The compiler under test (0:35)

This is the compiler, `sddc`. It was built outside this project; here it is the tool under test. It
extracts claims from the Markdown, checks every quote word for word, pairs claims by fixed rules, and
asks a model whether each pair contradicts. A person strikes the false alarms. On the right is one
compiled case: red nodes sit in an open conflict, and the selected family is the rounding conflict
from slide 2.

## Slide 6: Result 1: hidden-test scores did not move (0:45)

First result: code quality did not move. Every export and list arm was non-inferior to the Markdown,
for both models. On the three newest cases, 85 of 96 runs passed every core test, so there was little
room to improve. Over six cases no arm's gain was significant.

Why? Agents named more conflicts, but they still mostly built side A, the original side, which is what
the hidden tests check.

The export is also not expensive: for Sonnet a run costs about the same as Markdown; for Haiku it costs
under a dollar more per run.

## Slide 7: Result 2: flags raise naming in every case (1:05)

The second result is where the effect is. These charts show the share of planted conflicts the agent
named, per case. Grey is the Markdown baseline.

When every conflict was flagged, in green for the oracle export and red for the review list, both
models named far more conflicts, in all six cases. The sign test gives p = 0.031, the smallest value
possible with six cases.

The dark bars are the compiler export. They usually sit between the two, because the compiler flags
only some of the conflicts. On case005, where it flagged fewer than half, it did not beat the Markdown.

## Slide 8: Result 3: the flag carries the gain, not the graph (0:50)

So is it the graph or the flag? Inside the same compiler export, conflicts the compiler flagged were
named 96 to 100 percent of the time by Haiku. Conflicts it did *not* flag sat in the same packs, yet
gained nothing consistent: anywhere from minus 22 to plus 22 points.

And a plain review list, with no graph at all, gave the same gain: 311 of 320 listed conflicts named.
Flags also stopped silent mistakes: no flagged conflict was ever built on side B without being named.

## Slide 9: Result 4: a person's rulings decide what is built (0:45)

Next, we added a person to the loop. The review lists the conflicts, a person strikes false entries
and rules on each, and the agent builds. Agents followed 118 of 120 rulings, including 54 of 56
rulings for side B, which agents without rulings almost never built.

But errors travel too. The list's one false entry misled 5 of 8 runs; once a person struck it, none.
So the list must be checked before the agent sees it.

## Slide 10: Result 5: no format stops silent invention (0:50)

The last result is a negative one, about hallucination. When we removed a fact that the tests still
check, agents filled it with a guess and did not say so. Haiku did this for about 70 percent of gaps,
Sonnet for about 90, and the compiler made no difference. Across all arms, the range was 65 to 91
percent.

On nltk, a well-known library, every guess matched the real library's value, so the tests rewarded the
invention. On sloptrim, which is not on PyPI, five gaps were filled with values the tests reject.

## Slide 11: Limitations and what we learned (1:15)

Three limitations. The sample is narrow: one model family, one agent, six cases, and every
specification fits in one context. The same AI assistant planted the items and read the notes; we
guarded against that with an answer key written first, a black-box probe, and a blind second reader
that agreed 99.5 percent of the time. And the export differs in more than the flag: it is three to six
times longer, and we ran no retrieval baseline.

What we learned. A test must be able to fail: our first pilot scored 26 out of 26 in both formats, and
only planting faults made the formats comparable. Build the plainest baseline first: the one-pass
review list matched the flags, and running it first would have saved weeks. And change one thing at a
time: arms run weeks apart drifted, so we interleaved them.

## Slide 12: Takeaway (0:30)

So the practical takeaway: review the specification once with an LLM, let a person strike false
entries and rule, and give the agent that settled list beside the specification. For specifications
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
