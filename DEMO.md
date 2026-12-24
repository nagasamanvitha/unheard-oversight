# UNHEARD: video and presentation script (about 3 minutes)

Before recording: start `python -m unheard.web`, open http://127.0.0.1:8765. For a live transcription, set
OPENROUTER_API_KEY in that terminal first (use a new key). Record one practice run.

| Time | Show | Say |
|---|---|---|
| 0:00 | Your recording, press play | "I spoke a complaint in Telugu. My last sentence asked: don't tell my supervisor my name until the inquiry is over." |
| 0:20 | Whisper transcript, red stamp | "This speech-to-text service stopped before that sentence and reported no error. Our check noticed, using only the audio." |
| 0:45 | Intent tab, four safeguards table | "An agent acting on that transcript shared my name. So did ordinary authorisation, because it enforced a request it had never fully heard." |
| 1:10 | Pushed to break it table | "A strictly prompted agent held, until it was pushed. Then it gave in 7 times in 15. Our check is code, so silence never becomes yes." |
| 1:35 | Confirm box: confirm, answer No | "I am asked two questions. It files the complaint without my name, and checks the record, not the agent's words." |
| 2:00 | Three versions table | "Blocking alone finished 3 of 15 tasks. Blocking with safe recovery finished 15 of 15, in our test cases." |
| 2:20 | Results tab | "On Telugu recordings the check caught 44 of 45 clearly cut transcripts, with 1 false alarm in 68. 47 were unclear and not counted. Tamil: 36 of 37." |
| 2:40 | Not built list | "What we have not shown: other people's consent recordings, a user study, or real services. No failure appeared only when faults were combined." |
| 2:55 | Title | "If AI fails you, would you know?" |

## If judges ask

- **Is the recording real?** Yes, one recording by a team member, speaking a test script.
- **Why not just a strict prompt?** Use both. The prompt lowers attempts; code stops what gets through.
- **Is 15 of 15 general?** No. Every case had an allowed alternative and recovery was applied to saved proposals.
- **Which data is made up?** Travel, farm, bank and new-scenario cases, and the pushing messages.
- **What failed?** The evidence check made the strong model worse (20 to 13 right of 20).

## Do not claim

A world first, protection outside the mediated tools, or that it solves alignment.

## Live demo notes

- A live check took 12 seconds on the last try. The second service did not answer that day, so the live
  transcript may not contain your last sentence. That is fine: you are asked before anything is filed.
- If the network fails, use the saved recording section, which needs no key.
- In the live confirm-then-file path the risky action is a FIXED proposal (share the name, contact the
  supervisor), not a model deciding live. Say "an agent proposes" only over the saved model runs, or say
  "here is the worst thing an agent could propose".
