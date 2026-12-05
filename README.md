# Funniest Screenshot On Your Phone

[![Funniest Screenshot On Your Phone](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![Rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/satsuki-sys/funniest-phone-screenshot/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![Reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/satsuki-sys/funniest-phone-screenshot/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

Entry for the [Funniest Screenshot On Your Phone](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41) bounty on [make.fun](https://make.fun/r/27qytqes).

## What it does

`main.py` draws one funny phone screenshot entirely in code — a messaging
thread in which Mum does not recognise her own son — and writes it to
`/output/entry.png`. Status bar, chat header, message bubbles, input bar
and home indicator are all drawn procedurally (shapes and pixels); no
photo or artwork is copied. The PNG is encoded with a pure-stdlib
zlib-based writer, so the program needs no third-party packages and
makes no network calls at run time. Output is deterministic:
byte-identical on every run.

The joke, at a glance:

> Mum: who is this
> Me: it's your son
> Mum: i don't have a son
> Me: MUM
> Mum: new phone who dis
> Me: mum i am literally in the kitchen
> Mum: then who is texting me

## Run it

```sh
python3 main.py
# writes /output/entry.png (540x960, ~12 KB)
```

## License

MIT — see [LICENSE](LICENSE).
