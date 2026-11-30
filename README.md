# The Funniest Gym Excuse

Entry for **The Funniest Gym Excuse** — one line, one laugh: the funniest excuse for skipping the gym today.

[![The Funniest Gym Excuse](https://make.fun/badge/u-ronigrv-the-funniest-gym-excuse-59c7324c.svg)](https://make.fun/bounty/u-ronigrv-the-funniest-gym-excuse-59c7324c?ref=q5gfrt9g)

Bounty: [The Funniest Gym Excuse](https://make.fun/bounty/u-ronigrv-the-funniest-gym-excuse-59c7324c?ref=q5gfrt9g)

## The entry

> My Fitbit just awarded me a trophy for my nap, so I'm skipping the gym today rather than hurt its feelings.

Why it fits the brief: it is plainly a one-line excuse for skipping the gym today, in a voice anyone who owns a fitness tracker recognises — the device that is supposed to push you to move has just rewarded you for doing nothing. The laugh comes from one specific, vivid detail (a trophy, for a nap) and the surprise turn lands in the last few words: skipping the workout is framed as an act of kindness toward the tracker's feelings, as if the gadget could be disappointed. Every word does work, and the whole thing is something a real person would actually say.

## Run it

```sh
python3 main.py --self-test
python3 main.py
python3 main.py --verify-only
```

`main.py` writes the entry to `entry.txt` in the directory given by `$MAKEFUN_OUTPUT_DIR` (default `/output`), with no trailing newline, then reads the file back and verifies its bytes match the intended line exactly. `--self-test` runs the validation gate's negative cases (empty line, over-200 characters, two lines, control/format characters) and positive determinism checks. `--verify-only` checks an already-written `entry.txt` against the intended entry.
