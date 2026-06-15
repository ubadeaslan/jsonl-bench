#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_corpus.py — LLM transkript sikistirma benchmark'i icin deterministik
sentetik corpus uretici (v1).

Gercek agent transkriptlerinin ISTATISTIKLERINI taklit eder (kayit sekilleri,
alan tipleri, uuid zincirleri, artan timestamp'ler, ic ice JSON, dogal-dil
benzeri metin govdeleri) ama icerik tamamen uretilmistir — gizlilik sorunu yok.

Tum rastgelelik sabit tohumlu (random.Random); ayni Python'da ayni baytlar
uretilir. Dogrulama: SHA256SUMS dosyasi.

Kullanim: python gen_corpus.py [cikti_dizini=corpus]
"""
import os
import sys
import json
import hashlib
import random

# ---------------- metin uretimi (order-2 Markov) ----------------
SEED_TEXT = """
The compression ratio depends heavily on the structure of the input data and
the entropy of the underlying byte stream. When the records share a common
schema the columnar transform groups similar values together so the backend
can exploit long range redundancy. We measured the output size on every file
and compared it against the strongest general purpose compressors available.
The suffix array construction dominates the running time of the transform so
replacing the naive sort with an induced sorting algorithm gives a large
speedup. Each candidate stream is compressed independently and the smallest
result wins which guarantees that the codec never loses to its own backends.
If the verification step fails for a line we store the raw bytes as an
exception and the file still round trips exactly. The benchmark corpus is
generated deterministically from a fixed seed so anyone can reproduce the
exact bytes and verify the checksums. Modelin cikti kalitesi veri yapisina
bagli oldugu icin testleri hem yapay hem gercek kayitlarla kosuyoruz. Sutun
bazli donusum benzer degerleri yan yana getirdigi icin sikistirma orani
belirgin sekilde artiyor. Bu satirda kucuk bir hata var sanirim fonksiyonun
donus tipini kontrol eder misin. The parser rejects unpaired surrogates and
falls back to the exception path which keeps the guarantee intact. Please run
the tests again after rebuilding the release binary and report the timing
numbers for the large files. Bellek kullanimi blok boyutuyla dogrusal artiyor
ama paralel kosumda toplam sure dusuyor. The dictionary mode stores each
unique string once and references it with a varint index which is much
smaller for repeated identifiers.
Yesterday the deployment failed because the migration script assumed the
column already existed in the production database. Rolling back took twenty
minutes and we lost two batches of telemetry events that were buffered in
memory. The incident review suggested adding an idempotency key to every
write path and validating the schema version before applying any change.
Customers reported intermittent timeouts on the checkout endpoint during the
holiday traffic spike. Profiling revealed lock contention inside the session
cache and an unbounded retry loop that amplified the load. After we switched
to a sharded map with striped locks the ninety ninth percentile latency
dropped from eight hundred milliseconds to ninety. Bir sonraki surumde
kullanici arayuzune koyu tema destegi ekleyecegiz ve klavye kisayollarini
yapilandirilabilir hale getirecegiz. Tasarim ekibi ikonlari yeniden cizdi ve
erisilebilirlik denetiminden gecirdi. The quarterly report shows revenue
growth of twelve percent driven mostly by the enterprise tier while churn in
the starter plan remains a concern for the finance team. Legal asked us to
update the data retention policy and document where personally identifiable
information is stored across the pipeline. Researchers fine tuned the model
on a curated mixture of code and dialogue and observed better instruction
following with fewer hallucinated citations. The ablation removed the
auxiliary loss and the benchmark score dropped by two points which confirms
the hypothesis about gradient interference. Hava bugun cok guzel oldugu icin
toplantiyi terasta yaptik ve sprint planini orada bitirdik. Yeni gelen
stajyer ilk hatasini production ortaminda degil staging ortaminda yapti ki
bu da onboarding dokumantasyonunun ise yaradigini gosteriyor. The kernel
scheduler migrated the worker threads across cores and the cache misses
doubled until we pinned the affinity mask. Compiling with link time
optimization shaved eleven percent off the binary size but doubled the build
duration on the continuous integration runners. The translation layer
normalizes unicode before tokenization otherwise the byte pair encoder
splits accented characters inconsistently across locales. Marketing wants a
launch blog post with reproducible numbers and a chart comparing against the
previous generation so please export the raw measurements as csv.
"""

CODE_SNIPPETS = [
    "fn compress(data: &[u8]) -> Vec<u8> {\n    let sa = suffix_array(data);\n    encode(sa)\n}",
    "for chunk in data.chunks(BLOCK) {\n    let c = backend.compress(chunk)?;\n    out.extend(c);\n}",
    "def roundtrip(path):\n    blob = compress(open(path,'rb').read())\n    assert decompress(blob) == data",
    "cargo build --release && ./target/release/bench corpus/*.jsonl",
    "if ratio < 1.0 {\n    return Err(Error::Expanded);\n}",
    "SELECT name, size, ratio FROM results ORDER BY size ASC LIMIT 10;",
]


class Markov:
    """Order-2 kelime zinciri + entropi enjeksiyonu: arada rastgele tanimlayici,
    sayi, yol, hex uretir ki metin gercek transkript nesri gibi 'kirli' olsun
    (saf Markov fazla tekrarli kaliyor ve yapisal yontemleri kayiriyordu)."""

    def __init__(self, text):
        words = text.split()
        self.table = {}
        for i in range(len(words) - 2):
            self.table.setdefault((words[i], words[i + 1]), []).append(words[i + 2])
        self.starts = list(self.table.keys())

    def _noise(self, rng):
        r = rng.random()
        if r < 0.25:
            return str(rng.randrange(1, 100000))
        if r < 0.45:
            return f"0x{rng.getrandbits(rng.choice([16, 32])):x}"
        if r < 0.62:
            return rng.choice(["src", "lib", "tests", "build"]) + "/" + \
                rng.choice(["main", "codec", "utils", "bench", "io"]) + \
                rng.choice([".rs", ".py", ".json", ".md"])
        if r < 0.80:
            a = rng.choice(["get", "set", "parse", "encode", "flush", "merge"])
            b = rng.choice(["Block", "Stream", "Header", "Index", "Record"])
            return a + b + ("()" if rng.random() < 0.5 else "")
        return f"v{rng.randrange(0,4)}.{rng.randrange(0,20)}.{rng.randrange(0,99)}"

    def gen(self, rng, n_words):
        k = self.starts[rng.randrange(len(self.starts))]
        out = [k[0], k[1]]
        for _ in range(n_words - 2):
            if rng.random() < 0.06:
                out.append(self._noise(rng))
                continue
            nxt = self.table.get((out[-2], out[-1]))
            if not nxt:
                k = self.starts[rng.randrange(len(self.starts))]
                out.extend([k[0], k[1]])
                continue
            out.append(nxt[rng.randrange(len(nxt))])
        return " ".join(out[:n_words])


MK = Markov(SEED_TEXT)


def gen_uuid(rng):
    b = rng.getrandbits(128)
    h = f"{b:032x}"
    # surum/varyant bitleri gercekci olsun
    return f"{h[0:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"


def iso(ts_ms):
    import datetime
    dt = datetime.datetime.fromtimestamp(ts_ms / 1000.0, tz=datetime.timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{int(ts_ms % 1000):03d}Z"


def dump(rec):
    return json.dumps(rec, ensure_ascii=False, separators=(",", ":"))


# ---------------- agent transkripti ----------------
def gen_agent(rng, target_bytes, f):
    session = gen_uuid(rng)
    cwd = "C:\\Users\\dev\\projects\\" + rng.choice(["compressor", "webapp", "pipeline"])
    version = f"{rng.randrange(1,3)}.0.{rng.randrange(10,99)}"
    branch = rng.choice(["main", "dev", "feature/columns"])
    model = "claude-sonnet-4-6"
    ts = 1760000000000 + rng.randrange(0, 10**9)
    parent = None
    size = 0
    while size < target_bytes:
        ts += rng.randrange(200, 90000)
        u = gen_uuid(rng)
        common = {
            "parentUuid": parent,
            "isSidechain": False,
            "userType": "external",
            "cwd": cwd,
            "sessionId": session,
            "version": version,
            "gitBranch": branch,
        }
        roll = rng.random()
        if roll < 0.30:
            rec = dict(common)
            rec.update({
                "type": "user",
                "message": {"role": "user", "content": MK.gen(rng, rng.randrange(8, 120))},
                "uuid": u,
                "timestamp": iso(ts),
            })
        elif roll < 0.62:
            content = [{"type": "text", "text": MK.gen(rng, rng.randrange(30, 400))}]
            if rng.random() < 0.35:
                content.append({
                    "type": "tool_use",
                    "id": "toolu_" + f"{rng.getrandbits(96):024x}",
                    "name": rng.choice(["Bash", "Read", "Edit", "Grep"]),
                    "input": {
                        "command": rng.choice(CODE_SNIPPETS),
                        "description": MK.gen(rng, 5),
                    },
                })
            rec = dict(common)
            rec.update({
                "type": "assistant",
                "message": {
                    "id": "msg_" + f"{rng.getrandbits(96):024x}",
                    "type": "message",
                    "role": "assistant",
                    "model": model,
                    "content": content,
                    "stop_reason": None,
                    "usage": {
                        "input_tokens": rng.randrange(2, 60000),
                        "output_tokens": rng.randrange(2, 4000),
                        "cache_read_input_tokens": rng.randrange(0, 200000),
                    },
                },
                "requestId": "req_" + f"{rng.getrandbits(64):016x}",
                "uuid": u,
                "timestamp": iso(ts),
            })
        elif roll < 0.90:
            rec = dict(common)
            rec.update({
                "type": "user",
                "message": {
                    "role": "user",
                    "content": [{
                        "tool_use_id": "toolu_" + f"{rng.getrandbits(96):024x}",
                        "type": "tool_result",
                        "content": MK.gen(rng, rng.randrange(10, 250)),
                    }],
                },
                "toolUseResult": {
                    "stdout": MK.gen(rng, rng.randrange(5, 150)),
                    "stderr": "",
                    "interrupted": False,
                    "isImage": False,
                },
                "uuid": u,
                "timestamp": iso(ts),
            })
        else:
            rec = {
                "type": "summary",
                "summary": MK.gen(rng, rng.randrange(4, 12)),
                "leafUuid": u,
            }
        line = dump(rec) + "\n"
        f.write(line)
        size += len(line.encode("utf-8"))
        parent = u


# ---------------- API logu ----------------
def gen_apilog(rng, target_bytes, f):
    services = ["auth", "billing", "inference", "gateway", "storage"]
    routes = ["/v1/complete", "/v1/embed", "/v1/models", "/health", "/v1/usage"]
    users = [gen_uuid(rng) for _ in range(50)]
    ts = 1760000000000 + rng.randrange(0, 10**9)
    size = 0
    while size < target_bytes:
        ts += rng.randrange(1, 2000)
        status = rng.choice([200] * 90 + [400, 404, 429, 500])
        rec = {
            "ts": ts,
            "level": "info" if status == 200 else "error",
            "service": rng.choice(services),
            "route": rng.choice(routes),
            "status": status,
            "latency_ms": round(rng.expovariate(1 / 120.0), 1),
            "user_id": rng.choice(users),
            "request_id": gen_uuid(rng),
            "msg": f"request completed in {rng.randrange(1,900)}ms"
            if status == 200
            else f"request failed with {status}",
        }
        line = dump(rec) + "\n"
        f.write(line)
        size += len(line.encode("utf-8"))


CORPUS = [
    ("agent_kucuk.jsonl", gen_agent, 256_000, 101),
    ("agent_orta.jsonl", gen_agent, 2_000_000, 102),
    ("agent_buyuk.jsonl", gen_agent, 16_000_000, 103),
    ("apilog_orta.jsonl", gen_apilog, 2_000_000, 201),
    ("apilog_buyuk.jsonl", gen_apilog, 16_000_000, 202),
]


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "corpus")
    os.makedirs(outdir, exist_ok=True)
    sums = []
    for name, gen, target, seed in CORPUS:
        path = os.path.join(outdir, name)
        rng = random.Random(seed)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            gen(rng, target, f)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        sz = os.path.getsize(path)
        sums.append(f"{h}  {name}")
        print(f"{name:20s} {sz:>10d} B  sha256={h[:16]}...")
    with open(os.path.join(outdir, "SHA256SUMS"), "w", newline="\n") as f:
        f.write("\n".join(sums) + "\n")
    print("corpus v1 hazir.")


if __name__ == "__main__":
    main()
