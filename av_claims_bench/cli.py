"""Command line: python3 -m av_claims_bench <command>."""
import argparse
import json
import sys

from . import AUTHOR, LICENSE_STATUS, __version__
from . import baseline as bl
from . import export as ex
from . import score as sc
from . import stats as st
from .io import InputError, load_claims, read_jsonl, write_jsonl
from .schema import validate_rows


def _load(args):
    try:
        return load_claims(args.data)
    except (OSError, InputError) as e:
        raise SystemExit("error: cannot read claims: %s" % e)


def cmd_validate(args):
    rows = _load(args)
    problems = validate_rows(rows)
    if problems:
        for p in problems:
            print(p)
        print("INVALID: %d problem(s) in %d claims" % (len(problems), len(rows)))
        return 1
    print("OK: %d claims valid" % len(rows))
    return 0


def cmd_stats(args):
    s = st.stats(_load(args))
    print(json.dumps(s, indent=2) if args.json else st.render(s))
    return 0


def cmd_score(args):
    rows = _load(args)
    try:
        preds = read_jsonl(args.predictions)
        res = sc.score(rows, preds)
    except (OSError, InputError, sc.PredictionError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2) if args.json else sc.render(res))
    return 0


def cmd_baseline(args):
    rows = _load(args)
    names = bl.NAMES if args.name == "all" else (args.name,)
    table = {}
    for name in names:
        preds = bl.run(name, rows)
        if args.out and len(names) == 1:
            write_jsonl(args.out, preds)
        r = sc.score(rows, preds)
        table[name] = {"accuracy": r["accuracy"], "macro_f1": r["macro_f1"],
                       "false_support_rate": r["false_support_rate"]}
    if args.json:
        print(json.dumps(table, indent=2))
    else:
        print("%-22s %9s %9s %14s" % ("baseline", "accuracy", "macro-F1", "false-support"))
        for name, r in table.items():
            print("%-22s %8.1f%% %9.3f %13.1f%%" % (name, 100 * r["accuracy"], r["macro_f1"],
                                                     100 * r["false_support_rate"]))
    return 0


def cmd_export(args):
    rows = _load(args)
    items, gold = ex.export(rows, args.out, mode=args.mode, with_prompt=args.with_prompt)
    print("wrote %s and %s (%d claims)" % (items, gold, len(rows)))
    return 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="python3 -m av_claims_bench",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="av-claims-bench %s: primary-source audiovisual-law and film-funding claims.\n%s\n%s."
        % (__version__, AUTHOR, LICENSE_STATUS))
    p.add_argument("--version", action="version", version="av-claims-bench " + __version__)
    sub = p.add_subparsers(dest="command")
    sub.required = True

    def common(sp):
        sp.add_argument("--data", help="claims CSV (default: the bundled data/claims.csv)")
        return sp

    common(sub.add_parser("validate", help="check the claims file against the schema rules")).set_defaults(func=cmd_validate)
    s = common(sub.add_parser("stats", help="counts by verdict, trap type, jurisdiction and source"))
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_stats)
    s = common(sub.add_parser("score", help="score a predictions JSONL file"))
    s.add_argument("predictions", help='JSONL, one {"claim_id", "verdict", "stage"} object per line')
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_score)
    s = common(sub.add_parser("baseline", help="run the deterministic baselines"))
    s.add_argument("--name", default="all", choices=("all",) + bl.NAMES)
    s.add_argument("--out", help="write the baseline predictions (single --name only)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_baseline)
    s = common(sub.add_parser("export-jsonl", help="write items (no gold) and gold labels as JSONL"))
    s.add_argument("--out", required=True, help="output directory")
    s.add_argument("--mode", default="open", choices=ex.MODES,
                   help="open: claim plus the record passage; closed: claim only")
    s.add_argument("--with-prompt", action="store_true", help="add the filled v1 prompt to each item")
    s.set_defaults(func=cmd_export)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "baseline" and args.out and args.name == "all":
        print("error: --out needs a single --name", file=sys.stderr)
        return 2
    return args.func(args)
