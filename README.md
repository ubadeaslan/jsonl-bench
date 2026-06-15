# jsonl-bench

A **tool-agnostic** compression benchmark for the data types of the LLM era
(agent transcripts, API logs). Ranking metric: total compressed size across the
corpus. Byte-exact roundtrip is required.

Rules and host declaration: [RULES.md](RULES.md). Full breakdown:
[DETAILS.md](DETAILS.md).

## Running

```sh
pip install zstandard
python gen_corpus.py            # generates corpus/ (deterministic, SHA256SUMS)
python run_bench.py             # leaderboard -> RESULTS.md
```

The corpus is not stored in the repo; it is regenerated locally from fixed seeds.

## Adding a tool

Open a PR that adds a command/call to the `TOOLS` list in `run_bench.py`. The
tool must be installable by anyone (source/binary link in the PR).

### How vsk (the host codec) is run

vsk lives in a separate repo (`jsonl-cc`). Build it and point the benchmark at it
as an external tool:

```sh
# in the jsonl-cc repo:
cargo build --release
# then in this repo, one of:
export VSK_BIN=/path/vsk/target/release/vsk      # or put it on PATH
python run_bench.py
```

`run_bench.py` looks for vsk in order: `VSK_BIN` → `vsk` on PATH → a local
default. If vsk isn't installed you can skip it and run the other tools.

> Note: this corpus is **synthetic**; the absolute ratios do not generalize to
> real data (DETAILS.md §5). On real transcripts the host codec is tied with
> brotli; its edge is on structured/log data. Real-data tables: the `jsonl-cc` repo
> (`docs/codec-notes.md` §3).
