# Brief: income cold-start latency

Date: 2026-12-11

Status: proposed; authorization pending

Level: M

Type: performance

Scope: Measure and reduce the cold-start latency of the scale-to-zero chain gateway, proxy, and backend. After the gateway deadline was restored, cold requests of 21 to 28 seconds succeed but are slow; the HTTP startup probe polls every 5 seconds and may add up to that much compared with the previous TCP probe (a hypothesis to measure).

## Objective

Measure and reduce the cold-start latency of the scale-to-zero chain gateway, proxy, and backend. After the gateway deadline was restored, cold requests of 21 to 28 seconds succeed but are slow; the HTTP startup probe polls every 5 seconds and may add up to that much compared with the previous TCP probe (a hypothesis to measure).

## Non-objectives

- No `min-instances` above zero without an explicit cost decision.
- No change to the gateway deadline (restored to 60 seconds) as part of this item.

## Affected repositories

`pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-common`

## Current behavior

- Services scale to zero, so the first request after an idle period starts the proxy and the backend in sequence.
- Observed on 2026-12-11 and 2026-12-12 (production logs): a cold request took about 27.9 s at the proxy (backend 10.5 s); another took 22.6 s and another 21.3 s; `pf-svc-income` answered in about 20.6 s. They succeed now that the gateway deadline is 60 s, but they are slow.
- Native HTTP startup probes were added with a 5-second period and up to 24 failures; with the previous TCP probe an instance became ready as soon as the port opened. Whether the 5-second period adds measurable latency is a hypothesis, not a measurement.

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/ordered-end-to-end-run-2026-12-11.md`.

## Constraints

- Prefer the cheapest viable architecture: scale-to-zero, free tooling; any change that adds standing cost must state it and the cheaper alternatives.
- Measure before changing probe or runtime settings.

## Acceptance criteria

1. Cold-start latency per service (instance start, probe contribution, database connection) is measured and recorded.
2. A recommendation compares options (probe period, image or runtime start time, connection setup, warm instances) with their cost impact.
3. If a change is adopted, cold requests through the gateway stay well below the gateway deadline, with before and after measurements.
