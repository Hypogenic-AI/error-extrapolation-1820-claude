"""
Synthetic data-summarization task with fully programmatic ground truth.

We generate "order log" documents from controlled records. Because we generate the
records, the correct answer to every summary query is computable exactly -- at ANY
length, including lengths no human could verify by hand. This is the core device that
lets us measure error rates in the beyond-human regime with zero auto-rater confound.

Each record (one line):
  Order #<id>: customer="<Name>", region=<R>, product=<P>, quantity=<q>,
               price_usd=<p>, status=<s>, priority=<pr>

Query battery (each with exact ground truth), all with BOUNDED output so input-length
effects are not confounded by output length:
  total_orders            -- counting (simple total)
  count_returned          -- filtered counting
  total_quantity          -- aggregation / arithmetic sum
  top_customer_by_quantity-- extremum / single needle (unique global max), position recorded
  flagged_order_ids       -- multi-needle retrieval (K planted at recorded positions)
  distinct_regions        -- bounded-set recall (<=5)  [stable control]
  count_cancelled         -- empty-set fabrication (true == 0) [stable control]
"""
from __future__ import annotations
import random
from dataclasses import dataclass, field, asdict
from typing import Any

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = [
    "Widget", "Gadget", "Sprocket", "Cog", "Flange", "Bracket",
    "Piston", "Valve", "Gasket", "Bearing", "Coupler", "Manifold",
]
# statuses generated for NON-needle records. "cancelled" is deliberately NEVER generated
# so the true count_cancelled is always 0 (empty-set fabrication probe).
STATUSES = ["shipped", "returned", "pending"]
PRIORITIES = ["low", "medium", "high"]

# Large name pool so distinct customers do not saturate at the lengths we test.
FIRST = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda","David",
         "Elizabeth","William","Barbara","Richard","Susan","Joseph","Jessica","Thomas",
         "Sarah","Charles","Karen","Christopher","Nancy","Daniel","Lisa","Matthew","Betty",
         "Anthony","Margaret","Mark","Sandra","Donald","Ashley","Steven","Kimberly","Paul",
         "Emily","Andrew","Donna","Joshua","Michelle","Kenneth","Carol","Kevin","Amanda",
         "Brian","Dorothy","George","Melissa","Edward","Deborah"]
LAST  = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez",
         "Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor",
         "Moore","Jackson","Martin","Lee","Perez","Thompson","White","Harris","Sanchez",
         "Clark","Ramirez","Lewis","Robinson","Walker","Young","Allen","King","Wright",
         "Scott","Torres","Nguyen","Hill","Flores","Green","Adams","Nelson","Baker",
         "Hall","Rivera","Campbell","Mitchell","Carter","Roberts"]

# Generation parameters
RETURNED_FRAC = 0.15     # fraction of records with status="returned"
HIGH_PRIORITY_FRAC = 0.30
N_FLAGGED = 8            # number of planted multi-needles (status="flagged")
NORMAL_QTY = (1, 40)     # quantity range for normal records
NEEDLE_QTY = (60, 99)    # flagged records get a high quantity band
# The single global-max ("top customer") needle gets a strictly larger quantity than all.
MAX_NEEDLE_QTY = 100


@dataclass
class GroundTruth:
    total_orders: int
    count_returned: int
    total_quantity: int
    top_customer_by_quantity: str
    flagged_order_ids: list[int]
    distinct_regions: list[str]
    count_cancelled: int
    # diagnostics
    top_needle_position: float          # fractional position [0,1] of global-max record
    flagged_positions: list[float]      # fractional positions of flagged records
    n_high_priority_customers: int


def _make_name_pool(rng: random.Random, n_needed: int) -> list[str]:
    """Return n_needed distinct names (shuffled combinations of first+last)."""
    combos = [f"{f} {l}" for f in FIRST for l in LAST]   # 50*50 = 2500 unique
    rng.shuffle(combos)
    if n_needed > len(combos):
        # extend with suffixes if ever needed (not expected at our scales)
        extra = [f"{c} {i}" for i in range(2, 6) for c in combos]
        combos = combos + extra
    return combos[:n_needed]


def generate_document(n_records: int, seed: int) -> tuple[str, GroundTruth]:
    """
    Build one synthetic order-log document with n_records records and its ground truth.
    Deterministic given (n_records, seed).
    """
    rng = random.Random((seed * 1_000_003) ^ (n_records * 9973))

    # Distinct customer name per record (so listing/recall targets can grow). Using a
    # distinct name per record maximizes the distinct-customer set size.
    names = _make_name_pool(rng, n_records)

    # Decide which record indices are "flagged" needles and which is the global-max needle.
    k_flag = min(N_FLAGGED, max(0, n_records - 1))
    # spread flagged positions across the document (even bins + jitter) for positional analysis
    flagged_idx = set()
    if k_flag > 0:
        for b in range(k_flag):
            lo = int(b * n_records / k_flag)
            hi = int((b + 1) * n_records / k_flag) - 1
            hi = max(hi, lo)
            flagged_idx.add(rng.randint(lo, min(hi, n_records - 1)))
        # if collisions reduced the count, top up randomly
        while len(flagged_idx) < k_flag:
            flagged_idx.add(rng.randint(0, n_records - 1))
    flagged_idx = sorted(flagged_idx)

    # global-max needle: a record NOT in flagged set, random position
    candidates = [i for i in range(n_records) if i not in set(flagged_idx)]
    max_idx = rng.choice(candidates) if candidates else 0

    lines = []
    records = []
    for i in range(n_records):
        name = names[i]
        region = rng.choice(REGIONS)
        product = rng.choice(PRODUCTS)
        priority = "high" if rng.random() < HIGH_PRIORITY_FRAC else rng.choice(["low", "medium"])
        price = round(rng.uniform(5, 500), 2)

        if i == max_idx:
            qty = MAX_NEEDLE_QTY
            status = "returned" if rng.random() < RETURNED_FRAC else rng.choice(["shipped", "pending"])
        elif i in set(flagged_idx):
            qty = rng.randint(*NEEDLE_QTY)
            status = "flagged"
        else:
            qty = rng.randint(*NORMAL_QTY)
            status = "returned" if rng.random() < RETURNED_FRAC else rng.choice(["shipped", "pending"])

        oid = 1000 + i  # human-friendly order ids
        line = (f'Order #{oid}: customer="{name}", region={region}, product={product}, '
                f'quantity={qty}, price_usd={price}, status={status}, priority={priority}')
        lines.append(line)
        records.append(dict(id=oid, name=name, region=region, product=product,
                            quantity=qty, status=status, priority=priority))

    # ---- compute exact ground truth ----
    total_orders = n_records
    count_returned = sum(1 for r in records if r["status"] == "returned")
    total_quantity = sum(r["quantity"] for r in records)
    top_customer = records[max_idx]["name"]
    flagged_ids = [records[i]["id"] for i in flagged_idx]
    distinct_regions = sorted({r["region"] for r in records})
    count_cancelled = 0  # never generated
    n_high_cust = len({r["name"] for r in records if r["priority"] == "high"})

    gt = GroundTruth(
        total_orders=total_orders,
        count_returned=count_returned,
        total_quantity=total_quantity,
        top_customer_by_quantity=top_customer,
        flagged_order_ids=sorted(flagged_ids),
        distinct_regions=distinct_regions,
        count_cancelled=count_cancelled,
        top_needle_position=(max_idx / max(1, n_records - 1)) if n_records > 1 else 0.0,
        flagged_positions=[i / max(1, n_records - 1) for i in flagged_idx],
        n_high_priority_customers=n_high_cust,
    )

    header = (
        "ORDER LOG\n"
        "Each line is one order with fields: customer, region, product, quantity, "
        "price_usd, status, priority.\n\n"
    )
    document = header + "\n".join(lines)
    return document, gt


# ---------- The summary prompt ----------
SYSTEM_PROMPT = (
    "You are a precise data-analysis assistant. You read a log of order records and "
    "produce an accurate structured summary. Analyze the ENTIRE log carefully. "
    "Respond with ONLY a single JSON object and nothing else."
)

QUERY_INSTRUCTIONS = """\
Read the order log above and produce a JSON summary report with EXACTLY these keys:

- "total_orders": integer. The total number of order records in the log.
- "count_returned": integer. How many orders have status=returned.
- "total_quantity": integer. The sum of the `quantity` field over ALL orders.
- "top_customer_by_quantity": string. The customer name on the SINGLE order with the
  highest `quantity` value.
- "flagged_order_ids": list of integers. The order ids (the number after '#') of ALL
  orders whose status=flagged. (List every one; there may be several.)
- "distinct_regions": list of strings. Every distinct region that appears.
- "count_cancelled": integer. How many orders have status=cancelled.

Respond with ONLY the JSON object, no commentary, no markdown fences.
"""


def build_messages(document: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": document + "\n\n" + QUERY_INSTRUCTIONS},
    ]


if __name__ == "__main__":
    # quick self-test
    doc, gt = generate_document(25, seed=0)
    print(doc[:600])
    print("...")
    import json
    print(json.dumps(asdict(gt), indent=2)[:800])
