# Outside the Set

[Interactive study](https://harsh23kashyap.github.io/outside-the-set/) · [Findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md)

A finite-universe membership study related to **ChainedFilter: Combining Membership Filters by Chain Rule**, Haoyu Li, Liuhui Wang, Qizhi Chen, Jianan Ji, Yuhan Wu, Yikai Zhao, Tong Yang and Aditya Akella. The [official faculty-linked paper](https://utns.cs.utexas.edu/assets/papers/chainedfilter-sigmod24.pdf) is the 2023 preprint bearing SIGMOD2024 headers. Source reading and integration differences are in [SOURCE_READING.md](SOURCE_READING.md).

Twelve filters and 48 frozen query streams produced 960,000 saved decisions. A 256-entry cache admitting verified false positives saved 11,019 probes against an all-negative-admission cache in the primary 240,000-query condition. All verification policies had zero errors. Trusting the static filter outside its construction universe produced 49,523 errors; this is outside the paper's finite-universe exactness guarantee.

The candidate is conventional negative caching. Its equivalent conventional control ties it. This is not a new filtering algorithm, a packed-memory improvement or a measured service-speedup claim. Positive membership is immutable; cache invalidation remains untested.

## Evidence and validation

`first-results/` retains every query, input payload, raw source-filter decision, execution receipt, policy result and first summary. `SCIENTIFIC_SEAL.json` binds those files and the independent receipt. The independent checker reconstructs all queries and replays policy decisions with separate ground-truth and cache implementations; it does not independently implement the source C++ filter.

`python3 scripts/check_saved.py` verifies seals and all fields projected to the website. Publication CI runs that check and JavaScript syntax checking; it does not rerun the experiment. Private source checkout and compiled binary hashes remain in the historical freeze but are explicitly absent from this public repository.

## Reproduce in a fresh clone

Requires Git, Python3.11+ standard library and Clang supporting C++17. The upstream source has no visible repository license, so it is fetched separately rather than redistributed here. The hash helper retains its own public-domain notice. Review upstream usage terms yourself.

Preserve the published reference outputs before generating a new local run:

```sh
mkdir reference
mv first-results reference/
mv STUDY_FREEZE.json reference/
mv qa/independent-validation.json reference/
git clone https://github.com/ChainedFilter/ChainedFilter upstream
git -C upstream checkout 1447fad5921552c7422eb5ed04836b26f9b71728
python3 study/prepare.py
clang++ -std=c++17 -O2 -fwrapv -fno-strict-aliasing -Wno-register -Ibuild/include study/filter.cpp -o build/filter
python3 study/freeze.py
python3 study/collect.py
python3 study/validate.py
```

`prepare.py` adds exactly one fingerprint-member initialization in a local header copy. Original upstream files stay unchanged. Small-scale technical construction failures and the successful million-positive technical sentinel are retained in `qa/`. The scientific source's existing seed retries remain; no external failed-build replacement occurs. Each filter runs in its own child process to reclaim failed-build allocations. Reported logical bits are not allocated bytes.

A new local freeze differs from the historical freeze, including the compiler-dependent binary. Keep the published scientific seal as reference evidence; do not overwrite it with a new run or claim byte-identical platform results. `study/validate.py` refuses to overwrite its first receipt.

## Review the application

```sh
python3 -m http.server 4733 --directory site
```

Choose a workload and policy, step through the first 160 saved events, inspect 20,000-query totals, and export a local review note. Playback is finite and stops on control changes, hidden pages and offscreen replay; reduced-motion preferences disable playback while retaining static stepping. Mobile uses a vertical route. Notes remain in browser storage.

Native desktop/phone controls and note persistence were checked. A download event was observed but its contents were not available to inspect. Spoken screen-reader output, OS motion emulation, exhaustive interaction coverage and a performance score are not claimed; see `qa/UI_REVIEW.json`.
