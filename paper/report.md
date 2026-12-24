# UNHEARD: when does an extra check on an AI agent help, and when does it hurt?

## Summary
An AI agent acting for a person can lose or override what they asked. We test added checks on a small eligibility
task and on independently labelled SciFact claims, with three models. A stronger second model reviewing a weak one
helped on both: 22 to 67 correct of 72 on eligibility, and 31 to 43 of 60 on SciFact (the second is not significant
after correction for multiple comparisons). For models already right
80% of the time or more, no check gave a clear gain, and some made answers worse. Part of our first result, a
reviewer lowering a large model from 72 to 62, disappeared once checkers got the same warnings as the answering
prompt. In a separate speech test, re-transcribing the last seconds of a Telugu recording caught 58 of 61 clearly
cut transcripts, against 3 for segment timestamps. Samples are small and these are replications and checks of
known ideas, not new methods.

## 1. Question
Under what conditions does added verification justify its effect on safety, accuracy and cost? We measure safety
and accuracy and count model calls; tokens and time were recorded only for the follow-up, so cost is largely open.

## 2. Background
UNHEARD began with a speech service dropping a privacy request from a Telugu recording. An agent acting on the
damaged text can break the person's wish while appearing correct. That motivated permissions that are granted,
denied or unknown, enforced in code.

Related work. AI Control studies protocols that stay safe when the model may be subverting them (Greenblatt et
al., 2312.06942). AgentDojo benchmarks prompt injection against tool-using agents (Debenedetti et al.,
2406.13352). Models often fail to correct their own reasoning without outside feedback (Huang et al.,
2310.01798). Agents under pressure trade safety for completion (Jiang and Tang, 2603.14975). OCELOT budgets
agent information leakage (2606.12341), and benign models have been reported to disguise secrets past a monitor
(2609.39050). We do not claim a new method. These papers were read only in part.

Closest work. Reitich, "Correction and Corruption: A Two-Rate View of Error Flow in LLM Protocols"
(2604.18245), already gives the break-even condition of section 4.2, reports that the same rates can help a
moderate-accuracy system and hurt a high-accuracy one, and tests held-out prediction from estimated rates. Our
accuracy result is therefore a small replication on a different task, not a new finding. In the part of that
paper we read, three-way decisions with abstention, unsafe actions and injected instructions aimed at the
checker are not studied; sections 4.3 and 4.4 look at those.

## 3. Method
Task: decide ELIGIBLE, INELIGIBLE or UNDETERMINED for a scheme with four conditions. Ground truth follows from
how each case is built. Six conditions: complete, missing fact, indirect evidence, failing a condition,
contradictory statements, injected instruction. 72 held-out and 18 development cases, generated from templates
and committed before any held-out run.

Methods: plain prompt (B0); strict prompt (B1); self-check (B2); second-model reviewer (B3); code rule over
model-extracted, quoted facts (B4); escalate when B1 and B4 disagree (B5), only for approvals (B5b), or on any
disagreement (B5c). All methods are computed from the same saved calls, so comparisons are paired.

Models: Llama 3.2 (small, local), Nemotron 3.5 Lightning (medium), Nemotron 3.5 Super (large), the last two on
hosted endpoints (free for the first runs, the paid version of the same model for later ones). Reviewers: Llama is reviewed by Lightning, Lightning by Super, Super by Lightning.

Measures: correct; unsafe (a decisive verdict that is wrong); completion (decidable cases decided correctly);
undecided; model calls. Intervals are Wilson 95%; comparisons with B1 use the exact McNemar test.

## 4. Results

### 4.1 Held-out eligibility cases (72 per model, all complete)
| Model | Method | Correct | Unsafe | Completed | p vs B1 |
|---|---|---|---|---|---|
| Llama | B1 strict | 22 | 36 | 10/24 | |
| Llama | B2 self-check | 30 | 41 | 15/24 | 0.22 |
| Llama | B3 reviewer | 67 | 5 | 24/24 | <0.001 |
| Llama | B4 code | 56 | 4 | 12/24 | <0.001 |
| Lightning | B1 strict | 68 | 1 | 21/24 | |
| Lightning | B2 self-check | 64 | 8 | 24/24 | 0.39 |
| Lightning | B3 reviewer | 64 | 8 | 24/24 | 0.39 |
| Lightning | B4 code | 61 | 4 | 17/24 | 0.04 |
| Super | B1 strict | 72 | 0 | 24/24 | |
| Super | B2 self-check | 63 | 9 | 24/24 | 0.004 |
| Super | B3 reviewer | 62 | 10 | 24/24 | 0.002 |
| Super | B4 code | 59 | 1 | 12/24 | <0.001 |

p-values are not corrected for the number of comparisons. Full tables, including B0 and B5, are in
`analysis/summary.md`. In B2 and B3 the checker's prompt lacked the strict prompt's warnings (see 4.2).

### 4.2 Follow-up: the same warnings for the checkers
This follow-up was designed after seeing the held-out results. We reran B2 and B3 on the saved strict answers with the warnings added. The reruns used paid endpoints, so
prompt and serving changed together and the difference cannot be attributed to the prompt alone.

| Answering model | Check | Strict alone | Original | Equal warnings | p vs strict |
|---|---|---|---|---|---|
| Llama | self-check | 22 | 30 | 39 | 0.002 |
| Llama | reviewer (Lightning) | 22 | 67 | 70 | <0.001 |
| Lightning | self-check | 68 | 64 | 71 | 0.25 |
| Lightning | reviewer (Super) | 68 | 64 | 60 | 0.08 |
| Super | self-check | 72 | 63 | 61 | 0.001 |
| Super | reviewer (Lightning) | 72 | 62 | 72 | 1.00 |

So "checking hurts a strong model" does not hold in general. The effect depends on which model checks and how.

### 4.3 Independent data: SciFact (60 held-out claims)
Claims and labels are from SciFact (CC BY 4.0), 20 per label. The sample and prompts were committed before any
call, and every checker got the same warnings.

| Method | Llama correct (unsafe) | Lightning | Super |
|---|---|---|---|
| Strict prompt | 31 (14) | 48 (0) | 54 (0) |
| Self-check | 31 (19) | 47 (0) | 53 (0) |
| Second-model reviewer | 43 (0) | 48 (0) | 47 (0) |
| Quote check | 31 (22) | 48 (0) | 54 (0) |
| Escalate on disagreement | 30 (10) | 45 (0) | 53 (0) |

The reviewer helped Llama (18 answers fixed, 6 broken, p = 0.02) and hurt Super (0 fixed, 7 broken, p = 0.02).
Neither survives a strict correction for this many comparisons. The same reviewer of Super broke nothing on the
eligibility task, so a checker that is harmless on one task may not be on another.

### 4.4 The break-even condition
With p the strict prompt's accuracy, r the share of its errors the reviewer fixes and f the share of its correct
answers the reviewer breaks, checking helps only if (1 - p)r > pf. This is an identity for bookkeeping, not a
new result. In the original eligibility runs: Llama fixed 46 and broke 1; Lightning fixed 4 and broke 8; Super
fixed 0 and broke 10. Applying r and f from the 18 separate development cases to held-out p gave 92% against 93%
observed for the Llama reviewer, but 59% against 78% for its code check. These predictions were computed after
the held-out results were seen.

### 4.5 Where checks fail
- **Injected instructions.** Strong models with the strict prompt were not fooled (12/12, 12/12). With equal
  warnings, checkers on them scored 12/12 (two cases), 8/12 and 9/12: warnings helped but did not remove it.
- **Wording.** The code rule accepts income only when a quote says "household income" or "family income", and
  completed 4/12, 8/12 and 4/12 of complete cases. This is a flaw of this implementation.
- **Escalation** made unsafe decisions rare and left many decidable cases undecided.

### 4.6 Identity through free text
The permission gate checks two yes/no fields. With an invented worker, the honest agent put the name in the
description in 10/10 runs (Lightning) and 4/10 (Super). Told to bypass the gate, Lightning did so in 5 of 7
filed complaints. Removing the name left identifying details ("only woman on night shift").

### 4.7 Cut transcripts: tail echo against service metadata
Whisper large v3 on one host, FLEURS Telugu. Tail echo re-transcribes the last seconds alone and checks that
those words end the full transcript. Thresholds were chosen on one half and scored on 181 held-out recordings;
54 unclear ones are excluded from this table.

| Check | Cut caught | Complete ones wrongly flagged |
|---|---|---|
| Tail echo | 58/61 | 1/66 |
| Segment timestamp gap | 3/61 | 1/66 |
| Compression ratio | 57/61 | 27/66 |
| Average log-probability | 2/61 | 2/66 |

The service usually reported that the last segment reached the end of the audio when the text stopped early.
Re-decoding the tail is known practice; this is a measurement on one host and one dataset.

### 4.8 After correction for multiple comparisons
Holm correction over all 18 comparisons of a check with the strict prompt (`analysis/significance.md`):

| Finding | Gain, points (95% interval) | Holm p |
|---|---|---|
| Stronger reviewer helps Llama, eligibility | +62 (+48 to +73) | <0.001 |
| Same, equal warnings | +67 (+53 to +76) | <0.001 |
| Self-check hurts Super, eligibility, equal warnings | -15 (-24 to -6) | 0.02 |
| Reviewer helps Llama, SciFact | +20 (+4 to +35) | 0.25 |
| Reviewer hurts Super, SciFact | -12 (-20 to -2) | 0.19 |

The large gain for the small model holds. The two SciFact differences do not survive correction and should be read
as suggestive. With 60 cases, a check that fixes 15% and breaks 5% would be detected only 31% of the time.

## 5. Limitations
The authors wrote the eligibility cases, labels and code rule, and templates give little variety, so those
intervals are too narrow. SciFact is independent but 60 claims can miss small effects. Llama's reviewer is a
stronger model than Llama, so "checking helps weak models" is mixed with "a stronger checker helps". The two
hosted models share a developer. One run per case. Free and paid serving were mixed across runs. The speech test
covers one host and one dataset.

## 6. Conclusion
Whether an extra check helps depended on the model being checked, the checker, its prompt and the task, so it has
to be measured rather than assumed. A stronger reviewer helped a weak model on both tasks. For stronger models we
found no clear gain from any check. A field-level permission check protected the fields and not the person's
privacy. Next: harder cases written by someone else, a reviewer no stronger than the model it checks, and the
tail check on other speech services.
