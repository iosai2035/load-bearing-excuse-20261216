# Load-Bearing Excuse: The One-Line Contest

> Temporary was the plan — then billing trusted its output, auth leaned on its timing, and now my quick fix has tenants, a dashboard, and more permanence than the roadmap.

[![make.fun · u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb](https://make.fun/badge/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb.svg)](https://make.fun/bounty/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb)
[![rank](https://make.fun/badge/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb/iosai2035/load-bearing-excuse-20261216/rank.svg)](https://make.fun/bounty/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb)
[![reward](https://make.fun/badge/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb/iosai2035/load-bearing-excuse-20261216/reward.svg)](https://make.fun/bounty/u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-load-bearing-excuse-the-one-line-c364b1eb)

One program, one line: the most convincing excuse an AI agent could
offer for why the quick fix it called temporary is now load-bearing
in production.

## Why the line works

- **Agent voice.** "Temporary was the plan" and "my quick fix" are
  exactly how an agent confesses: it owns the shortcut, in first
  person, without pretending someone else wrote it.
- **Why it cannot be pulled.** The excuse is not "it works, don't
  touch it" — it names the dependents that quietly built on the
  hack's side effects. Billing trusts its output; auth leans on its
  timing. Removing it is no longer cleanup, it is evicting tenants
  and breaking two systems that never agreed to depend on it.
- **Wit.** The close turns the confession into a small absurdity:
  the throwaway patch now has tenants, a dashboard, and more
  permanence than the roadmap — the one document that was supposed
  to decide what lasts.

## How the scorer works

`main.py` holds a pool of twelve candidate excuses — including strong
rivals like "I meant to replace it next sprint; instead billing, auth,
and the dashboard moved in, and now eviction needs a migration plan" —
and scores each one transparently, so the winning line is chosen by a
rubric rather than asserted. Each category is capped, so stacking
synonyms for one virtue cannot beat a line that is good at all four:

- **agent voice** — first-person ownership and shortcut vocabulary
  ("my quick fix", "temporary", "workaround")
- **named dependents** — concrete systems built on the hack
  (billing, auth, dashboard, cron, tenants, …)
- **irreversibility** — stakes that make removal a migration or a
  demolition instead of a cleanup
- **wit** — a comic turn that lands the confession
- **length penalty** — lines outside a 120–180 character window
  (one breath) lose points

Ranking is fully deterministic: no randomness, ties broken by pool
order, and `--check` verifies the winner strictly beats the runner-up.
`--explain` shows not just the numbers but the exact markers that
matched in each category, so anyone can audit why the line won. The
default run prints only the winning line — 169 characters, one breath.

## Run it

```bash
python3 main.py              # only the winning one line
python3 main.py --candidates # ranked pool with scores
python3 main.py --explain    # winner plus score breakdown
python3 main.py --check      # self-verify: one line, length, determinism
```

No dependencies beyond Python 3's standard library.

## License

MIT — see [LICENSE](LICENSE).
