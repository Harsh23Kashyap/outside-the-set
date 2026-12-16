# Finite-universe membership under query drift

Prospective, bounded authored study, 16 December 2026. No scientific outcomes exist at freeze. Source and integration limits: SOURCE_READING.md.

## Question and endpoint

For an immutable positive set, can admitting only verified false-positive keys to a 256-entry LRU negative cache reduce authoritative membership probes compared with an equally sized cache admitting all negative queries? Primary endpoint: all-negative-cache probes minus candidate-cache probes, divided by 20,000 queries, averaged equally over all successfully constructed filters in the high-drift/high-repetition condition (75% unseen among negative queries, 90% hot-pool draws). Report every construction failure, successful denominator, per-filter paired differences, fixes and regressions. No dropped failure replacement, tuning, confidence-interval or natural-workload generalization claim.

## Fixed inputs

Twelve independent filters: 1,048,576 positive keys × negative/positive ratios 2,4,8,16 × hash seeds 3,13,53. All use Algorithm1 from pinned upstream commit 1447fad5921552c7422eb5ed04836b26f9b71728, with only the disclosed fingerprint-member initialization repair. For configuration index c in ratio-major, seed-minor order, key index i maps bijectively into nonnegative signed-32-bit keys as `(i * 1103515245 + 12345 + 104729*c) & 0x7fffffff`. Positive indices [0,n); known negatives [n,n+n0); unseen negative pool [n+n0,n+n0+65536). No index collisions. This is an authored permuted universe, not natural or 64-bit data.

Four 20,000-query streams per filter cross unseen-negative proportions .25,.75 and hot-pool draw probabilities 0,.9. Ten percent of draws are positive in expectation (Bernoulli per draw). Each category uses its first 1,024 indices as the hot pool; the remaining draw uses the full category. Random.Random seed `2026121600+100*c+stream_index` controls all query generation. Full queries and categories are saved before filter execution. Hot pools are independent of observed filter decisions; no adversarial selection of false positives.

## Arms and ground truth

1. Unsafe static decision: filter output treated as exact membership. No backend probes; errors measured separately on known and unseen negatives.
2. Verify every positive filter output. Backend is a Python set of the positive keys; this establishes immutable truth. Filter-negative keys are answered no; any positive-key filter false negative is a scientific correctness failure, retained.
3. All-negative LRU: check a 256-entry cache before the filter; cache hits answer no and update recency. On a cache miss, use the filter and verify positives. Admit every resulting negative answer, including filter-negative known keys; never cache positives. FIFO eviction of least recently used entry.
4. Candidate-negative LRU: same capacity, check and update cache before filter; only admit a key after filter said yes and backend said no. This is ordinary false-positive negative caching. Independently implemented equivalent control must produce identical answers/probes.

Cache state is reset for each arm and stream; oracle membership does not change. Report errors, probes, filter evaluations, hits, admissions and evictions. Also report saved probes versus verify-all and the cost of positive verification. Cache capacity and equality of the conventional equivalent control prevent a novelty claim. No latency, throughput or memory improvement claim: logical returned bits are not packed runtime memory, hash-set/cache overhead is excluded, concurrent Dror work confounds wall time.

## Execution and validation

Compile Clang C++17 -O2 -fwrapv -fno-strict-aliasing -Wno-register. Source copied privately through study/prepare.py with original hashes preserved. C++ wrapper generates positive and known-negative keys from index before building once. Source's internal bounded seed retries remain; no outer retry on failure. One subprocess per filter, 300-second timeout. Save return code, stdout, stderr, binary and input hashes. Successful stdout must contain exactly 80,000 query decisions after logical-space return. Known-universe correctness is evaluated on stream samples plus source's exhaustive build-time checks; no claim exhaustive independent testing of all keys. If timeout/build error/malformed output occurs, retain failure and continue remaining frozen configurations without replacement. Disk >=4GiB before collection. No GPU use.

Scientific collector refuses an existing output directory, checks every frozen file before starting, and records process failures. First raw outputs and first analysis remain immutable. Independent validation uses no collector imports, re-generates every key/query and separately replays oracle/LRU arithmetic. An independent sanitizer technical check is supplementary, not a proof of correctness. Public website uses only validated saved records; arbitrary supplied-key claims are not implied by a replay.
