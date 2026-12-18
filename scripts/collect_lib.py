"""Shared collection helpers for Phase 3-5.

Design rules enforced here (AGENTS.md Data Management Rules):
  * every fetch records the real HTTP status and the real retrieval date
  * zero-record responses are returned as data, never as errors
  * 401/403/404 are never retried; they become BLOCKED
  * responses are cached on disk so Phase 7+ analysis runs offline
"""
import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache"
CACHE.mkdir(parents=True, exist_ok=True)

TIMEOUT = 30
MAX_RETRIES = 3
NO_RETRY = {401, 403, 404}
RETRY_ON = {429, 500, 502, 503, 504}
UA = "DataMiningCourseProject/0.1 (academic coursework; non-commercial)"
TODAY = date.today().isoformat()

# --- Scope constants (declared, not discovered) ------------------------------
COMPOUND = "methylphenidate"
CID = 4158
MESH_ID = "D008774"
SEED_TARGETS = ["SLC6A3", "SLC6A2", "SLC6A4"]
ENSEMBL_SEEDS = {
    "SLC6A3": "ENSG00000142319",
    "SLC6A2": "ENSG00000103546",
    "SLC6A4": "ENSG00000108576",
}
ADHD_EFO = "EFO_0003888"
MAX_RECORDS_PER_QUERY = 500

PROVENANCE = ["db_name", "record_id", "source_url", "retrieved"]

_log = []


def utf8_stdout():
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  line_buffering=True)


def fetch(url, data=None, ctype=None, label="", use_cache=True):
    """Return (status, text, outcome). Never raises for HTTP errors."""
    key = hashlib.sha256((url + (data.decode() if data else "")).encode()).hexdigest()[:24]
    cf = CACHE / f"{key}.json"
    if use_cache and cf.exists():
        blob = json.loads(cf.read_text(encoding="utf-8"))
        _log.append(dict(label=label, url=url, status=blob["status"],
                         outcome="CACHE_HIT", retrieved=blob["retrieved"]))
        return blob["status"], blob["text"], "OK"

    delay = 2
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, data=data)
            req.add_header("User-Agent", UA)
            req.add_header("Accept", "application/json")
            if ctype:
                req.add_header("Content-Type", ctype)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                text = r.read().decode("utf-8", "replace")
                status = r.status
            cf.write_text(json.dumps(dict(status=status, text=text,
                                          retrieved=TODAY, url=url)),
                          encoding="utf-8")
            _log.append(dict(label=label, url=url, status=status,
                             outcome="OK", retrieved=TODAY))
            return status, text, "OK"
        except urllib.error.HTTPError as e:
            if e.code in NO_RETRY or attempt == MAX_RETRIES or e.code not in RETRY_ON:
                _log.append(dict(label=label, url=url, status=e.code,
                                 outcome="BLOCKED", retrieved=TODAY))
                return e.code, "", "BLOCKED"
            time.sleep(delay); delay *= 2
        except Exception as e:
            if attempt == MAX_RETRIES:
                _log.append(dict(label=label, url=url, status="",
                                 outcome="TRANSPORT_ERROR", retrieved=TODAY))
                return None, f"{type(e).__name__}: {e}", "TRANSPORT_ERROR"
            time.sleep(delay); delay *= 2
    return None, "", "TRANSPORT_ERROR"


def fetch_json(url, data=None, ctype=None, label=""):
    status, text, outcome = fetch(url, data, ctype, label)
    if outcome != "OK":
        return None, outcome
    try:
        return json.loads(text), "OK"
    except json.JSONDecodeError:
        return None, "OK_UNEXPECTED_SHAPE"


def graphql(endpoint, query, variables=None, label=""):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode()
    return fetch_json(endpoint, payload, "application/json", label)


def eutils(db, action="esearch", **params):
    base = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{action}.fcgi"
    params.setdefault("db", db)
    params.setdefault("retmode", "json")
    return base + "?" + urllib.parse.urlencode(params)


def write_csv(path: Path, rows, columns):
    """Write rows with a fixed column order; fail loudly on schema drift."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(columns)
        for r in rows:
            extra = set(r) - set(columns)
            assert not extra, f"{path.name}: unexpected columns {extra}"
            w.writerow([r.get(c, "") for c in columns])
    print(f"  -> {path.relative_to(ROOT)}  rows={len(rows)}")
    return len(rows)


def save_raw(subdir: str, name: str, text: str):
    p = ROOT / "data" / "raw" / subdir / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def dump_log(name="collection_log.csv"):
    p = ROOT / "data" / "raw" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label", "url", "status", "outcome", "retrieved"])
        if new:
            w.writeheader()
        w.writerows(_log)
    print(f"  -> data/raw/{name}  (+{len(_log)} requests)")


RS = re.compile(r"^rs\d+$")
UNIPROT = re.compile(r"^[A-NR-Z][0-9][A-Z0-9]{3}[0-9]$|^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-Z0-9]{10}$")
ENSG = re.compile(r"^ENSG\d{11}$")
