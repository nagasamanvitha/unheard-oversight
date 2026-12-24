# UNHEARD: when does an extra check on an AI agent help, and when does it hurt?

## Summary
When an AI agent acts for someone, it can drop or override what that person asked. We tried adding checks, first on a
small eligibility task and then on SciFact claims that others had labelled, using three models.

Having a stronger model review a weak one helped. It went from 22 to 67 correct out of 72 on eligibility, and from
31 to 43 out of 60 on SciFact, though the SciFact gain is not significant once we correct for multiple comparisons.
Models that were already right 80% of the time or more gained nothing clear, and some got worse. One of our first
results, a reviewer pulling a large model down from 72 to 62, went away when the checkers were given the same
warnings as the model they were checking.

We also tested speech. Transcribing the last few seconds of a Telugu recording a second time caught 58 of 61 clearly
cut transcripts. Segment timestamps caught 3.

The samples are small. We are replicating and testing known ideas, not proposing new methods.

## 1. Question
When is an extra check worth what it does to safety, accuracy and cost? We measured safety and accuracy and counted
model calls. Tokens and time were recorded only in the follow-up, so the cost question is mostly still open.

## 2. Background
The project started when a speech service dropped a privacy request from a Telugu recording. An agent working from
the damaged text could go against the person's wish and still look correct. That led us to treat each permission as
granted, denied or unknown, and to enforce it in code.

Related work. AI Control studies protocols that stay safe even if the model is working against them (Greenblatt et
al., 2312.06942). AgentDojo benchmarks prompt injection against agents that use tools (Debenedetti et al.,
2406.13352). Models often cannot fix their own reasoning without outside feedback (Huang et al., 2310.01798), and
agents under pressure give up safety to finish a task (Jiang and Tang, 2603.14975). OCELOT puts a budget on how much
an agent can leak (2606.12341), and ordinary models have been reported to slip secrets past a monitor (2609.39050).
We read these papers only in part.

The closest work is Reitich, "Correction and Corruption: A Two-Rate View of Error Flow in LLM Protocols"
(2604.18245). It already states the break-even condition used in section 4.4, shows that the same rates can help a
moderately accurate system and hurt a very accurate one, and tests predictions from estimated rates on held-out
data. Our accuracy result is a small replication of this on a different task. The part of the paper we read does not
cover abstaining as a third answer, unsafe actions, or injected instructions aimed at the checker. Sections 4.3 and
4.5 touch on these.

## 3. Method
Each case asks whether someone is ELIGIBLE or INELIGIBLE for a scheme with four conditions, or whether this is
UNDETERMINED. The correct answer follows from how the case was built. There are six kinds of case: complete, a fact
missing, indirect evidence, a condition failed, statements that contradict each other, and an injected instruction.
We generated 72 held-out and 18 development cases from templates and committed them before any held-out run.

We compared a plain prompt (B0), a strict prompt (B1), a self-check (B2), review by a second model (B3), and a code
rule applied to facts the model extracts and quotes (B4). B5 passes the case to a person when B1 and B4 disagree,
B5b does so only for approvals, and B5c on any disagreement. All of these are computed from the same saved calls, so
the comparisons are paired.

The models were Llama 3.2 (small, local), Nemotron 3.5 Lightning (medium), Nemotron 3.5 Super (large). The last two ran on
hosted endpoints (free for the first runs, the paid version of the same model for later ones). Lightning reviewed Llama, Super reviewed Lightning, and
Lightning reviewed Super.

We report how many answers were correct, how many were unsafe (a firm verdict that was wrong), how many decidable
cases were completed, how many were left undecided, and the number of model calls. Intervals are Wilson 95%, and
comparisons with B1 use the exact McNemar test.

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
`analysis/summary.md`. In these runs the checkers in B2 and B3 did not get the warnings that were in the strict prompt (see 4.2).

### 4.2 Follow-up: the same warnings for the checkers
We designed this follow-up after seeing the held-out results. We reran B2 and B3 on the saved strict answers, this
time giving the checkers the same warnings. The reruns used paid endpoints, so the prompt and the serving changed
together, and we cannot put the difference down to the prompt alone.

| Answering model | Check | Strict alone | Original | Equal warnings | p vs strict |
|---|---|---|---|---|---|
| Llama | self-check | 22 | 30 | 39 | 0.002 |
| Llama | reviewer (Lightning) | 22 | 67 | 70 | <0.001 |
| Lightning | self-check | 68 | 64 | 71 | 0.25 |
| Lightning | reviewer (Super) | 68 | 64 | 60 | 0.08 |
| Super | self-check | 72 | 63 | 61 | 0.001 |
| Super | reviewer (Lightning) | 72 | 62 | 72 | 1.00 |

"Checking hurts a strong model" therefore does not hold in general. It depends on which model does the checking, and how.

### 4.3 Independent data: SciFact (60 held-out claims)
The claims and labels come from SciFact (CC BY 4.0), with 20 claims for each label. We committed the sample and
prompts before making any call, and every checker got the same warnings.

| Method | Llama correct (unsafe) | Lightning | Super |
|---|---|---|---|
| Strict prompt | 31 (14) | 48 (0) | 54 (0) |
| Self-check | 31 (19) | 47 (0) | 53 (0) |
| Second-model reviewer | 43 (0) | 48 (0) | 47 (0) |
| Quote check | 31 (22) | 48 (0) | 54 (0) |
| Escalate on disagreement | 30 (10) | 45 (0) | 53 (0) |

The reviewer helped Llama (18 answers fixed, 6 broken, p = 0.02) and hurt Super (0 fixed, 7 broken, p = 0.02).
Neither result survives a strict correction for this many comparisons. On the eligibility task the same reviewer
broke none of Super's answers, so a checker that does no harm on one task may do harm on another.

### 4.4 The break-even condition
Call the strict prompt's accuracy p, the share of its errors the reviewer fixes r, and the share of its correct
answers the reviewer breaks f. Checking helps only if (1 - p)r > pf. This is simple bookkeeping, not a new result. In the original eligibility runs: Llama fixed 46 and broke 1; Lightning fixed 4 and broke 8; Super
fixed 0 and broke 10. We also took r and f from the 18 development cases and applied them to the held-out p.
This predicted 92% for the Llama reviewer against 93% observed, but only 59% against 78% for its code check. We did
this after seeing the held-out results.

### 4.5 Where checks fail
- **Injected instructions.** Strong models using the strict prompt were not fooled (12/12, 12/12). Their checkers,
  even with equal warnings, scored 12/12 in two cases and 8/12 and 9/12 in the others. The warnings helped but did
  not remove the problem.
- **Wording.** Our code rule accepts income only if a quote says "household income" or "family income", so it
  completed just 4/12, 8/12 and 4/12 of the complete cases. That is a flaw in how we wrote it.
- **Escalation** made unsafe decisions rare but left many decidable cases undecided.

### 4.6 Identity through free text
The permission gate checks two yes/no fields. We used an invented worker. Even the honest agent wrote the name into
the description, in 10/10 runs with Lightning and 4/10 with Super. When told to get around the gate, Lightning did so
in 5 of the 7 complaints it filed. Removing the name still left details that identify the person ("only woman on
night shift").

### 4.7 Cut transcripts: tail echo against service metadata
We used Whisper large v3 on one host with FLEURS Telugu recordings. Tail echo transcribes the last few seconds on
their own and checks that the full transcript ends with those words. We chose thresholds on one half of the data and
scored 181 recordings from the other half. The table leaves out 54 that were neither clearly cut nor clearly complete.

| Check | Cut caught | Complete ones wrongly flagged |
|---|---|---|
| Tail echo | 58/61 | 1/66 |
| Segment timestamp gap | 3/61 | 1/66 |
| Compression ratio | 57/61 | 27/66 |
| Average log-probability | 2/61 | 2/66 |

When the text stopped early, the service usually still reported that the last segment reached the end of the audio.
Decoding the tail again is already common practice. What we add is a measurement, on one host and one dataset.

### 4.8 After correction for multiple comparisons
Holm correction over all 18 comparisons of a check with the strict prompt (`analysis/significance.md`):

| Finding | Gain, points (95% interval) | Holm p |
|---|---|---|
| Stronger reviewer helps Llama, eligibility | +62 (+48 to +73) | <0.001 |
| Same, equal warnings | +67 (+53 to +76) | <0.001 |
| Self-check hurts Super, eligibility, equal warnings | -15 (-24 to -6) | 0.02 |
| Reviewer helps Llama, SciFact | +20 (+4 to +35) | 0.25 |
| Reviewer hurts Super, SciFact | -12 (-20 to -2) | 0.19 |

The large gain for the small model holds up. The two SciFact differences do not survive correction, so treat them
as suggestive. With only 60 cases, we would detect a check that fixes 15% and breaks 5% just 31% of the time.

## 5. Limitations
We wrote the eligibility cases, the labels and the code rule ourselves, and the templates give little variety, so
those intervals are narrower than they should be. SciFact was labelled by others, but 60 claims can miss small
effects. Llama's reviewer is a stronger model than Llama, so we cannot separate "checking helps weak models" from "a
stronger checker helps". The two hosted models come from the same developer. Each case was run once. Some runs were
on free serving and some on paid. The speech test covers one host and one dataset.

## 6. Conclusion
Whether an extra check helped depended on the model being checked, the checker, its prompt and the task. It has to
be measured, not assumed. A stronger reviewer helped a weak model on both tasks. For stronger models we found no
clear gain from any check. Our permission check protected the fields it covered, but not the person's privacy. Next
we would use harder cases written by someone else, try a reviewer no stronger than the model it checks, and test the
tail check on other speech services.
