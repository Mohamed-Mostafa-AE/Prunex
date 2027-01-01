# Prunex

<div align="center">
  <img src="website/public/prunex-mark.png" alt="Prunex mark" width="116" />
  <h2>Free Chess Practice &amp; Learning</h2>
  <p><strong>Play · Review · Learn · Open-source C++20 engine</strong></p>
  <p>
    <a href="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/native-ci.yml"><img src="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/native-ci.yml/badge.svg" alt="Native CI" /></a>
    <a href="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/windows-build.yml"><img src="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/windows-build.yml/badge.svg" alt="Windows CI" /></a>
    <a href="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/wasm-ci.yml"><img src="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/wasm-ci.yml/badge.svg" alt="WebAssembly CI" /></a>
    <a href="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/codeql.yml"><img src="https://github.com/Mohamed-Mostafa-AE/Prunex/actions/workflows/codeql.yml/badge.svg" alt="CodeQL" /></a>
  </p>
  <p><a href="https://prunex-play.vercel.app/"><strong>Start practicing chess ↗</strong></a></p>
</div>

---

Prunex is a free chess practice and learning platform built around playing games, reviewing decisions, and understanding alternative moves. Its native C++20 engine implements board representation, legal move generation, search, static evaluation, and the Universal Chess Interface (UCI). The same engine powers the browser experience through WebAssembly; the repository also includes a Windows desktop interface and regression tests.

## Learn through play

1. **Practice:** play a game against the engine in [Prunex Play](https://prunex-play.vercel.app/).
2. **Review:** revisit moves, examine the evaluation and leading variations, and identify key turning points.
3. **Reflect:** compare your choices with the engine's suggestions and try applying those insights in the next game.
4. **Study critical positions:** revisit the board before a rated mistake or a candidate sacrifice. Newly analyzed games show the engine's preferred legal move in standard algebraic notation and the completed search depth. The study queue prioritizes the learner's largest rated errors and reserves a slot for a low-loss sacrifice when available. Reanalyze older saved games to populate move suggestions.

Move-quality labels are budget-dependent heuristics, not proof of tactical soundness or an equivalence to another engine's grading system.

The educational focus is self-directed practice and game review, not a formal lesson curriculum or a claim of measured learning gains. The browser play and review features are intended to be free to use.

**Current native engine version: 0.8.0.**

## Project components

| Component | Scope |
|---|---|
| **Native engine** | Independent C++20 implementation; 0x88 board, move generation, search, handcrafted tapered evaluation, and UCI |
| **Windows desktop** | Native GUI linked to the engine implementation |
| **WebAssembly target** | The same C++20 engine compiled with Emscripten; versioned evaluation and time-bounded iterative-deepening search API |
| **Prunex Play** | Browser application for playing and reviewing games; runs the native Prunex 0.8.0 engine compiled to WebAssembly |
| **Offline data tools** | Licensed PGN ingestion, deterministic corpus splitting, provenance manifests, static-evaluation annotation, and calibration diagnostics |

## Native engine architecture

### Board and position representation

- 0x88 mailbox board representation with FEN loading
- Legal move generation with castling, en passant, and all four promotion choices
- Make/undo position transitions and king-safety validation
- Deterministic Zobrist position hashing

### Search

The native engine uses iterative-deepening negamax with alpha–beta pruning and principal-variation search.

Implemented search components include:

- Transposition-table lookup and bound storage
- Hash-move, promotion, killer-move, and history-based ordering, with static-exchange evaluation for capture ordering
- Aspiration windows with widening on fail-low/fail-high
- Late-move reductions with re-search when required
- Quiescence search with check evasions
- Repetition and fifty-move draw handling, plus insufficient-material detection
- Null-move pruning with verification at greater depths for suitable non-PV positions
- Check extensions and mate-distance score normalization
- Time-managed search and UCI cancellation

The implementation is deliberately documented as it exists today; no unsupported claims about a full modern engine feature set or measured playing strength are made.

See the [Prunex native search-kernel diagram and implementation walkthrough](docs/search-kernel.md). Run `python3 tools/visualize_search_kernel.py` to regenerate its standalone SVG from the documented source map.

### Static evaluation

The native evaluator is **handcrafted and tapered**. It combines material values and piece-square/positional terms with middlegame/endgame phase blending. Current terms include:

- Piece activity and centralization
- Pawn advancement, doubled and isolated pawn penalties
- Passed-pawn and connected-pawn bonuses
- Bishop-pair bonus
- King shelter
- Rook-file bonuses

Prunex Play runs the same native C++20 engine through its WebAssembly build. The browser application adds worker orchestration, game-review scheduling, expected-points calibration, move-quality grading, archive integration, and presentation.

## Building the native engine

### Requirements

- CMake 3.20 or newer
- A C++20 compiler
- Windows: Visual Studio 2022 with **Desktop development with C++**
- Linux: GCC or Clang with C++20 support

### Windows — Visual Studio

```powershell
cmake -S . -B build -A x64
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

### Linux — GCC

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

### Linux — Clang

```bash
cmake -S . -B build-clang -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=clang++
cmake --build build-clang --parallel
ctest --test-dir build-clang --output-on-failure
```

## Using the engine

Prunex speaks UCI and can be loaded by a UCI-compatible chess GUI.

Start the engine from a terminal:

```bash
./build/prunex
```

Example UCI session:

```text
uci
isready
ucinewgame
position startpos moves e2e4 e7e5
go depth 8
stop
quit
```

The engine also exposes diagnostic commands:

```bash
./build/prunex --perft 4
./build/prunex --perft-fen "<FEN>" 4
./build/prunex --bench
./build/prunex --bench 6
```

The native benchmark reports search throughput for a fixed set of positions, including node counts, elapsed time, and nodes per second. It is a repeatable performance measurement, not a playing-strength rating. Prunex does not publish an Elo rating.

The fixed benchmark contains five positions (starting position, Kiwipete, a rook endgame, a closed-center position, and an open position). It clears the transposition table and search-ordering state before each position, then reports the best move, node count, elapsed time, and aggregate nodes per second. The default depth is 5; supported depths are 1–10.

Benchmark NPS is a repeatable search-throughput measurement, not a playing-strength rating.

## Validation

The native CTest suite contains **47 regression cases** covering perft, move generation, position handling, search outcomes, draw rules, static-exchange evaluation, UCI behaviour, time controls, invalid inputs, and a fixed-position benchmark smoke test.

The previously tested main commit was `89a60ba3665674121cd42d98840257eba346577c`. The native engine source in that commit is unchanged from the source revision `715639559b91d0b8b359a5d3e7a2619075c2f144`, which was rebuilt and tested locally on 9 November 2026:

| Configuration | Result |
|---|---:|
| GCC 11.5 Release | 47/47 |
| Clang 15.0.7 Release | 47/47 |
| GCC 11.5 AddressSanitizer + UndefinedBehaviorSanitizer | 47/47 |
| Windows 2022 / Visual Studio 2022 x64 Release | 47/47 |

The post-merge GitHub Actions runs on that historical commit also passed:

- [Website production build, dependency audit, browser smoke tests, and training-data checks](https://github.com/Mohamed-Mostafa-AE/Prunex/actions/runs/42686690073)
- [Windows x64 build, full native regression suite, UCI startup, and desktop smoke test](https://github.com/Mohamed-Mostafa-AE/Prunex/actions/runs/42686689854)
- [CodeQL C/C++ and JavaScript/TypeScript analyses](https://github.com/Mohamed-Mostafa-AE/Prunex/actions/runs/42686689576)

The Windows x64 build artifact is available [here](https://github.com/Mohamed-Mostafa-AE/Prunex/actions/runs/42686689854/artifacts/13703744988). The manifest records main commit `89a60ba3665674121cd42d98840257eba346577c` and SHA-256 hashes for both executables.

These automated checks do not replace physical Windows 10/11 client acceptance, a data-bearing backup/restore drill, or production service verification. They are not an independently measured playing-strength rating.

For historical context, the 6 November 2026 release-candidate commit `4bb43dbacb7a8c567c4a0aa0451f4e8e6a561dd9` passed its then-current 46-case matrix. Those results apply to that earlier revision, not the current 47-case source.

See [Testing](docs/testing.md) for the detailed methodology and historical run records.

### Fresh native verification — 1 January 2027

Source revision `dd48ef864920e12641be6c0d05766b896323f7d7`: compiled the console engine and search-test executable with GCC 14.2.0, C++20, -O2, and the default 18-bit transposition table. All 17 registered perft expected-count checks passed (including zero depth, starting position depth 4 = 197,281, and Kiwipete depth 3 = 97,862). The native search regression executable, UCI node-limit test, and fixed-position benchmark smoke test completed successfully. CMake was not installed, so this was a targeted rerun, not a fresh full 47-case CTest matrix or browser/Windows acceptance.

## Research foundations

- Knuth & Moore (1975), [An analysis of alpha-beta pruning](https://doi.org/10.1016/0004-3702%2875%2990019-3). Foundational analysis of game-tree pruning; Prunex adds its own search choices.
- Charness, Tuffiash, Krampe, Reingold & Vasyukova (2005), [The role of deliberate practice in chess expertise](https://doi.org/10.1002/acp.1106). Supports the educational motivation for focused study; it is not an evaluation of Prunex or evidence of its learning outcomes.

## WebAssembly

The repository includes an Emscripten build of the native C++ implementation. Its versioned C API exposes FEN evaluation, fixed-depth parity search, time-bounded iterative-deepening search, completed-depth reporting, and node counts. The WebAssembly workflow compares its output with a native reference implementation. Prunex Play loads the generated WebAssembly module in a dedicated worker, so opponent play and game review use the same Prunex 0.8.0 engine implementation as the native application.

## Offline data and evaluation diagnostics

The offline tools under `tools/training/` can:

1. Ingest a licensed PGN corpus and verify its source archive checksum.
2. Filter invalid, unfinished, duplicate, and unsupported-variant games.
3. Split data deterministically by complete game.
4. Write train, validation, and test JSONL files with a provenance manifest.
5. Annotate positions using the native Prunex static evaluator.
6. Fit and report held-out expected-points calibration diagnostics.

These tools do **not** train or create engine weights, or automatically modify the evaluator. A lower calibration loss is not evidence of stronger play. See [Training-data ingestion](docs/training-data-ingestion.md) and [the tool guide](tools/training/README.md).

## Try Prunex Play

- **Public website:** https://prunex-play.vercel.app/
- **Release-candidate preview:** https://prunex-review.vercel.app/

Prunex Play is a separate browser application for playing and reviewing chess games; it runs the native C++ engine compiled to WebAssembly. Game Review uses a configurable analysis-time budget of 3, 10, 15, 20, or 30 seconds per non-terminal position, with 15 seconds as the default. A time budget does not guarantee a fixed search depth or a specific move-quality outcome.

## Project name

The name **Prunex** combines two ideas:

- **PRUN** comes from alpha–beta **PRUNing**.
- **EX** represents **competitive execution**: carrying out the search while accounting for the opponent's possible replies.

This is the intended naming inspiration, not a formally standardized acronym. See [Project-name origin](docs/project-name.md).

## Documentation

- [System architecture](docs/architecture.md)
- [Evaluation architecture](docs/evaluation-intelligence.md)
- [Testing and benchmark methodology](docs/testing.md)
- [Engineering review](docs/engineering-review.md)
- [Development notes](docs/development-notes.md)
- [Training-data ingestion](docs/training-data-ingestion.md)
- [Windows desktop acceptance checklist](docs/windows-desktop-checklist.md)
- [Finalization and release gates](docs/finalization-gates.md)
- [Independent engine-strength development plan](docs/engine-strength-development-plan.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Licensing and third-party notices

Original Prunex contributions in this repository are released under the **MIT License**. The license scope and separately licensed components are documented in [LICENSE-SCOPE.md](LICENSE-SCOPE.md).

The Python training tools are separately licensed under GPL-3.0-or-later. Chess-piece artwork, dependencies, and datasets also retain their own applicable licenses, attribution, and corresponding-source notices. See [website/README.md](website/README.md), [tools/training/LICENSE](tools/training/LICENSE), and the notices distributed with the site. The root MIT license does not relicense separately licensed material.

---

<div align="center">
  <sub>Build carefully. Measure honestly. Improve continuously.</sub>
</div>
