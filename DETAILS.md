# Detailed results — corpus v1

This document gives the full breakdown behind the leaderboard (RESULTS.md):
per-file results for every tool, mix sensitivity, the verification method, and
corpus composition. The host codec's (vsk) internal architecture / calibration
breakdown lives in the separate `jsonl-cc` repo (`docs/codec-notes.md`).

Reference machine: Intel i7-11800H (8C/16T), Windows 11. Single run.

## 1. Per-file results

### agent_buyuk — 16,000,057 B raw
| Tool | Size (B) | Ratio | enc | dec |
|---|---|---|---|---|
| zpaq-m5 | **854,743** | 18.72x | 27.2s | 25.8s |
| vsk | 891,105 | 17.96x | 32.1s | 2.4s |
| xz-9e | 1,160,396 | 13.79x | 6.3s | 0.1s |
| brotli-11-w24 | 1,189,155 | 13.46x | 22.0s | 0.1s |
| zstd-22-long | 1,192,236 | 13.42x | 11.1s | 0.0s |
| zstd-19 | 1,197,072 | 13.37x | 7.5s | 0.0s |
| bz2-9 | 1,286,818 | 12.43x | 1.3s | 0.3s |
| gzip-9 | 1,570,918 | 10.18x | 0.2s | 0.0s |

### agent_orta — 2,000,948 B raw
| Tool | Size (B) | Ratio | enc | dec |
|---|---|---|---|---|
| zpaq-m5 | **117,621** | 17.01x | 2.8s | 2.9s |
| vsk | 126,693 | 15.79x | 4.0s | 0.2s |
| xz-9e | 150,976 | 13.25x | 0.5s | 0.0s |
| brotli-11-w24 | 153,479 | 13.04x | 2.3s | 0.0s |
| zstd-22-long | 155,350 | 12.88x | 1.1s | 0.0s |
| zstd-19 | 155,592 | 12.86x | 0.8s | 0.0s |
| bz2-9 | 164,937 | 12.13x | 0.2s | 0.0s |
| gzip-9 | 197,705 | 10.12x | 0.0s | 0.0s |

### agent_kucuk — 257,402 B raw
| Tool | Size (B) | Ratio | enc | dec |
|---|---|---|---|---|
| zpaq-m5 | **19,926** | 12.92x | 0.4s | 0.4s |
| vsk | 21,702 | 11.86x | 0.5s | 0.0s |
| brotli-11-w24 | 22,480 | 11.45x | 0.3s | 0.0s |
| xz-9e | 23,168 | 11.11x | 0.1s | 0.0s |
| zstd-22-long | 23,713 | 10.85x | 0.2s | 0.0s |
| zstd-19 | 23,760 | 10.83x | 0.1s | 0.0s |
| bz2-9 | 25,703 | 10.01x | 0.0s | 0.0s |
| gzip-9 | 28,187 | 9.13x | 0.0s | 0.0s |

### apilog_buyuk — 16,000,073 B raw
| Tool | Size (B) | Ratio | enc | dec |
|---|---|---|---|---|
| **vsk** | **1,505,939** | 10.62x | 13.9s | 0.5s |
| zpaq-m5 | 1,571,425 | 10.18x | 32.6s | 33.0s |
| xz-9e | 1,998,400 | 8.01x | 7.8s | 0.1s |
| bz2-9 | 2,027,621 | 7.89x | 1.3s | 0.3s |
| brotli-11-w24 | 2,042,364 | 7.83x | 23.7s | 0.1s |
| zstd-22-long | 2,109,336 | 7.59x | 9.3s | 0.0s |
| zstd-19 | 2,109,862 | 7.58x | 7.3s | 0.0s |
| gzip-9 | 2,655,150 | 6.03x | 0.5s | 0.0s |

### apilog_orta — 2,000,147 B raw
| Tool | Size (B) | Ratio | enc | dec |
|---|---|---|---|---|
| **vsk** | **195,240** | 10.24x | 1.2s | 0.0s |
| zpaq-m5 | 207,053 | 9.66x | 3.3s | 3.3s |
| xz-9e | 254,444 | 7.86x | 0.6s | 0.0s |
| bz2-9 | 256,905 | 7.79x | 0.1s | 0.0s |
| brotli-11-w24 | 257,155 | 7.78x | 2.5s | 0.0s |
| zstd-19 | 268,923 | 7.44x | 0.6s | 0.0s |
| zstd-22-long | 268,970 | 7.44x | 0.7s | 0.0s |
| gzip-9 | 332,727 | 6.01x | 0.1s | 0.0s |

## 2. Overall total — 36,258,627 B raw

| Rank | Tool | TOTAL (B) | Ratio | vs vsk | enc | dec |
|---|---|---|---|---|---|---|
| 1 | vsk | **2,740,679** | 13.23x | — | 51.8s | **3.2s** |
| 2 | zpaq-m5 | 2,770,768 | 13.09x | +1.1% | 66.2s | 65.4s |
| 3 | xz-9e | 3,587,384 | 10.11x | +23.6% | 15.2s | 0.2s |
| 4 | brotli-11-w24 | 3,664,633 | 9.89x | +25.2% | 50.7s | 0.2s |
| 5 | zstd-22-long | 3,749,605 | 9.67x | +26.9% | 22.2s | 0.0s |
| 6 | zstd-19 | 3,755,209 | 9.65x | +27.0% | 16.4s | 0.0s |
| 7 | bz2-9 | 3,761,984 | 9.64x | +27.1% | 2.9s | 0.7s |
| 8 | gzip-9 | 4,784,687 | 7.58x | +42.7% | 0.8s | 0.1s |

Per-file wins: vsk 2/5 (both apilogs), zpaq 3/5 (the three agents).

## 3. Mix sensitivity (honesty note)

The total ranking is sensitive to the corpus mix. By raw size the mix is ~50%
agent / ~50% apilog. Compressed contributions:

| Slice | vsk | zpaq-m5 | Leader |
|---|---|---|---|
| agent total (18,258,407 B raw) | 1,039,500 | **992,290** | zpaq +4.8% |
| apilog total (18,000,220 B raw) | **1,701,179** | 1,778,478 | vsk +4.3% |
| overall | **2,740,679** | 2,770,768 | vsk +1.1% |

In a purely agent-weighted mix zpaq-m5 would lead the total; in a purely
apilog-weighted mix vsk's margin would grow. On the time axis, independent of the
mix, vsk's decompression is ~11–66x faster than zpaq (CM is symmetrically slow).

## 4. Verification method

- **Byte-exact roundtrip, two layers:** (a) `vsk cc` compresses → decompresses →
  byte-compares within each call and aborts on mismatch; (b) the runner does an
  independent decompress-and-compare in a separate process. The RT=OK in the
  table is (b)'s result and passed on all 8 tools × 5 files.
- **Consistency check:** on a fixed-seed 1 MB random blob no tool claimed
  sub-0.99x size (fake-compression guard).
- The corpus is deterministic: `gen_corpus.py` produces identical bytes from
  fixed seeds, verified by `SHA256SUMS`.

## 5. Corpus composition

corpus v1 is **entirely synthetic** — it contains no real conversation/log data.
The generator (`gen_corpus.py`): field names and record shapes imitate the real
agent-transcript format; text bodies are generated from a hand-written seed text
via order-2 Markov + entropy injection (random identifiers/numbers/paths). Since
there is no third-party content there is no redistribution restriction; the
corpus isn't distributed anyway — everyone regenerates it locally.

Known limitation: the synthetic text has lower entropy than real prose; the
absolute ratios (10–18x) are higher than those on real transcripts (3–4x). The
*relative* ranking across tools is informative; the absolute ratios do not
generalize. (Real-data measurements are in the `jsonl-cc` repo, `docs/codec-notes.md`
§3.)
