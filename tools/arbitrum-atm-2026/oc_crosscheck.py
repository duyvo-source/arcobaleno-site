"""Second sources for OC-1: the protocol's own published share-price series, compared with our chain reading.

Agreement shows our reading is right, not that the vault is: Morpho and Lagoon index the same chain.
A disagreement is a finding either way.
"""
import datetime as dt

import requests

from ocrpc import CHAIN_ID

MORPHO_API = "https://blue-api.morpho.org/graphql"
LAGOON_API = "https://api.lagoon.finance/query"
MORPHO_TOL = 1e-6  # relative; Morpho publishes a float of the same contract value


def _ts(date_iso):
    return int(dt.datetime.fromisoformat(date_iso).replace(tzinfo=dt.timezone.utc).timestamp())


def _gql(url, q):
    with requests.post(url, json={"query": q}, timeout=60) as r:
        j = r.json()
    if j.get("errors"):
        raise RuntimeError(str(j["errors"])[:150])
    return j["data"]


def compare_morpho(vault, chain, rows, meta=None):
    q = ('{ vaultByAddress(address:"%s", chainId:%d){ historicalState{ sharePriceNumber('
         'options:{startTimestamp:%d,endTimestamp:%d,interval:DAY}){x y} } } }'
         % (vault, CHAIN_ID[chain], _ts(rows[0]["date"]), _ts(rows[-1]["date"])))
    try:
        pts = _gql(MORPHO_API, q)["vaultByAddress"]["historicalState"]["sharePriceNumber"]
    except Exception as e:  # optional; say it did not run
        return {"line": f"Morpho cross-check: did not run ({str(e)[:100]})"}
    theirs = {dt.datetime.fromtimestamp(p["x"], dt.timezone.utc).date().isoformat(): p["y"] for p in pts if p["y"]}
    gaps = [(r["date"], theirs[r["date"]] / r["share_value"] - 1) for r in rows if r["date"] in theirs]
    if not gaps:
        return {"line": "Morpho cross-check: Morpho returned no matching dates (not a Morpho vault?)"}
    worst = max(gaps, key=lambda g: abs(g[1]))
    d0, d1 = gaps[0][0], gaps[-1][0]
    sv = {r["date"]: r["share_value"] for r in rows}
    ours, their = sv[d1] / sv[d0] - 1, theirs[d1] / theirs[d0] - 1
    out = {"source": "morpho", "matched_dates": len(gaps), "of": len(rows), "worst_gap": worst,
           "return_ours": ours, "return_theirs": their,
           "line": (f"Morpho cross-check: {len(gaps)}/{len(rows)} dates matched; largest gap {worst[1]:.2e} ({worst[0]}); "
                    f"return {d0}..{d1}: ours {ours:.5%}, Morpho's {their:.5%}")}
    if abs(worst[1]) > MORPHO_TOL:
        out["finding"] = ("SOURCES DISAGREE", f"Morpho's published share price differs from the chain reading by {worst[1]:.3%} "
                                              f"on {worst[0]}: find out which is wrong before quoting either")
    return out


def compare_lagoon(vault, chain, rows, meta):
    """Lagoon publishes the share price at each settlement (convertToAssets of one share, in asset base units).
    For each of our dates, the price in force is the last settlement at or before our block."""
    t0, t1 = rows[0]["block_ts"] - 120 * 86400, rows[-1]["block_ts"]
    q = ('{ vaultByAddress(address:"%s", chainId:%d){ stateHistory{ pricePerShare(options:{startTimestamp:%d,endTimestamp:%d}){x y} } } }'
         % (vault.lower(), CHAIN_ID[chain], t0, t1))
    try:
        v = _gql(LAGOON_API, q)["vaultByAddress"]
        pts = sorted(((int(float(p["x"])), int(p["y"])) for p in v["stateHistory"]["pricePerShare"]), key=lambda p: p[0])
    except Exception as e:
        return {"line": f"Lagoon cross-check: did not run ({str(e)[:100]})"}
    if not pts:
        return {"line": "Lagoon cross-check: Lagoon returned no price history (not a Lagoon vault?)"}
    unit = 10 ** meta["asset_decimals"]
    gaps, uncovered, i = [], 0, 0
    for r in rows:
        while i + 1 < len(pts) and pts[i + 1][0] <= r["block_ts"]:
            i += 1
        if pts[i][0] > r["block_ts"]:
            uncovered += 1  # before Lagoon's first point in the window
            continue
        theirs = pts[i][1] / unit
        # Lagoon's figure is rounded down to one unit of the asset; ours reads a million shares
        tol = 1.5 / unit / r["share_value"] + 1e-9
        g = theirs / r["share_value"] - 1
        gaps.append((r["date"], g, abs(g) > tol))
    if not gaps:
        return {"line": "Lagoon cross-check: no overlapping dates"}
    worst = max(gaps, key=lambda g: abs(g[1]))
    bad = [g for g in gaps if g[2]]
    out = {"source": "lagoon", "matched_dates": len(gaps), "of": len(rows), "settlements_in_window": len(pts),
           "worst_gap": worst[:2], "beyond_rounding": len(bad),
           "line": (f"Lagoon cross-check: {len(gaps)}/{len(rows)} dates matched against {len(pts)} published settlements; "
                    f"largest gap {worst[1]:.2e} ({worst[0]}); beyond rounding: {len(bad)}"
                    + (f"; {uncovered} dates before Lagoon's first point" if uncovered else ""))}
    if bad:
        out["finding"] = ("SOURCES DISAGREE", f"Lagoon's published price differs from the chain reading beyond rounding on "
                                              f"{len(bad)} dates, first {bad[0][0]} ({bad[0][1]:.3%}): find out which is wrong")
    return out
