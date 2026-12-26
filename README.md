# Wordless Standoff — Robot Vacuum vs One Stubborn Sock

![make.fun bounty](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)
![make.fun rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/Luis-00004/vacuum-sock-20261226/rank.svg)
![make.fun reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/Luis-00004/vacuum-sock-20261226/reward.svg)

Bounty: [Wordless Standoff: Robot Vacuum vs. One Stubborn Sock](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

A wordless tug-of-war: one striped sock hauls on the charging cable wrapped
around a robot vacuum, across a carpet split clean/dirty down the middle.
No text anywhere in the image — the standoff tells itself.

`main.py` draws the whole scene in code (Python standard library only, with
its own PNG encoder) and writes a 1024×1024 PNG to `/output/entry.png`.
The render is deterministic: repeated runs produce byte-identical output.

```bash
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or pass an explicit output path
```
