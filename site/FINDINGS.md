# When a finite-universe filter meets new queries

A bounded study related to **ChainedFilter** by Li et al., coauthored by Aditya Akella. This is an integration and workload study, not a reproduction of the paper's RocksDB benchmark or a new filter algorithm.

## What ran

Twelve source-based filters with 1,048,576 positive keys each, negative/positive ratios 2, 4, 8 and 16, and three hash seeds. All twelve constructed successfully. Each received four frozen, authored 20,000-query streams: **960,000 query decisions** in total. The immutable positive set was checked with an authoritative membership oracle. Every raw input and source-filter decision is saved.

The released Bloomier constructor leaves a fingerprint member uninitialized. Before measurement, the private integration added that assignment; original source files stayed unchanged. The compiler explicitly used signed wraparound and disabled strict-alias optimization. This repaired local integration is not presented as an unmodified paper executable. The first small-scale technical builds failed; those receipts remain separate and preserved.

## Primary finding

At 75% unseen negatives and 90% hot-pool draws, a 256-entry cache admitting only verified false-positive negatives required **28,383 backend probes**, versus **39,402** for an equally sized cache admitting every negative answer. That is **11,019 fewer probes across 240,000 queries**, or **4.59125 percentage points** of queries. All 12 paired filter configurations saved probes; none regressed in this condition.

This is ordinary negative-cache admission applied to the source filter. An independently coded conventional equivalent produced the same answers and counts on all 48 streams. It is not evidence for a novel caching algorithm. The comparison baseline deliberately admits even filter-rejected negative keys; a well-designed conventional cache can already avoid those admissions.

| Unseen share among negative draws | Hot-pool probability | Verify every filter-positive | Cache all negatives | Cache verified false positives | Candidate saves vs all-negative |
|---|---|---:|---:|---:|---:|
| 25% | 0% | 30,194 | 30,190 | 30,066 | 124 |
| 25% | 90% | 30,203 | 29,900 | 26,310 | 3,590 |
| 75% | 0% | 42,859 | 42,808 | 42,372 | 436 |
| 75% | 90% | 42,212 | 39,402 | 28,383 | 11,019 |

Every row totals twelve streams and 240,000 queries. Fractions are authored workload parameters, not exact observed category percentages.

## The important boundary

Treating the old static filter as exact membership produced **49,523 wrong positive answers**. All occurred outside the finite construction universe. There were zero sampled positive-key errors and zero sampled known-negative errors. The three verification policies had zero errors on the saved streams.

This does not refute the paper. Its exactness guarantee is relative to the specified finite universe. The paper itself explains dynamic negative exclusion and maintains the relevant invariant in its storage application. Our unsafe arm intentionally omits that maintenance. Likewise, the cache is valid only while positive membership is immutable: new positives would require explicit epoch or invalidation handling. We did not test that extension.

## How to use the application

Compare query workloads, inspect per-seed probe counts and step through the first 160 saved decisions. The diagram shows a replay, not a live C++ filter. Cache hits, verification and mistakes come from saved events. A local note and review export support a practical design review. Full-stream totals cover 20,000 queries even when the replay is only a prefix.

## Validation and limits

An independent checker imported no collector code. It regenerated all 960,000 queries, used modular-inverse truth instead of a positive-key hash set, and replayed **3,840,000 policy decisions** with a bounded recency list instead of OrderedDict. All metrics, retained prefix traces, input payloads and first-summary arithmetic matched. All 22 frozen paths remained unchanged. The checker did not independently reimplement the C++ filter or mechanically prove the paper.

The keys are an authored 31-bit permutation, not natural traffic or the source paper's random 64-bit workload. Logical filter bits are not allocated bytes: the released encoder uses int arrays, and oracle/cache storage has overhead. No runtime speedup, resident-memory improvement, population confidence interval, real RocksDB result or arbitrary dynamic-membership safety claim is established. Concurrent molecular-model work makes collection wall time unsuitable as a performance benchmark. No email was sent.
