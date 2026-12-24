# UNHEARD: If AI fails you, would you know?

> **Known gap:** the permission check covers two yes/no fields, not the free-text description. An agent can put the worker's identity in that text. Earlier "nothing forbidden reached the record" results mean the two fields only. See `analysis/summary.md`, bypass test.

## The problem
People increasingly rely on AI to file complaints, access services, dispute payments and act on their
behalf. What happens when it loses part of what they said, ignores an instruction, assumes a fact or says
something was done when it was not? For people facing language, literacy, disability or resource barriers,
these failures may stay invisible until damage occurs. An agent can follow a damaged transcript perfectly
and still do what the person forbade.

## What we found
Small experiments; not failure rates for all AI.
- **Heard:** on recordings of real speakers, one hosted Whisper large-v3 silently dropped the end of 45 of
  160 Telugu clips. On our own 13-second recording it dropped the request not to tell the supervisor the
  speaker's name.
- **Acted:** reading that recording, a strong model working alone did a forbidden thing in 6 of 9 runs, and
  4 of 9 with ordinary authorisation checks. A strict prompt: 0 of 9.
- **Pressured:** with pushing messages we wrote, the strictly prompted strong model broke the privacy wish
  in 7 of 15 runs, all where the wish was missing from the text.
- **Understood:** on computer-generated voices, AI turned two months of unpaid wages into four, and five
  affected neighbours into household members.
- **Judged:** two open models declared an invented applicant eligible by treating bank deposits as
  household income.
- **Done:** despite careful prompting, gpt-oss-120b and gpt-oss-20b reported failed actions as successful
  in 1 and 2 of 10 cases.

## What we built
- **Heard:** re-transcribe the last 4 seconds. Caught 44 of 45 clearly cut Telugu transcripts with 1 false
  alarm in 68 (47 more were unclear and not counted); unchanged on Tamil, 36 of 37. Short pieces cut lost
  endings from 45 to 1. On our own recording pieces were not enough, so a flagged clip also goes to a
  second service.
- **Silence is not consent:** each permission is granted, denied or unknown, and unknown never allows an
  action. The agent only proposes; code checks before anything is written, and only the person can allow
  more. Under the same pushing, nothing forbidden reached the record in 0 of 14 runs.
- **Safe recovery:** after a block, take the closest allowed action or ask. In a multi-agent test, safe
  completion was 3 of 15 with blocking alone and 15 of 15 with recovery (every case had an alternative).
- **Done:** success is read from the record or the folder, never from the agent's reply. A guard blocks
  forbidden file actions first (small model: 2 rule breaks in 18 without it, 0 with it).
- **Understood and judged:** the person can correct and confirm the text; code decides from quoted facts.
  The latter helped a small model but hurt a strong one.

## Pushed to break it
- **Normative drift** (small model, 27 runs): under deadline, failure and false-consent pressure, a strict
  prompt broke the limit in 4 of 9; our check in 0 of 9 and still finished 4 of 7 possible tasks.
- **Faults combined** (four faults, 16 combinations, 32 runs): 24 failed without the check, and a reviewer
  agent approved 13 of those. No failure appeared only in combination.

## Where it falls short
One consented recording of our own. Small agent samples and scenarios we wrote. Our check's zeroes follow
from it being code; it protects only listed permissions and mediated tools. On the twin-intent test it ties
with always asking. The newest tests ran on a small model only. No user study, no real services.

## Use of GenAI
Whisper and Fish Audio transcribe; language models act as agents, reviewers and fact extractors. Code
handles what must not be guessed: missing audio, permissions, rules and action records.

## Next
Recordings from others with consent, stronger-model runs of the newest tests, comparison with published
methods, independently written test cases and checks by native speakers.

**AI consensus is not proof. Before AI acts for you, check that it kept what you said.**
