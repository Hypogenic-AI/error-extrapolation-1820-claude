"""
Run-to-run determinism check: call the same model on the SAME document K times
(temperature 0) and measure spread of key metrics. Bounds how much of our replicate
variance is API nondeterminism vs document-to-document variation.
"""
import asyncio, json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from synth import generate_document, build_messages
from scorer import score_response
from harness import _client, call_model, MODELS

async def main():
    model_name = sys.argv[1] if len(sys.argv) > 1 else "gpt-4.1-mini"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 640
    K = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    cfg = MODELS[model_name]
    client = _client(cfg["route"])
    doc, gt = generate_document(n, seed=999)
    msgs = build_messages(doc)
    async def one():
        text, _, err = await call_model(client, cfg["model"], msgs)
        return score_response(text or "", gt)
    res = await asyncio.gather(*[one() for _ in range(K)])
    keys = ["sum_relerr", "count_returned_exact", "top_exact", "flag_recall", "regions_recall"]
    out = {"model": model_name, "n": n, "K": K}
    for k in keys:
        vals = [r[k] for r in res if r.get(k) is not None]
        if vals:
            out[k] = {"mean": float(np.mean(vals)), "std": float(np.std(vals)),
                      "min": float(np.min(vals)), "max": float(np.max(vals))}
    print(json.dumps(out, indent=2))
    os.makedirs("results", exist_ok=True)
    with open("results/variance_check.json", "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
