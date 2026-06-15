# LLM Transcript Compression Benchmark — Rules (draft v1)

## Goal
Measure compression tools comparably on the data types of the LLM era (agent
transcripts, API logs).

## Corpus
- `corpus v1` is generated **deterministically from fixed seeds** by
  `gen_corpus.py` and verified with `SHA256SUMS`. Once published the corpus is
  frozen; if a fix is needed a `v2` is issued and old scores stay in the v1
  column.
- Content is entirely synthetic (contains no real conversation data); its
  statistics imitate real agent transcripts. Text bodies are generated with
  entropy injection (random identifiers / numbers / paths / version strings) to
  avoid the excessive repetitiveness of pure Markov output.
- Size ladder: 256K / 2M / 16M (agent), 2M / 16M (apilog).

## Measurement
1. **Ranking metric:** total compressed size (bytes) across the corpus.
2. **Byte-exact roundtrip is required:** decompressed output must equal the input
   byte-for-byte. A tool that fails enters the table as `FAIL` and is not ranked.
3. **Consistency check:** any tool claiming sub-0.99x output on a fixed-seed 1 MB
   random-byte blob is disqualified (a fake-compression guard).
4. **Times are informational** (single machine, single run) and do not affect the
   ranking. **Multi-threading is allowed and is not symmetric across tools** — the
   time column must be read with this in mind (the host tool uses 16 threads;
   gzip/bz2/xz/zstd/brotli run single-threaded here).
5. Strongest general setting per tool; corpus-specific tuning / dictionary
   training is forbidden. Configurations used:
   - gzip `-9` · bz2 `-9` · xz `-9e`
   - zstd `-19` and `-22 --ultra --long=27` (two separate rows)
   - brotli `-q 11 -w 24` (same window as the host codec's internal brotli
     backend — stated explicitly so there is no asymmetry)
   - zpaq `-m5` (CM-class reference; if `tools/zpaq.exe` is present)

## Participation
To add a tool, open a PR adding the command/call to the `TOOLS` list in
`run_bench.py`. The tool must be installable by anyone (source or binary
distribution link in the PR description).

## Host declaration (transparency)
- The person publishing this benchmark is also the author of one of the codecs in
  the table (vsk).
- The host codec **is designed for this data type (structured JSONL / transcripts)**
  and the corpus models that same data type — this is the benchmark's category.
  But none of the codec's parameters are tuned against this corpus; the generator,
  seeds, and generation code are fully open.
- On general-purpose corpora (plain text, etc.) the host codec makes no claim
  against general-purpose tools; for out-of-niche results see established
  benchmarks like LTCB / Silesia.
- **Real-data calibration:** real agent transcripts are ~99% free text; on that
  data the codec is **roughly tied with brotli** (+0.35% total), with a byte-exact
  guarantee and never-lose property. The codec's defensible, double-digit edge is
  on **structured/log data** (columnar fields). The high agent ratios on the
  synthetic corpus are an artifact of low-entropy generation; the claim should be
  read accordingly. Full real-data tables live in the `jsonl-cc` repo
  (`docs/codec-notes.md` §3).

## Notes
- Reference machine: Intel i7-11800H (8C/16T), Windows 11. Time comparisons are a
  single run on this machine.
