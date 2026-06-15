# LLM Transcript Compression Benchmark — corpus v1

Ranking: total compressed size across the corpus. Byte-exact roundtrip is required.
Times are informational (single machine, single run; thread usage is not
symmetric across tools — see RULES.md).

> This leaderboard uses a **synthetic** corpus. On real transcript data vsk is ~tied with brotli (+0.35%); the real double-digit edge is on structured/log data. Full real-data tables: the `jsonl-cc` repo (docs/codec-notes.md §3).

| tool | agent_buyuk | agent_kucuk | agent_orta | apilog_buyuk | apilog_orta | TOTAL | enc | dec | RT |
|---|---|---|---|---|---|---|---|---|---|
| raw | 16000057 | 257402 | 2000948 | 16000073 | 2000147 | 36258627 | | | |
| vsk | 891105 | 21702 | 126693 | 1505939 | 195240 | **2740679** | 51.8s | 3.2s | OK |
| zpaq-m5 | 854743 | 19926 | 117621 | 1571425 | 207053 | **2770768** | 66.2s | 65.4s | OK |
| xz-9e | 1160396 | 23168 | 150976 | 1998400 | 254444 | **3587384** | 15.2s | 0.2s | OK |
| brotli-11-w24 | 1189155 | 22480 | 153479 | 2042364 | 257155 | **3664633** | 50.7s | 0.2s | OK |
| zstd-22-long | 1192236 | 23713 | 155350 | 2109336 | 268970 | **3749605** | 22.2s | 0.0s | OK |
| zstd-19 | 1197072 | 23760 | 155592 | 2109862 | 268923 | **3755209** | 16.4s | 0.0s | OK |
| bz2-9 | 1286818 | 25703 | 164937 | 2027621 | 256905 | **3761984** | 2.9s | 0.7s | OK |
| gzip-9 | 1570918 | 28187 | 197705 | 2655150 | 332727 | **4784687** | 0.8s | 0.1s | OK |
