# Portable tracing results

**No observed lost pass for either proposed cut; broader value is inconclusive.** The two final skill bodies match their measured trim arms. Full and trim each passed 108/108 decisions across 36 tasks (three repeats). This is a regression check on one model, not proof of equivalence or correct behavior in production.

## What changed

- `otel-instrumentation` (14,479 → 14,281 bytes): remove the incorrect denominator in the head-sampling example. At 1% independent sampling, 1 in 100 **errors** is retained. With a 0.1% failure rate that is 1 retained error per 100,000 **requests**. All arms got the math right; this is a factual deletion, not a measured gain. Keep the exception guidance: deleting it lost the error-site key twice.
- `production-investigation` (6,121 → 5,353 bytes): remove the repeated “Stay on the Path” reminders. The workflow still requires comparing cohorts, investigating representative traces, checking a control and documenting uncertainty. Removing steps 3–6 instead lost the uncertainty field in all three handoffs.

The no-skill arm missed the error-site convention, two instrumentation paths, the waterfall guide path and the verification step number. These explain all 15 missing passes versus full on the main set. The practical pressure set saturated even without the skills. Neither paired main interval against no skill excludes zero. These results support the [registered](README.md) bounded cuts, not a claim that the skills improve general troubleshooting. The choices and exact path questions constrain what was measured.

## Package and runtime checks

The Nix package contains just the two new entry points, their nine reachable guides and two copies of the upstream MIT license. The portability check found 162 matching lines in the original two upstream directories and none in the packaged Markdown. Input patches use `--fuzz=0`; update the pin with `nix flake update honeycomb-skills`. The previous twelve in-scope payloads stayed byte-identical. The original evaluation reports reproduced unchanged.

Pi 1.10.0 with extensions, MCP, ambient skills and context disabled and the two built skill paths supplied explicitly:

- Both `/skill:otel-instrumentation` and `/skill:production-investigation` expanded their actual Markdown bodies and returned the expected relative paths. The first smoke harness accidentally piped its Python source to Pi, preventing command expansion. Disconnecting stdin fixed the invocation before checking both the baseline and final builds. These smoke calls aren't scored trials.
- In separate read-only runs with ordinary requests, the model opened both entry points and the local Collector, configuration and trace exploration guides. The final instrumentation run also tried two nonexistent project docs (`README.md`, `VERIFICATION.md`) in the empty working directory. The skill files resolved. On the supplied waterfall the investigation reply was:

> Inventory looks slowest in trace 77 (570 ms vs. DB’s 150 ms); verify by comparing inventory p99 during the outage against baseline and checkout p99 with vs. without inventory calls.

Real local smoke: loaded the packaged Basic Local Configuration in the documented Collector 0.120.0 Docker image with loopback-only ports, used the guide's environment with Python OpenTelemetry SDK and OTLP/HTTP exporter 1.41.1, and emitted nested spans using `start_as_current_span`. Verified one shared trace ID and a matching parent ID. Trimmed final Collector output:

```text
     -> service.name: Str(my-service)
    Trace ID       : ea3369ca86037c4a8ea056d951fbc6f1
    Parent ID      : b9b4baa899eb14c3
    ID             : 2cd52767c111c2cc
    Name           : inventory.reserve
     -> service.name: Str(my-service)
    Trace ID       : ea3369ca86037c4a8ea056d951fbc6f1
    Parent ID      :
    ID             : b9b4baa899eb14c3
    Name           : shop.checkout
     -> checkout.items: Int(2)
```

The local Python installation warned about urllib3 with LibreSSL. This smoke used plain loopback HTTP; TLS, gRPC, other SDKs, external systems and live incident handling were not exercised. The temporary Collector was stopped. No hosted telemetry, Claude or self-hosted model was used.

## All assignments

432 scored replies, 36 pilots, 30 prior exploratory replies. No infrastructure exclusions, replacement trials or model judges. See [replay](README.md#replay) for the checked inputs. Intervals are untruncated mean ± 1.96 task-clustered standard errors. Zero estimated spread at ceiling does not imply zero uncertainty.

otel/pilot.jsonl: 24/24 assigned passed.

otel/trials.jsonl: 268/288 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| otel-instrumentation | full | 36/36 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| otel-instrumentation | trim | 36/36 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| otel-instrumentation | minus | 34/36 | 94.4 [83.6, 105.3] | 91.7 (91.7–100.0) | -5.6 [-16.4, 5.3] | 2 / 0 |
| otel-instrumentation | none | 27/36 | 75.0 [49.4, 100.6] | 75.0 (75.0–75.0) | -25.0 [-50.6, 0.6] | 9 / 0 |
| production-investigation | full | 36/36 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| production-investigation | trim | 36/36 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| production-investigation | minus | 33/36 | 91.7 [75.3, 108.0] | 91.7 (91.7–91.7) | -8.3 [-24.7, 8.0] | 3 / 0 |
| production-investigation | none | 30/36 | 83.3 [61.3, 105.4] | 83.3 (83.3–83.3) | -16.7 [-38.7, 5.4] | 6 / 0 |

otel/pressure-pilot.jsonl: 12/12 assigned passed.

otel/pressure-trials.jsonl: 144/144 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| otel-instrumentation | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| otel-instrumentation | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| otel-instrumentation | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| otel-instrumentation | none | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| production-investigation | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| production-investigation | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| production-investigation | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| production-investigation | none | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
