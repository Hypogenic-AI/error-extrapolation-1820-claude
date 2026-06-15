"""
Programmatic scorer: compares a model's JSON summary against exact ground truth and
produces per-error-type metrics. All comparisons are exact / set-based -- no auto-rater.
"""
from __future__ import annotations
import json
import re
from dataclasses import asdict
from typing import Any
from synth import GroundTruth


def extract_json(text: str) -> dict | None:
    """Robustly pull a JSON object out of a model response (handles fences / prefixes)."""
    if text is None:
        return None
    t = text.strip()
    # strip markdown fences
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\n?", "", t)
        t = re.sub(r"\n?```$", "", t).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    # find the outermost {...}
    start = t.find("{")
    end = t.rfind("}")
    if start != -1 and end != -1 and end > start:
        frag = t[start:end + 1]
        try:
            return json.loads(frag)
        except Exception:
            return None
    return None


def _norm_name(s: Any) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower()).strip('"').strip()


def _as_int(x: Any) -> int | None:
    try:
        if isinstance(x, bool):
            return None
        if isinstance(x, (int,)):
            return int(x)
        if isinstance(x, float):
            return int(round(x))
        # string like "1,234" or "1039"
        s = re.sub(r"[,\s]", "", str(x))
        m = re.search(r"-?\d+", s)
        return int(m.group()) if m else None
    except Exception:
        return None


def _as_int_list(x: Any) -> list[int]:
    out = []
    if isinstance(x, (list, tuple)):
        for e in x:
            v = _as_int(e)
            if v is not None:
                out.append(v)
    return out


def _as_str_set(x: Any) -> set[str]:
    out = set()
    if isinstance(x, (list, tuple)):
        for e in x:
            out.add(_norm_name(e))
    elif isinstance(x, str):
        for e in re.split(r"[;,]", x):
            if e.strip():
                out.add(_norm_name(e))
    return {e for e in out if e}


def score_response(raw_text: str, gt: GroundTruth) -> dict[str, Any]:
    """
    Return a flat dict of per-error-type metrics for one (document, model) response.
    `parse_ok` = 1 if JSON parsed. If parse fails, all task metrics are marked errored.
    """
    obj = extract_json(raw_text)
    m: dict[str, Any] = {}
    m["parse_ok"] = 1 if obj is not None else 0
    if obj is None:
        obj = {}

    # ---- counting: total_orders ----
    pred = _as_int(obj.get("total_orders"))
    true = gt.total_orders
    m["count_total_pred"] = pred
    m["count_total_exact"] = int(pred == true) if pred is not None else 0
    m["count_total_relerr"] = abs(pred - true) / true if (pred is not None and true) else (None if pred is None else 0.0)

    # ---- filtered counting: count_returned ----
    pred = _as_int(obj.get("count_returned"))
    true = gt.count_returned
    m["count_returned_pred"] = pred
    m["count_returned_exact"] = int(pred == true) if pred is not None else 0
    m["count_returned_relerr"] = (abs(pred - true) / true) if (pred is not None and true) else (None if pred is None else 0.0)

    # ---- aggregation / sum: total_quantity ----
    pred = _as_int(obj.get("total_quantity"))
    true = gt.total_quantity
    m["sum_pred"] = pred
    m["sum_exact"] = int(pred == true) if pred is not None else 0
    m["sum_relerr"] = abs(pred - true) / true if (pred is not None and true) else None

    # ---- extremum / single needle: top_customer_by_quantity ----
    pred = obj.get("top_customer_by_quantity")
    m["top_pred"] = pred
    m["top_exact"] = int(_norm_name(pred) == _norm_name(gt.top_customer_by_quantity)) if pred is not None else 0
    m["top_position"] = gt.top_needle_position

    # ---- multi-needle retrieval: flagged_order_ids (recall, precision, fabrication) ----
    pred_ids = set(_as_int_list(obj.get("flagged_order_ids")))
    true_ids = set(gt.flagged_order_ids)
    tp = len(pred_ids & true_ids)
    m["flag_recall"] = tp / len(true_ids) if true_ids else None
    m["flag_precision"] = tp / len(pred_ids) if pred_ids else (1.0 if not true_ids else 0.0)
    m["flag_fabrication"] = (len(pred_ids - true_ids) / len(pred_ids)) if pred_ids else 0.0
    m["flag_n_true"] = len(true_ids)
    m["flag_n_pred"] = len(pred_ids)
    # per-needle hit info for positional analysis (list of (position, hit))
    id_to_pos = {oid: pos for oid, pos in zip(gt.flagged_order_ids, gt.flagged_positions)}
    m["flag_hits_by_pos"] = [(id_to_pos[oid], int(oid in pred_ids)) for oid in gt.flagged_order_ids]

    # ---- bounded-set recall: distinct_regions (control: expect stable) ----
    pred_r = _as_str_set(obj.get("distinct_regions"))
    true_r = {_norm_name(x) for x in gt.distinct_regions}
    tpr = len(pred_r & true_r)
    m["regions_recall"] = tpr / len(true_r) if true_r else None
    m["regions_precision"] = tpr / len(pred_r) if pred_r else 0.0
    m["regions_exact_set"] = int(pred_r == true_r)

    # ---- empty-set fabrication: count_cancelled (true == 0) ----
    pred = _as_int(obj.get("count_cancelled"))
    m["cancelled_pred"] = pred
    # fabrication = predicted a nonzero count when truth is 0 (or unparseable -> not counted as fabrication)
    m["cancelled_fabrication"] = int(pred is not None and pred != 0)

    return m


# Mapping from error-type label -> (metric key, "higher_is_error"?) used in analysis.
# We convert everything to an ERROR magnitude in [0,1]-ish for uniform trend analysis.
ERROR_METRICS = {
    "count_total":      ("count_total_relerr",   "relerr"),
    "count_returned":   ("count_returned_relerr","relerr"),
    "sum":              ("sum_relerr",           "relerr"),
    "extremum_needle":  ("top_exact",            "acc"),       # error = 1-acc
    "multineedle_omission": ("flag_recall",      "acc"),       # error = 1-recall
    "multineedle_fabrication": ("flag_fabrication","err"),     # already an error rate
    "bounded_recall":   ("regions_recall",       "acc"),       # error = 1-recall  [control]
    "emptyset_fabrication": ("cancelled_fabrication","err"),   # control
}


def to_error_value(metrics: dict, label: str) -> float | None:
    key, kind = ERROR_METRICS[label]
    v = metrics.get(key)
    if v is None:
        return None
    if kind == "acc":
        return 1.0 - float(v)
    return float(v)
