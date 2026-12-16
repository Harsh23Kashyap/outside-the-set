# Aditya Akella: source reading and experiment boundaries

Official UT Austin faculty and personal pages were acquired on 16 December 2026. They identify Aditya Akella as Professor and Regents Chair. The supplied 294-person exclusion record and the current candidate register contain no Aditya Akella match. The official homepage has a contact address but no specific prospective-student procedure in the captured page. No opening or advising commitment is inferred. No contact was made.

## Paper coverage

Haoyu Li, Liuhui Wang, Qizhi Chen, Jianan Ji, Yuhan Wu, Yikai Zhao, Tong Yang and Aditya Akella, **ChainedFilter: Combining Membership Filters by Chain Rule**. Official faculty-linked PDF: https://utns.cs.utexas.edu/assets/papers/chainedfilter-sigmod24.pdf . All 15 pages and 1,335 layout-text lines read through references. This file bears arXiv 2308.13632v1, 25 August 2023, together with SIGMOD 2024 headers; it is not asserted to be the final camera-ready edition.

All pages were rasterized with pdftoppm and visually inspected in five three-page sheets. Figures 1–13 and Tables 1–3 were qualitatively reviewed. No values were digitized. Figure 1 separates finite-universe exact membership from arbitrary-universe approximate membership. Figure 2 illustrates allowed one-sided mappings. Figures 3 and 5 distinguish AND and alternating AND-NOT construction/query flow. Figure 4 compares a space bound, not allocated process memory. Figures 6–8 include construction failures and throughput/space tradeoffs. Figures 9–12 concern trained lookup prediction and a maintained LSM-level negative universe. Figure 13 is an empirical learned-filter extension; its general distribution theory remains open in the paper.

The chain rule is an asymptotic entropy identity for the stated uniform-positive-set assumptions, ignoring lower-order terms. Exactness is relative to the finite construction universe. The paper explicitly limits dynamic support and explains that adding new negatives requires a dynamic second stage. Its RocksDB experiment maintains an exclusion invariant for later SSTables; simply trusting an old static filter on new keys does not reproduce that experiment. Proofs were read, not mechanically verified. The secure-seed confidentiality remark is not adopted as a cryptographic guarantee.

Source experiments use up to a million positive keys, random 64-bit keys, ten repetitions, Intel hardware and packed logical-space accounting excluding construction memory. Our 32-bit authored universe, repaired local C++ integration, event-count study and concurrent Mac execution are different. No source speedup or real RocksDB workload is reproduced here.

## Released code

Private pinned checkout https://github.com/ChainedFilter/ChainedFilter at `1447fad5921552c7422eb5ed04836b26f9b71728`. README, src/Algorithm1.h, src/Algorithm2.h, src/Bloomier.h and all 445 lines of src/MurmurHash.h read. Also read Static Dictionary/main.cpp and its ChainedFilter.h and ChainedFilter_fast.h. The static dictionary entry point uses the regular, not fast, header. Remaining application source is outside this experiment's execution path and not claimed fully read.

The regular Bloomier constructor accepts a parameter called FingerSeed but never assigns its same-named member. The local integration adds exactly `this->FingerSeed=FingerSeed;` in that constructor. No original checkout file is edited. This is a disclosed premeasurement repair, not a faithful unmodified executable reproduction. Algorithm2 also leaves member state uninitialized, so it is not executed. The fast variant sets its fingerprint seed but failed the first technical sentinel construction; it is not substituted into the study.

The hashing helper performs signed seed multiplication in callers. Compilation uses `-fwrapv` and `-fno-strict-aliasing` to specify the intended wraparound and avoid alias-based optimization assumptions, with Clang C++17 and `-Wno-register` for the old declaration. These are explicit integration choices. The logical bit count returned by the implementation is not resident bytes: its Encoder is an int array even for short fingerprints.

Source has failed-build allocation leaks and destructor assumptions. A child process owns exactly one filter; process exit reclaims memory, and the wrapper does not call the destructor after a failed build. Existing internal seed retries are retained without extra outer retries. No root LICENSE was found in the tracked source inventory; the upstream implementation will not be copied into a public repository. The hash helper separately carries Austin Appleby's public-domain notice.

## Technical history before freeze

The initial visual conversion attempted system-Python fitz, which is unavailable; pdftoppm succeeded instead. Fast-header technical construction returned -1 for 10,000 positive and 40,000 negative sequential keys. The seed-initialized regular variant also returned -1 for that sentinel and for 65,536 positives. At 1,048,576 positive and 4,194,304 negative sequential keys it returned 4,777,594 logical bits and the three sentinel queries returned 1,0,0. These outputs are technical feasibility records, not study outcomes. The scientific generator uses a separately specified permuted key universe and includes construction failures without replacement.

## Proposed practical extension

Audit the boundary between a finite-universe filter and new negative queries. Route positive filter decisions through an authoritative immutable membership oracle. A bounded cache can retain only negatives that actually caused a verification lookup, instead of admitting every negative query. This is conventional admission-aware negative caching, not a new information-theoretic filter. The study measures whether it helps under predeclared repetition and drift conditions; it may fail, tie or regress. Membership changes and stale-cache invalidation remain untested and would need versioned invalidation in a real system.
