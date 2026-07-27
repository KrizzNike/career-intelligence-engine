from src.ml.matching_engine import summarize
import argparse, json, sys
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", default="hybrid")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--sample", action="store_true")
    args = ap.parse_args()
    cids, jids = None, None
    if args.sample:
        cids = list(range(1, 6)); jids = list(range(1, 11))
    s = summarize(method=args.method, cids=cids, jids=jids, limit=args.limit)
    print(json.dumps(s, indent=2))
