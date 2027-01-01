# Exploratory Stockfish 2.0 screen — 2027-01-01

**Result: candidate rejected for strength promotion.** The production engine is unchanged.

Baseline source: `b014d1cfea5cd34cda115dfdfc1a53d0ffd0627e`. Candidate source is the main.cpp in this experiment branch. The changes correct the side used for late-move-reduction history lookup, preserve the last completed aspiration-window root move, and experiment with conservative negative-static-exchange pruning after the first quiescence ply (checks, evasions, and promotions are exempt).

## Controlled conditions

GCC 14.2.0, C++20, -O3, -DNDEBUG, -pthread, PRUNEX_TT_BITS=20, same compiler and settings for both Prunex variants. Stockfish 2.0 tag sf_2.0, commit aa2de53a83ca5423c8c8007abf71f9afdf589d93, built with the repository's disclosed node-budget polling patch. The verifier recorded the published 7,224,363-node bench signature. Stockfish used one thread and 64 MiB hash; Prunex used one thread and 1,048,576 fixed table entries. Each game requested 15,000 nodes per move. Both variants were scheduled for the same four openings with colors reversed. The runs were concurrent, so wall time and NPS are not fair performance comparisons.

## Results

| Variant | Wins | Draws | Losses | Completed | Status |
|---|---:|---:|---:|---:|---|
| Baseline | 0 | 0 | 3 | 3 of 8 | Aborted — opponent exceeded budget |
| Candidate | 0 | 0 | 8 | 8 of 8 | Completed; failed strength screen |

The baseline stopped in game 4 on ply 49 when Stockfish reported 15,944 nodes, exceeding the existing 15,800-node maximum. Do not treat that game as a loss or draw, and do not compare the two aggregate scores. The partial record is retained. Do not widen tolerance after seeing the results; correct and pre-register node-limit enforcement, then rerun both variants.

Native search-regression executable exited zero; starting-position perft depth 4 returned 197,281. The five-position depth-5 benchmark searched 277,183 nodes in the baseline and 208,052 in the candidate. Fewer nodes are not evidence of improved playing strength; the candidate lost every completed game against the reference opponent.

This is an exploratory screen, not the formal 64-game strength ladder or an Elo estimate. The production engine does not claim superiority over Stockfish 2.0.

## Reproduction

Clone the baseline revision and the experiment branch into separate working trees. Compile both with the flags above, placing executables in baseline/prunex and candidate/prunex. Build Stockfish with the pinned tag and existing patch using the repository's strength-ladder workflow instructions; place its binary at stockfish/src/stockfish. Install python-chess 1.11.2. Put the checked out baseline repository at prunex/ relative to the working directory (the screen script imports its match harness). Run screen.py in that directory. Preserve every completed game; the original baseline aborted instead of silently relaxing its criterion.

Files include the screen script, both PGNs and per-move records, candidate summary, diagnostic output, separate depth-5 benchmark logs, and opponent verification. Executable hashes:
- baseline: e68a61238d02eb54a472d98826d95645352b01f04d189d1ec1e6b0b1947812e8
- candidate: 20e491f9fe79da60a9200f79f077221a06ae07d6e59614c866b59aae58bd7ca0
- Stockfish: 00498a49d19c199bfc5a084d776f651271c77283b0a48da9d75a6b23645f8169
- opponent patch: 485307ca8dbd3c181f0e67499dc6e252fe4e99c4b6a9c7bb0714c483658c8908
