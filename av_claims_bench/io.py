"""Loading the bundled data and reading or writing JSONL."""
import csv
import json
import os

from .schema import FIELDS

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
CLAIMS_PATH = os.path.join(DATA_DIR, "claims.csv")
RESERVE_PATH = os.path.join(DATA_DIR, "reserve_claims.csv")
DROPPED_PATH = os.path.join(DATA_DIR, "dropped_candidates.csv")
PROMPT_PATH = os.path.join(HERE, "prompts", "v1.txt")


class InputError(ValueError):
    """Raised for malformed input files."""


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise InputError("%s is empty" % path)
        return [dict(r) for r in reader]


def load_claims(path=None):
    return read_csv(path or CLAIMS_PATH)


def write_csv(path, rows, fields=FIELDS):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError as e:
                raise InputError("%s line %d: not valid JSON (%s)" % (path, n, e))
            if not isinstance(obj, dict):
                raise InputError("%s line %d: expected a JSON object" % (path, n))
            out.append(obj)
    return out


def write_jsonl(path, objs):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for o in objs:
            f.write(json.dumps(o, ensure_ascii=False, sort_keys=True) + "\n")


def load_prompt():
    with open(PROMPT_PATH, encoding="utf-8") as f:
        return f.read()
