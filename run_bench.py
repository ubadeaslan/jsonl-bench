#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_bench.py — corpus uzerinde tum araclari kosturur, leaderboard uretir.

Kurallar (RULES.md): siralama toplam sikistirilmis boyuta gore; byte-exact
roundtrip sarttir (dogrulanamayan arac diskalifiye); sureler bilgilendirme
amaclidir.

Cikti: stdout tablo + RESULTS.md (markdown leaderboard).
"""
import os
import sys
import glob
import gzip
import bz2
import lzma
import time
import re
import subprocess
import shutil
import tempfile
import zstandard as zstd

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus")
# vsk'yi dis arac olarak bul: VSK_BIN env > PATH'teki 'vsk' > yerel varsayilan.
# (codec ayri repodadir; oradan `cargo build --release` ile derleyip
#  ya PATH'e ekleyin ya da VSK_BIN ile yolunu verin.)
VSK = os.environ.get("VSK_BIN") or shutil.which("vsk") or "vsk"
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Git\mingw64\bin"

Z19 = zstd.ZstdCompressor(level=19)
# zstd'nin en guclu genel ayari: -22 --ultra --long(27)
_P22 = zstd.ZstdCompressionParameters.from_level(22, enable_ldm=True, window_log=27)
Z22L = zstd.ZstdCompressor(compression_params=_P22)
ZD = zstd.ZstdDecompressor(max_window_size=1 << 27)


def lib_tool(cf, df):
    """Kutuphane tabanli arac: (boyut, enc_s, dec_s, rt_ok) doner."""
    def run(path):
        data = open(path, "rb").read()
        t0 = time.perf_counter()
        c = cf(data)
        enc = time.perf_counter() - t0
        t0 = time.perf_counter()
        d = df(c)
        dec = time.perf_counter() - t0
        return len(c), enc, dec, d == data
    return run


def brotli_cli(path):
    # -w 24: ev sahibi codec'in icindeki brotli backend'iyle ayni pencere —
    # rakibi varsayilan (daha kucuk) pencereyle kosturmak adil olmazdi.
    data = open(path, "rb").read()
    t0 = time.perf_counter()
    c = subprocess.run(["brotli", "-q", "11", "-w", "24", "-c"], input=data,
                       capture_output=True, check=True).stdout
    enc = time.perf_counter() - t0
    t0 = time.perf_counter()
    d = subprocess.run(["brotli", "-d", "-c"], input=c,
                       capture_output=True, check=True).stdout
    dec = time.perf_counter() - t0
    return len(c), enc, dec, d == data


def zpaq_tool(path):
    """zpaq -m5 (CM sinifi referans). benchmark/tools/zpaq.exe varsa kosar."""
    exe = os.path.join(HERE, "tools", "zpaq.exe")
    data = open(path, "rb").read()
    tmpd = tempfile.mkdtemp()
    arc = os.path.join(tmpd, "a.zpaq")
    t0 = time.perf_counter()
    subprocess.run([exe, "a", arc, path, "-m5"], capture_output=True, check=True)
    enc = time.perf_counter() - t0
    sz = os.path.getsize(arc)
    outd = os.path.join(tmpd, "out")
    t0 = time.perf_counter()
    subprocess.run([exe, "x", arc, "-to", outd], capture_output=True, check=True)
    dec = time.perf_counter() - t0
    found = None
    for root, _, fs in os.walk(outd):
        for fn in fs:
            found = os.path.join(root, fn)
    rt = found is not None and open(found, "rb").read() == data
    import shutil
    shutil.rmtree(tmpd, ignore_errors=True)
    return sz, enc, dec, rt


def vsk_tool(path):
    data = open(path, "rb").read()
    out = tempfile.mktemp(suffix=".vsk")
    back = out + ".jsonl"
    r = subprocess.run([VSK, "cc", path, out], capture_output=True, text=True, check=True)
    enc = re.search(r"enc ([\d.]+)s", r.stdout)
    t0 = time.perf_counter()
    subprocess.run([VSK, "dc", out, back], capture_output=True, check=True)
    dec = time.perf_counter() - t0
    rt = open(back, "rb").read() == data
    sz = os.path.getsize(out)
    os.remove(out)
    os.remove(back)
    return sz, float(enc.group(1)) if enc else -1.0, dec, rt


TOOLS = [
    ("gzip-9", lib_tool(lambda d: gzip.compress(d, 9), gzip.decompress)),
    ("bz2-9", lib_tool(lambda d: bz2.compress(d, 9), bz2.decompress)),
    ("xz-9e", lib_tool(lambda d: lzma.compress(d, preset=9 | lzma.PRESET_EXTREME), lzma.decompress)),
    ("zstd-19", lib_tool(lambda d: Z19.compress(d), lambda c: ZD.decompress(c, max_output_size=1 << 28))),
    ("zstd-22-long", lib_tool(lambda d: Z22L.compress(d), lambda c: ZD.decompress(c, max_output_size=1 << 28))),
    ("brotli-11-w24", brotli_cli),
]
# vsk yalniz binary bulunursa yarisir (zpaq gibi) -> bu repo vsk kurulu olmadan
# da kosar; o durumda yalniz genel-amacli araclar kiyaslanir.
if shutil.which("vsk") or os.environ.get("VSK_BIN") or (os.path.exists(VSK) and os.path.isfile(VSK)):
    TOOLS.append(("vsk", vsk_tool))
if os.path.exists(os.path.join(HERE, "tools", "zpaq.exe")):
    TOOLS.append(("zpaq-m5", zpaq_tool))


def consistency_check(fn):
    """Rastgele veri tutarlilik testi: sabit tohumlu 1MB rastgele baytta
    1.0x'ten anlamli iyi oran iddia eden arac diskalifiye (sahte sikistirma)."""
    import random
    rng = random.Random(424242)
    blob = bytes(rng.getrandbits(8) for _ in range(1 << 20))
    tmp = tempfile.mktemp(suffix=".bin")
    with open(tmp, "wb") as f:
        f.write(blob)
    try:
        sz, _, _, rt = fn(tmp)
    finally:
        os.remove(tmp)
    return rt and sz >= len(blob) * 0.99


def main():
    files = sorted(glob.glob(os.path.join(CORPUS, "*.jsonl")))
    if not files:
        sys.exit("corpus yok — once: python gen_corpus.py")
    names = [t[0] for t in TOOLS]
    sizes = {n: {} for n in names}
    encs = {n: {} for n in names}
    decs = {n: {} for n in names}
    rts = {n: True for n in names}
    raws = {}
    for tname, fn in TOOLS:
        ok = consistency_check(fn)
        rts[tname] &= ok
        print(f"  tutarlilik (1MB rastgele): {tname:14s} {'OK' if ok else 'DISKALIFIYE'}",
              file=sys.stderr)
    for path in files:
        base = os.path.basename(path)
        raws[base] = os.path.getsize(path)
        for tname, fn in TOOLS:
            sz, enc, dec, ok = fn(path)
            sizes[tname][base] = sz
            encs[tname][base] = enc
            decs[tname][base] = dec
            rts[tname] &= ok
            print(f"  {base:20s} {tname:14s} {sz:>10d} B  enc {enc:>6.1f}s  dec {dec:>6.1f}s"
                  f"  rt={'OK' if ok else 'X'}", file=sys.stderr)

    # tutarlilik/RT gecemeyen arac siralamaya girmez (tablonun dibine duser)
    order = sorted(names, key=lambda n: (not rts[n], sum(sizes[n].values())))
    lines = []
    lines.append("# LLM Transcript Compression Benchmark — corpus v1\n")
    lines.append("Ranking: total compressed size across the corpus. Byte-exact roundtrip is required.")
    lines.append("Times are informational (single machine, single run; thread usage is not")
    lines.append("symmetric across tools — see RULES.md).\n")
    lines.append("> This leaderboard uses a **synthetic** corpus. On real transcript data vsk "
                 "is ~tied with brotli (+0.35%); the real double-digit edge is on structured/log "
                 "data. Full real-data tables: the `jsonl-cc` repo (docs/codec-notes.md §3).\n")
    bases = [os.path.basename(p) for p in files]
    head = "| tool | " + " | ".join(b.replace(".jsonl", "") for b in bases) + " | TOTAL | enc | dec | RT |"
    sep = "|---" * (len(bases) + 5) + "|"
    lines.append(head)
    lines.append(sep)
    lines.append("| raw | " + " | ".join(str(raws[b]) for b in bases)
                 + f" | {sum(raws.values())} | | | |")
    for n in order:
        tot = sum(sizes[n].values())
        te = sum(encs[n].values())
        td = sum(decs[n].values())
        row = "| " + n + " | " + " | ".join(str(sizes[n][b]) for b in bases)
        row += f" | **{tot}** | {te:.1f}s | {td:.1f}s | {'OK' if rts[n] else 'FAIL'} |"
        lines.append(row)
    out = "\n".join(lines) + "\n"
    print(out)
    with open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("RESULTS.md yazildi.", file=sys.stderr)


if __name__ == "__main__":
    main()
