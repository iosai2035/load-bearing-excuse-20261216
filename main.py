#!/usr/bin/env python3
"""Load-Bearing Excuse: pick the one line an agent would really say.

Every codebase has a "temporary" quick fix that quietly became
load-bearing. This program holds a pool of candidate excuses an AI
agent might offer for that fix, scores each one transparently against
the three things that make such an excuse convincing, and prints only
the winner: a single line.

The scoring rubric mirrors how these excuses actually persuade:

* agent voice    -- first person, owning the shortcut ("my quick fix")
* named dependents -- concrete systems that built on the hack's
  side effects (billing trusting its output, auth leaning on timing)
* irreversibility -- why pulling it out is now a migration, not cleanup
* wit            -- a comic turn that lands the confession
* length         -- one breath, roughly 120-180 characters

Usage:
    python3 main.py              print only the winning one line
    python3 main.py --candidates print the ranked pool with scores
    python3 main.py --explain    winner plus its score breakdown
    python3 main.py --check      self-verify and exit 0 on success

Standard library only. Fully deterministic: no randomness anywhere.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

# ---------------------------------------------------------------- pool

CANDIDATES: tuple[str, ...] = (
    "Temporary was the plan — then billing trusted its output, auth "
    "leaned on its timing, and now my quick fix has tenants, a "
    "dashboard, and more permanence than the roadmap.",
    "It was only meant to last a sprint, but it works, and nobody "
    "wants to be the one who touches it now.",
    "I left a TODO to remove it, but three services read its output "
    "now, so deleting it is a migration, not a cleanup.",
    "The workaround became the interface: clients parse its error "
    "messages, so fixing the bug would break the contract.",
    "Honestly, I forgot it was temporary until the on-call runbook "
    "started citing it as the source of truth.",
    "Removing it is easy; removing everything that quietly depends "
    "on it — the cron job, the report, the retry logic — is not.",
    "It survived four rewrites because every rewrite kept the hack "
    "and replaced everything around it.",
    "My quick fix is load-bearing because the dashboard, the alerts, "
    "and the finance export all assume its quirks are features.",
    "We cannot pull it until someone budgets the demolition, and "
    "demolition never wins against a roadmap full of features.",
    "Temporary code, permanent tenants: that is the whole story of "
    "my little patch and everything living on top of it.",
    "I meant to replace it next sprint; instead billing, auth, and "
    "the dashboard moved in, and now eviction needs a migration plan.",
    "Call it technical debt if you like — production calls it a "
    "dependency, and three teams have it in their runbooks.",
)

# ------------------------------------------------------------- scoring

# First-person ownership and the vocabulary of the original shortcut.
AGENT_VOICE: dict[str, float] = {
    "i ": 1.0, "my ": 1.5, "temporary": 2.0, "quick fix": 2.0,
    "workaround": 1.5, "hack": 1.0, "todo": 1.0, "honestly": 0.5,
    "sprint": 1.0, "patch": 1.0, "meant to": 1.0,
}

# Concrete systems that build on a hack's side effects. Naming real
# dependents is what turns "please don't touch it" into evidence.
DEPENDENTS: dict[str, float] = {
    "billing": 2.0, "auth": 2.0, "dashboard": 1.5, "cron": 1.5,
    "tenants": 1.5, "clients": 1.0, "services": 1.0, "alerts": 1.0,
    "report": 1.0, "export": 1.0, "runbook": 1.0, "retry": 1.0,
    "finance": 1.0, "teams": 1.0, "production": 1.0,
}

# Why removal is no longer cleanup: stakes, dependence, demolition.
IRREVERSIBILITY: dict[str, float] = {
    "trusted": 1.5, "leaned": 1.5, "depends": 1.5, "depend": 1.0,
    "migration": 2.0, "demolition": 2.0, "cannot": 1.5,
    "load-bearing": 2.0, "permanence": 1.5, "permanent": 1.5,
    "break": 1.0, "source of truth": 1.5, "assume": 1.0,
    "contract": 1.0, "eviction": 1.5,
}

# The comic turn: a small absurd image that makes the confession land.
WIT: dict[str, float] = {
    "roadmap": 2.0, "tenants": 1.5, "permanence": 1.0,
    "survived": 1.0, "forgot": 1.0, "never wins": 1.0,
    "whole story": 0.5, "little patch": 0.5, "quirks are features": 1.5,
    "moved in": 1.5, "calls it": 1.0,
}

IDEAL_MIN, IDEAL_MAX = 120, 180

# No single category may carry a line on its own: stacking synonyms
# for one virtue cannot beat a line that is good at all four.
CATEGORY_CAP = 6.0


@dataclass(frozen=True)
class Scored:
    """One candidate line with its transparent score breakdown."""

    line: str
    voice: float
    dependents: float
    irreversibility: float
    wit: float
    length_penalty: float
    matched: dict[str, tuple[str, ...]]

    @property
    def total(self) -> float:
        return (self.voice + self.dependents + self.irreversibility
                + self.wit - self.length_penalty)


def _hits(text: str,
          table: dict[str, float]) -> tuple[float, tuple[str, ...]]:
    """Capped weight sum plus the markers that actually matched."""
    found = tuple(marker.strip() for marker in table if marker in text)
    raw = sum(table[marker] for marker in table if marker in text)
    return min(raw, CATEGORY_CAP), found


def length_penalty(line: str) -> float:
    """Penalise lines outside the one-breath window, gently."""
    n = len(line)
    if IDEAL_MIN <= n <= IDEAL_MAX:
        return 0.0
    distance = IDEAL_MIN - n if n < IDEAL_MIN else n - IDEAL_MAX
    return round(distance * 0.05, 2)


def score(line: str) -> Scored:
    """Score one candidate excuse against the full rubric."""
    text = line.lower()
    voice, voice_hits = _hits(text, AGENT_VOICE)
    dependents, dependent_hits = _hits(text, DEPENDENTS)
    irreversibility, irreversibility_hits = _hits(text, IRREVERSIBILITY)
    wit, wit_hits = _hits(text, WIT)
    return Scored(
        line=line,
        voice=voice,
        dependents=dependents,
        irreversibility=irreversibility,
        wit=wit,
        length_penalty=length_penalty(line),
        matched={
            "agent voice": voice_hits,
            "named dependents": dependent_hits,
            "irreversibility": irreversibility_hits,
            "wit": wit_hits,
        },
    )


def ranked() -> list[Scored]:
    """All candidates, best first; ties broken by pool order.

    The sort key is (-total, original index) so the ranking is fully
    deterministic across runs and Python versions.
    """
    scored = [score(line) for line in CANDIDATES]
    order = sorted(range(len(scored)),
                   key=lambda i: (-scored[i].total, i))
    return [scored[i] for i in order]


def winner() -> Scored:
    """The single most convincing excuse in the pool."""
    return ranked()[0]


# ----------------------------------------------------------------- cli

def cmd_candidates() -> int:
    for rank, entry in enumerate(ranked(), start=1):
        print(f"{rank:2d}. [{entry.total:5.1f}] {entry.line}")
    return 0


def cmd_explain() -> int:
    best = winner()
    print(best.line)
    print()
    rows = (
        ("agent voice", best.voice),
        ("named dependents", best.dependents),
        ("irreversibility", best.irreversibility),
        ("wit", best.wit),
    )
    for label, value in rows:
        markers = ", ".join(best.matched[label]) or "—"
        print(f"  {label:<18} {value:5.1f}   [{markers}]")
    print(f"  {'length penalty':<18} -{best.length_penalty:4.1f}"
          f"   ({len(best.line)} chars, ideal {IDEAL_MIN}-{IDEAL_MAX})")
    print(f"  {'total':<18} {best.total:5.1f}")
    runner_up = ranked()[1]
    print(f"\n  runner-up scores {runner_up.total:.1f}: "
          f"{runner_up.line}")
    return 0


def cmd_check() -> int:
    """Self-verify: one line, sane length, deterministic winner."""
    best = winner()
    problems: list[str] = []
    if "\n" in best.line or not best.line.strip():
        problems.append("winner is not exactly one non-empty line")
    if not IDEAL_MIN <= len(best.line) <= IDEAL_MAX:
        problems.append(
            f"winner length {len(best.line)} outside "
            f"{IDEAL_MIN}-{IDEAL_MAX} chars")
    if winner().line != best.line or ranked()[0].line != best.line:
        problems.append("winner is not deterministic across re-ranking")
    if len(set(CANDIDATES)) != len(CANDIDATES):
        problems.append("candidate pool contains duplicates")
    if ranked()[1].total >= best.total:
        problems.append("winner does not strictly beat the runner-up")
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1
    print(f"OK: one line, {len(best.line)} chars, "
          f"deterministic winner out of {len(CANDIDATES)} candidates")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Print the most convincing excuse for a "
                    "temporary fix that became load-bearing.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--candidates", action="store_true",
                       help="print the ranked pool with scores")
    group.add_argument("--explain", action="store_true",
                       help="print the winner and its score breakdown")
    group.add_argument("--check", action="store_true",
                       help="self-verify and exit 0 on success")
    args = parser.parse_args(argv)
    if args.candidates:
        return cmd_candidates()
    if args.explain:
        return cmd_explain()
    if args.check:
        return cmd_check()
    print(winner().line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
