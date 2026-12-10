"""rewards — era points, unit rate from measured payout, claim-deadline countdown,
claim-state filter (V2-1).

Unit rate derived from (measured payout AGLS / measured era-points) on our validator;
figures live in the internal audit ledger, not in this repo. Claim window = 84 eras
(era ~5.6h measured).

Claim-state source (order VIS-V0.2-2-V21-CLAIM-REGISTRY, measured 2026-12-09):
the five allow-listed RPC methods are used at exactly 8 production call sites
(health.py:13,15x2,18,21,26,54,58 + rewards.py:17) and cover only Session/Validators,
Staking/CurrentEra and Staking/ErasRewardPoints — none carries per-era claim state.
The measured Staking.Ledger blob (48 bytes, test_encoding vector) ends with an EMPTY
claimed-vec candidate while eras 103-105 payouts had already occurred, and the account
key shape is prefix + 96 hex (Blake2_128Concat). The ratified map rule is the
per-item binding table MAP_KEY_BINDINGS (vis/core/transport.py), which registers
only ("Staking", "ErasRewardPoints") with twox64Concat over a 4-byte key; an
unlisted map entry such as Staking/Ledger is DENIED rather than inheriting
another item's binding. So the chain exposes no trustworthy claim registry
through the current guard; the era list lives in the internal ledger
(docs/BASELINE.md). V2-1 therefore filters against a LOCAL claim ledger
(era -> claim-confirmed time). No RPC method and no READ_SCOPE entry was added or
widened for this transaction.
"""
import json
import os
import re

from .health import QUIPSTACY, _erp_for, FULL_ERA_POINTS
from ..core import transport as T
from ..core.encoding import era_from_raw, storage_key

UNIT_RATE = 0.064576  # AGLS per era-point (measured 12-09, pool-constant assumption flagged)
ERAS_RETAINED = 84
HOURS_PER_ERA = 5.6

# Local claim ledger location (order section 2): explicit arg > env var > relative
# default file name.  No hardcoded absolute path; the default name is registered in
# .gitignore so a live ledger can never be committed by accident.
CLAIM_LEDGER_ENV = "QUIP_CLAIM_LEDGER"
CLAIM_LEDGER_DEFAULT = "claim_ledger.json"


def claim_ledger_path(explicit=None):
    """Ledger path resolution order: explicit arg, QUIP_CLAIM_LEDGER env, default name."""
    return explicit or os.environ.get(CLAIM_LEDGER_ENV) or CLAIM_LEDGER_DEFAULT


# --- v0.2-2C ledger schema binding (defect B) ---------------------------------
# The repo contains NO ledger writer (measured at this commit: no claim_ledger*
# path is tracked or was ever added in git history; the ledger lives outside the
# repo per docs/BASELINE.md).  The only code-defined notations a ledger carries
# are the two the project's own fixtures record: ISO-8601 claim-confirmed times
# and opaque non-numeric tokens.  The value grammar is CLOSED to those two;
# every other notation — amounts, bare numbers, bools, date-only strings — is
# rejected.  Rejection is per-item AND downgrades the whole file to "corrupt":
# an unrecognized era must surface as UNKNOWN, never as claimed.
#
# Era keys: json.load() forces object keys to str, so "integer keys" can only
# ever arrive as DECIMAL NOTATION of an integer.  Policy (b): accept a key only
# when it is the canonical decimal form of its int value (str(int(k)) == k).
# Canonicality check narrows v0.2-2's `isdigit` acceptance (rejects leading
# zeros like "0105") and adds no shape the old loader did not already read as
# the same int — normalization opens no new acceptance path.
_ERA_KEY_CANONICAL = re.compile(r"(?:0|[1-9][0-9]*)\Z")
_VALUE_ISO_TIME = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})?\Z")
_VALUE_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\Z")

# Rejection reason categories (exposed, never silently absorbed):
#   "era_key"     — key is not the canonical decimal notation of an integer
#   "value_type"  — value is not a string (bool/int/float/null/list/dict)
#   "value_amount"— value is a number-shaped string (float() parses it) — the
#                   defect-B signature: amounts must never read as confirmations
#   "value_notation" — string outside the two closed claim-time grammars
#                      (blank, "12.5 AGLS", "2026-12-05" date-only, ...)


class LedgerRead(tuple):
    """Result of load_claim_ledger: THE SAME (status, claimed) 2-tuple contract
    v0.2-2 published — `status, claimed = load_claim_ledger(p)` binds unchanged
    for rewards.run and alert.claim_expiry — plus v0.2-2C rejection telemetry on
    .rejected.  Telemetry rides an attribute, not a third element, because the
    pinned v0.2-2 regressions unpack exactly two values and must stay green.

    .rejected = {"count": int,                 # rejected item count
                 "reasons": {category: int},   # per-category tallies
                 "items": ((era_key, category), ...)}  # which eras dropped
    items keep the RAW era-key string (traceability) and NEVER echo the rejected
    value itself — a poisoned amount stays out of every downstream artifact.
    """
    # no __slots__: nonempty slots are unsupported on variable-length built-in
    # subtypes (tuple) — TypeError at class creation.

    def __new__(cls, status, claimed, rejected=None):
        obj = tuple.__new__(cls, (status, claimed))
        obj.rejected = rejected if rejected is not None else \
            {"count": 0, "reasons": {}, "items": ()}
        return obj


def load_claim_ledger(path=None):
    """Read the local claim ledger.  NEVER raises (order sections 2 and 3).

    The file holds ONLY era keys and claim-confirmed times — no amounts, era
    values, accounts or addresses — and since v0.2-2C the loader ENFORCES that:
    schema-outside items are rejected individually (count + reason category on
    the result's .rejected telemetry) and ANY rejection downgrades the whole
    file to "corrupt".  Returns LedgerRead, which unpacks as (status, claimed):
      "ok"      valid non-empty JSON object, every entry in schema;
                claimed = frozenset of era ints
      "empty"   valid JSON object with zero entries — carries no knowledge
      "missing" file not present
      "corrupt" unreadable, not an object, or ANY entry outside the schema —
                the whole file is distrusted; .rejected enumerates which items
                and why (0 items = unreadable/not-an-object, pre-entry faults)

    "empty", "missing" and "corrupt" all degrade every era to UNKNOWN downstream:
    an unverifiable era is never counted as claimable (overstatement) and never
    silently zeroed (its estimate stays enumerated).
    """
    p = claim_ledger_path(path)
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return LedgerRead("missing", frozenset())
    except (OSError, ValueError, UnicodeDecodeError):
        # ValueError covers json.JSONDecodeError; OSError covers e.g. a directory
        # or unreadable file.  A broken ledger is an evidence state, not a crash.
        return LedgerRead("corrupt", frozenset())
    if not isinstance(data, dict):
        return LedgerRead("corrupt", frozenset())
    claimed = set()
    rejected_items = []
    for era_key, confirmed_at in data.items():
        key = era_key if isinstance(era_key, str) else repr(era_key)
        if not isinstance(era_key, str) or not _ERA_KEY_CANONICAL.match(era_key):
            rejected_items.append((key, "era_key"))
            continue
        if not isinstance(confirmed_at, str):
            rejected_items.append((key, "value_type"))
            continue
        try:
            float(confirmed_at)
        except ValueError:
            pass
        else:
            # number-shaped string: an amount or bare count, never a confirmation
            rejected_items.append((key, "value_amount"))
            continue
        if not (_VALUE_ISO_TIME.match(confirmed_at) or _VALUE_TOKEN.match(confirmed_at)):
            rejected_items.append((key, "value_notation"))
            continue
        claimed.add(int(era_key))
    if rejected_items:
        reasons = {}
        for _, category in rejected_items:
            reasons[category] = reasons.get(category, 0) + 1
        return LedgerRead("corrupt", frozenset(),
                          {"count": len(rejected_items), "reasons": reasons,
                           "items": tuple(rejected_items)})
    if not claimed:
        return LedgerRead("empty", frozenset())
    return LedgerRead("ok", frozenset(claimed))


# --- v0.2-3 UNIT_RATE drift instrumentation (order VIS-V0.2-3 section 1) ------
# MEASUREMENT ONLY.  The recompute opens no new chain path: it pairs era points that
# run() ALREADY fetches through the ratified (Staking,ErasRewardPoints) map entry
# with per-era paid AGLS from a LOCAL payout ledger — the same branch v0.2-2 took
# for claim state.  No RPC method and no READ_SCOPE entry is added or widened here,
# and no shell pattern is added.
#
# The prohibition is the point of this section: the recomputed rate is NEVER an
# input to an amount.  est_agls and claimable_now_agls_est keep multiplying by the
# configured UNIT_RATE, and test_unit_rate_drift.py pins that swapping the payout
# ledger's contents moves unit_rate_drift and nothing else.  Adopting a recomputed
# rate is an OWNER decision (section 1: "적용값을 바꾸는 것은 OWNER 결정"), not a
# code change this transaction may pre-empt.
PAYOUT_LEDGER_ENV = "QUIP_PAYOUT_LEDGER"
PAYOUT_LEDGER_DEFAULT = "payout_ledger.json"

# Closed amount grammar: canonical decimal, optional fraction, no sign.  Exponent
# forms ("1.9e3"), thousands separators, leading zeros and blank strings are
# rejected — a payout figure that cannot be read exactly is an evidence gap, never
# a 0 and never a guess.
_PAYOUT_CANONICAL_DECIMAL = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")


def payout_ledger_path(explicit=None):
    """Ledger path resolution order: explicit arg, QUIP_PAYOUT_LEDGER env, default name."""
    return explicit or os.environ.get(PAYOUT_LEDGER_ENV) or PAYOUT_LEDGER_DEFAULT


def load_payout_ledger(path=None):
    """Read the local payout ledger (era -> paid AGLS for OUR validator).  NEVER raises.

    Mirrors load_claim_ledger's distrust rules — closed grammar, per-item rejection,
    ANY rejection downgrades the whole file to "corrupt", and a rejected value is
    never echoed into telemetry (only the era key and the reason category ride on).

      {"status": "ok",      "payouts": {era: float}, "rejected": {...}}
      {"status": "empty",   "payouts": {},           "rejected": {...}}
      {"status": "missing", "payouts": {},           "rejected": {...}}
      {"status": "corrupt", "payouts": {},           "rejected": {...}}

    Statuses other than "ok" carry NO payouts: an unreadable payout record decides
    nothing, so the drift lands on UNKNOWN rather than on a fabricated rate.
    """
    p = payout_ledger_path(path)
    empty = {"status": "missing", "payouts": {},
             "rejected": {"count": 0, "reasons": {}, "items": ()}}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return empty
    except (OSError, ValueError, UnicodeDecodeError):
        return {"status": "corrupt", "payouts": {},
                "rejected": {"count": 0, "reasons": {}, "items": ()}}
    if not isinstance(data, dict):
        return {"status": "corrupt", "payouts": {},
                "rejected": {"count": 0, "reasons": {}, "items": ()}}

    def reject(items):
        reasons = {}
        for _, category in items:
            reasons[category] = reasons.get(category, 0) + 1
        return {"status": "corrupt", "payouts": {},
                "rejected": {"count": len(items), "reasons": reasons,
                             "items": tuple(items)}}

    payouts, rejected_items = {}, []
    for era_key, paid in data.items():
        key = era_key if isinstance(era_key, str) else repr(era_key)
        if not isinstance(era_key, str) or not _ERA_KEY_CANONICAL.match(era_key):
            rejected_items.append((key, "era_key"))
            continue
        # bool is an int subclass: it is a payout ledger's wrongest possible value.
        # bool first: it is an int subclass and the wrongest value a payout
        # ledger could carry.  Numbers are accepted only as int/float, strings
        # only in the closed canonical-decimal grammar, everything else denied.
        if isinstance(paid, bool) or not isinstance(paid, (int, float, str)) or paid is None:
            rejected_items.append((key, "value_type"))
            continue
        if isinstance(paid, str):
            if not _PAYOUT_CANONICAL_DECIMAL.match(paid):
                rejected_items.append((key, "value_notation"))
                continue
            paid = float(paid)
        elif paid != paid or paid in (float("inf"), float("-inf")):
            # json.load accepts NaN/Infinity literals; neither is a payout.
            rejected_items.append((key, "value_notation"))
            continue
        if paid < 0:
            rejected_items.append((key, "value_range"))
            continue
        payouts[int(era_key)] = float(paid)
    if rejected_items:
        return reject(rejected_items)
    if not payouts:
        return {"status": "empty", "payouts": {},
                "rejected": {"count": 0, "reasons": {}, "items": ()}}
    return {"status": "ok", "payouts": payouts,
            "rejected": {"count": 0, "reasons": {}, "items": ()}}


def measure_unit_rate_drift(eras, current_era, payout, config_rate=None):
    """Configured rate vs recomputed rate vs the difference, for settled eras only.

    "Settled" = era below current_era, not pruned/absent, with a non-zero ours point
    count — a live era's points are still moving, so its per-point value is not yet
    a fact.  The aggregate is points-weighted (total paid / total points), not a mean
    of per-era ratios, so a small era cannot dominate the drift figure.

    Every "could not compare" case is ENUMERATED with its reason and never written as
    0: points with no payout record, a payout record whose era has no points on chain,
    and a payout ledger that is missing/empty/corrupt all land on status "unknown"
    with recomputed_agls_per_pt = None.
    """
    if config_rate is None:
        config_rate = UNIT_RATE
    payouts = payout["payouts"] if payout["status"] == "ok" else {}

    settled = {}
    for e in eras:
        era = e.get("era")
        if era is None or era >= current_era or e.get("state", "ok") == "pruned/absent":
            continue
        pts = e.get("ours_pts", 0)
        if pts:
            settled[era] = pts

    compared, unmeasured = [], []
    for era in sorted(settled):
        paid = payouts.get(era)
        if paid is None:
            unmeasured.append({"era": era, "ours_pts": settled[era], "reason": "payout_absent"})
            continue
        rate = paid / settled[era]
        compared.append({"era": era, "ours_pts": settled[era], "payout_agls": paid,
                         "recomputed_agls_per_pt": round(rate, 9),
                         "delta_agls_per_pt": round(rate - config_rate, 9)})
    for era in sorted(payouts):
        if era not in settled:
            unmeasured.append({"era": era, "payout_agls": payouts[era],
                               "reason": "points_absent"})

    total_pts = sum(r["ours_pts"] for r in compared)
    total_paid = sum(r["payout_agls"] for r in compared)
    full = bool(compared) and len(compared) == len(settled) and total_pts > 0
    # A points-weighted aggregate over only SOME settled eras is not a rate that can
    # be compared against a constant that applies to every era.  Measured 2026-12-09:
    # feeding the published P0-F shape (a 3-era payout SUM recorded under era 103,
    # with 104/105 absent) produced recomputed 0.190429636 and delta_pct +194.89 % —
    # a fabricated drift presented as "measured".  The recomputed figure quoted
    # above is an illustrative fabricated-drift example from that repro, not an
    # operator settlement amount.  Partial coverage therefore lands on status
    # "partial" with NO aggregate; the per-era rows stay, because each one
    # is a faithful reading of what the ledger claims for that era.
    coverage = round(len(compared) / len(settled) * 100, 1) if settled else None
    measured = full
    recomputed = round(total_paid / total_pts, 9) if full else None

    if full:
        unknown_reason = None
    elif not compared:
        if payout["status"] != "ok":
            unknown_reason = f"payout_ledger_{payout['status']}"
        elif not settled:
            unknown_reason = "no_settled_era_with_points_in_window"
        else:
            unknown_reason = "no_payout_record_for_any_settled_era"
    else:
        unknown_reason = "partial_payout_coverage"

    return {
        "config_agls_per_pt": config_rate,
        "recomputed_agls_per_pt": recomputed,
        "delta_agls_per_pt": round(recomputed - config_rate, 9) if measured else None,
        "delta_pct": round((recomputed - config_rate) / config_rate * 100, 4) if measured else None,
        "eras_compared": compared,
        "eras_unmeasured": unmeasured,
        "settled_eras_with_points": len(settled),
        "coverage_pct": coverage,
        "payout_ledger": payout["status"],
        "payout_rejected_count": payout["rejected"]["count"],
        "payout_reject_reasons": payout["rejected"]["reasons"],
        "status": "measured" if measured else ("partial" if compared else "unknown"),
        "unknown_reason": unknown_reason,
        "applied_to_amounts": False,
        "note": ("measurement only: est_agls and claimable_now_agls_est still use the "
                 "configured UNIT_RATE; adopting a recomputed rate is an OWNER decision. "
                 "payout_agls values come from the operator's local ledger — keep them "
                 "out of any published artifact (the audit doc renders rates only)"),
    }


def classify_claim_state(era, ledger_status, claimed):
    """The single ledger verdict — (claim_state, claim_basis) for one era.

    Extracted verbatim from run()'s inline branch by VIS-V0.2-2B (defect A) so
    the alert expiry path calls this same code instead of a copy; semantics are
    unchanged (the 12 v0.2-2 regressions in test_rewards.py pin that).
    "ok" ledger decides claimed/unclaimed by membership.  Every other status
    (empty/missing/corrupt) decides NOTHING: the era stays UNKNOWN — never
    treated as claimed (no optimistic pass), never silently dropped.
    """
    if ledger_status == "ok":
        return ("claimed", "ledger") if era in claimed else ("unclaimed", "ledger")
    return "unknown", "unknown"


def run(host: str, lookback: int = 5, ledger_path: str = None,
        payout_ledger: str = None) -> dict:
    ce = T.rpc(host, "state_getStorage", [storage_key("Staking", "CurrentEra")])
    cur = era_from_raw(ce)
    ledger = load_claim_ledger(ledger_path)
    ledger_status, claimed = ledger
    out = {"current_era": cur, "unit_rate_agls_per_pt": UNIT_RATE,
           "claim_ledger": ledger_status,
           # v0.2-2C telemetry: moved out of LedgerRead.rejected verbatim — a
           # re-tally here would put the rejection truth in two places.  Read
           # before the result is unpacked: a tuple rebuild drops the attribute.
           "ledger_rejected_count": ledger.rejected["count"],
           "ledger_reject_reasons": ledger.rejected["reasons"],
           "eras": []}
    for era in range(max(0, cur - lookback), cur + 1):
        try:
            total, rows = _erp_for(host, era)
        except LookupError:
            out["eras"].append({"era": era, "state": "pruned/absent"})
            continue
        ours = [p for w, p in rows if w == QUIPSTACY]
        rank = (sorted(rows, key=lambda x: -x[1]).index((QUIPSTACY, ours[0])) + 1) if ours else None
        claim_state, claim_basis = classify_claim_state(era, ledger_status, claimed)
        out["eras"].append({
            "era": era,
            "network_total": total,
            "progress_pct": round(total / FULL_ERA_POINTS * 100, 1),
            "ours_pts": ours[0] if ours else 0,
            "rank": rank,
            "est_agls": round((ours[0] if ours else 0) * UNIT_RATE, 4),
            "claim_deadline_era": era + ERAS_RETAINED,
            "claim_days_left": round((era + ERAS_RETAINED - cur) * HOURS_PER_ERA / 24, 1) if era < cur else None,
            "claim_state": claim_state,
            "claim_basis": claim_basis,
        })
    payable = [e for e in out["eras"] if e.get("state", "ok") != "pruned/absent"
               and e.get("ours_pts", 0) > 0 and e["era"] < cur
               and e.get("claim_state") == "unclaimed"]
    out["claimable_now_agls_est"] = round(sum(e["est_agls"] for e in payable), 4)
    # UNKNOWN eras: enumerable candidates that the filter could not decide.  They are
    # listed apart from the claimable total — a separate column, never mixed with 0.
    unknown = [e for e in out["eras"] if e.get("claim_state") == "unknown"
               and e.get("state", "ok") != "pruned/absent"
               and e.get("ours_pts", 0) > 0 and e["era"] < cur]
    out["unknown_claim_eras"] = [{"era": e["era"], "est_agls": e["est_agls"]} for e in unknown]
    out["unknown_claim_agls_est"] = round(sum(e["est_agls"] for e in unknown), 4)
    expiring = min((e["claim_days_left"] for e in out["eras"] if e.get("claim_days_left")), default=None)
    out["min_claim_days_left"] = expiring
    # v0.2-3 UNIT_RATE drift: MEASUREMENT ONLY, joined after every money field above
    # is final, and computed from era points this function already read plus a LOCAL
    # payout ledger.  Nothing below or above consumes it — est_agls and
    # claimable_now_agls_est stay on UNIT_RATE.  This is a pure addition to the key
    # set (order section 3: +N, deletion 0, == kept).
    out["unit_rate_drift"] = measure_unit_rate_drift(
        out["eras"], cur, load_payout_ledger(payout_ledger))
    watch = []
    if expiring is not None and expiring < 7:
        watch.append("claim window < 7d on some era")
    if ledger_status != "ok":
        watch.append(f"claim state unverified (ledger {ledger_status}): all eras UNKNOWN, "
                     f"see unknown_claim_eras — claimable total is NOT inflated")
    out["verdict"] = ("WATCH — " + "; ".join(watch)) if watch else "PASS"
    out["note"] = ("estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every "
                   "<=84 eras (~19.6d); claim filter: local ledger — no chain claim source (measured)")
    return out
