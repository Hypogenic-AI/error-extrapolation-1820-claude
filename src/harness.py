"""
Async experiment harness.

Generates synthetic documents across a length sweep, calls real LLMs (OpenAI direct +
OpenRouter), scores responses programmatically, and checkpoints every result to a JSONL
file (resumable). Concurrency is bounded by a semaphore; calls use exponential backoff.
"""
from __future__ import annotations
import argparse
import asyncio
import json
import os
import time
from dataclasses import asdict

import tiktoken
from openai import AsyncOpenAI

from synth import generate_document, build_messages
from scorer import score_response

# ---------------- model registry ----------------
# route: "openai" (direct) or "openrouter"
MODELS = {
    "gpt-4.1-mini":      {"route": "openai",     "model": "gpt-4.1-mini"},
    "gpt-4.1":           {"route": "openai",     "model": "gpt-4.1"},
    "gemini-2.5-flash":  {"route": "openrouter", "model": "google/gemini-2.5-flash"},
    "claude-sonnet-4.5": {"route": "openrouter", "model": "anthropic/claude-sonnet-4.5"},
}

_ENC = tiktoken.get_encoding("cl100k_base")


def _client(route: str) -> AsyncOpenAI:
    if route == "openai":
        return AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
    key = os.environ.get("OPENROUTER_KEY") or os.environ.get("OPENROUTER_API_KEY")
    return AsyncOpenAI(api_key=key, base_url="https://openrouter.ai/api/v1")


async def call_model(client: AsyncOpenAI, model_id: str, messages, max_retries=5):
    """Call chat.completions with exponential backoff. Returns (text, usage, err)."""
    delay = 2.0
    last_err = None
    for attempt in range(max_retries):
        try:
            resp = await client.chat.completions.create(
                model=model_id,
                messages=messages,
                temperature=0,
                max_tokens=1500,
            )
            text = resp.choices[0].message.content
            usage = getattr(resp, "usage", None)
            usage_d = {}
            if usage is not None:
                usage_d = {"prompt_tokens": getattr(usage, "prompt_tokens", None),
                           "completion_tokens": getattr(usage, "completion_tokens", None)}
            if text is None or text.strip() == "":
                raise ValueError("empty response")
            return text, usage_d, None
        except Exception as e:
            last_err = f"{type(e).__name__}: {str(e)[:200]}"
            if attempt < max_retries - 1:
                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)
    return None, {}, last_err


def load_done(path: str) -> set:
    """Return set of (model, n_records, seed) already completed in the JSONL checkpoint."""
    done = set()
    if not os.path.exists(path):
        return done
    with open(path) as f:
        for line in f:
            try:
                r = json.loads(line)
                done.add((r["model"], r["n_records"], r["seed"]))
            except Exception:
                continue
    return done


async def run_cell(sem, clients, model_name, n_records, seed, out_path, lock):
    """Run one (model, length, seed) cell: generate doc, call model, score, append JSONL."""
    cfg = MODELS[model_name]
    doc, gt = generate_document(n_records, seed)
    messages = build_messages(doc)
    input_tokens_est = len(_ENC.encode(messages[0]["content"] + messages[1]["content"]))

    async with sem:
        t0 = time.time()
        text, usage, err = await call_model(clients[cfg["route"]], cfg["model"], messages)
        dt = time.time() - t0

    metrics = score_response(text or "", gt)
    rec = {
        "model": model_name,
        "n_records": n_records,
        "seed": seed,
        "input_tokens_est": input_tokens_est,
        "usage": usage,
        "latency_s": round(dt, 2),
        "api_error": err,
        "raw_response": text,
        "ground_truth": asdict(gt),
        "metrics": metrics,
    }
    async with lock:
        with open(out_path, "a") as f:
            f.write(json.dumps(rec) + "\n")
    status = "OK" if err is None else f"ERR({err[:40]})"
    pk = "P" if metrics.get("parse_ok") else "x"
    print(f"  [{model_name:18s}] n={n_records:5d} seed={seed:3d} {status:6s} parse={pk} "
          f"tok~{input_tokens_est:6d} {dt:5.1f}s", flush=True)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--lengths", nargs="+", type=int, required=True)
    ap.add_argument("--reps", type=int, default=24)
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=12)
    args = ap.parse_args()

    clients = {"openai": _client("openai"), "openrouter": _client("openrouter")}
    sem = asyncio.Semaphore(args.concurrency)
    lock = asyncio.Lock()

    done = load_done(args.out)
    print(f"Resuming: {len(done)} cells already done in {args.out}")

    tasks = []
    for model_name in args.models:
        for n in args.lengths:
            for r in range(args.reps):
                seed = args.seed_offset + r
                if (model_name, n, seed) in done:
                    continue
                tasks.append(run_cell(sem, clients, model_name, n, seed, args.out, lock))

    print(f"Launching {len(tasks)} new cells (concurrency={args.concurrency}) ...")
    t0 = time.time()
    await asyncio.gather(*tasks)
    print(f"Done {len(tasks)} cells in {time.time()-t0:.1f}s -> {args.out}")


if __name__ == "__main__":
    asyncio.run(main())
