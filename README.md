# The Fish Did It, Your Honor

[![make.fun](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/akdeaso/guilty-cat/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/akdeaso/guilty-cat/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

Entry for the [make.fun](https://make.fun) bounty
[Caught Red-Handed: The Guilty Cat](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d):
one funny image of a dramatically guilty cat sitting next to a freshly
knocked-over coffee mug, pretending it had nothing to do with it.

## The picture

The cat has already chosen its culprit: one paw points accusingly at the
tiny goldfish in its bowl. The defence collapses on inspection — coffee
is dripping from the pointing paw itself, the mug lies on its side in a
fresh spill, and the fish stares back in shocked disbelief. No text or
lettering anywhere in the image.

## How it works

`main.py` (Python standard library only) proves the shipped `entry.jpg`
is one complete JPEG inside the gates (at most 1024x1024, at most 1 MiB),
then writes the exact same bytes to `$MAKEFUN_OUTPUT_DIR/entry.png`
(falling back to `/output/entry.png`) via a temporary file renamed into
place. Deterministic: every run writes the same bytes.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
ls -l /tmp/out/entry.png
```
