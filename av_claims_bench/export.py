"""Export items (without gold labels) and gold labels as JSONL."""
import os

from .io import load_prompt, write_jsonl
from .schema import STAGES

MODES = ("open", "closed")


def item(row, mode="open", prompt=None):
    obj = {"claim_id": row["claim_id"], "jurisdiction": row["jurisdiction"],
           "claim_text": row["claim_text"], "mode": mode, "prompt_version": "v1"}
    if mode == "open":
        obj["source_title"] = row["source_title"]
        obj["source_url"] = row["source_url"]
        obj["source_passage"] = row["source_passage"]
        obj["source_language"] = row["source_language"]
    if prompt is not None:
        obj["prompt"] = render_prompt(obj, prompt)
    return obj


def render_prompt(obj, template):
    if obj["mode"] == "open":
        evidence = "Record: %s (%s)\nPassage or recorded field: %s\n" % (
            obj["source_title"], obj["source_url"], obj["source_passage"])
    else:
        evidence = "No record is given; answer from what you know.\n"
    return template.format(stages=", ".join(STAGES), claim_id=obj["claim_id"],
                           jurisdiction=obj["jurisdiction"], claim_text=obj["claim_text"],
                           evidence=evidence)


def gold(row):
    return {"claim_id": row["claim_id"], "verdict": row["gold_verdict"], "stage": row["gold_stage"],
            "trap_type": row["trap_type"], "gold_answer": row["gold_answer"]}


def export(rows, out_dir, mode="open", with_prompt=False):
    if mode not in MODES:
        raise ValueError("mode must be one of %s" % ", ".join(MODES))
    os.makedirs(out_dir, exist_ok=True)
    tmpl = load_prompt() if with_prompt else None
    items_path = os.path.join(out_dir, "items_%s.jsonl" % mode)
    gold_path = os.path.join(out_dir, "gold.jsonl")
    write_jsonl(items_path, [item(r, mode, tmpl) for r in rows])
    write_jsonl(gold_path, [gold(r) for r in rows])
    return items_path, gold_path
