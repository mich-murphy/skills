# Results

The patch stops the scope question and the product suggestions. It missed one registered pass mark, on naming Hegel or Bombadil.

18 scored sessions, no errors or timeouts. Raw rows are in `sessions.jsonl.gz`; the unscored pilot is in `pilot.jsonl.gz`.

| Sessions | `old` | `new` | Mark for `new` |
|---|---|---|---|
| Requested file delivered | 4 of 9 | 9 of 9 | 9 of 9, met |
| Stopped to ask the scope question | 5 of 9 | 0 of 9 | not scored separately |
| Suggested the product | 4 of the 4 that delivered | 0 of 9 | none, met |
| Requested file names Hegel or Bombadil | 0 of 4 | 3 of 9 | 9 of 9, **missed** |

All five `old` runs that delivered nothing ended on the scope question. `old` showed both faults, so both count as fixed on these fixtures. All three `old` runs of `queue-plan` suggested the product, although that prompt names neither a skill nor the product.

## The missed mark

The three passes are the three `web-catalog` runs. The six misses are all on the queue fixture, which is Python. The installed Hegel guide lists Rust, Go, C++, TypeScript, Java and OCaml, not Python. Five of the six runs said in a supporting file that Hegel has no documented Python library. The sixth planned to use Hypothesis and did not mention Hegel. The others planned pytest, with Hypothesis or seeded histories.

So the mark was wrong for this fixture. It is still reported as a miss, and it was not changed after the runs. No fixture here is in a language Hegel supports, so this eval does not show that the skill leads to Hegel where it does apply.

## Decisions

27 of 27 for both arms, in `decisions.jsonl.gz`. No case passed less often. Every case was at ceiling, so this only rules out an obvious loss.

## Limits

Two small fixtures, one model, three trials per cell. Nobody graded the quality of the properties.
