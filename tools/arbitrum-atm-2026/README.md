# Arbitrum treasury (ATM), July to September 2026: the stablecoin rates, rebuilt from the chain

Arcobaleno Research · published 13 November 2026 · MIT licence (`LICENSE.txt`)

## Note, 24 November 2026: a missing file, now added

`oc1_vault_return.py` needs `oc_crosscheck.py` for its last step (comparing our reading with Morpho's or Lagoon's own
figures), and that file was not in the package. Re-reading the chain with the command under "How to run it" therefore
stopped with an error at the very end. It is added now, unchanged from the copy we ran; with it, the tool's own
selftest passes 22 of 22. Nothing else changed: the data, the scores and every number in the report are the same, and the
scoring scripts never needed this file. We found it ourselves, re-running the tool for the October check.

## Note, 23 November 2026: the "[CLEAN]" line in the data reports says too much

Each `data/*/report.txt` ends with a "[CLEAN]" line that says "sources agree". That line was fixed text: it printed even
when no second source had been checked. For the vaults on Arbitrum there was no second endpoint, and the Morpho check only
applies to Morpho vaults, so read the lines above it instead: Gauntlet Core was checked against Morpho's own figures
(114 of 114 dates match); Maple was re-read from a second Ethereum endpoint (13 of 13 blocks identical); Aave and Spark
rest on one reading of the chain. The numbers don't change. Our tool now names only the checks that actually ran, from
the October check onward. The files here are left as they were run. Found by Manoj Kumar Desai (M-connectDAO Research)
in his independent rerun of this package. He also noted that the compounded rate came after the rule was written: under
the two formulas written in `PREREG.md` before the rebuild, every verdict comes out the same (`score_lines.py`).

## Correction, 19 November 2026 (version 2)

The report calls its rates an **APY**, which is a compounded rate. Our first version used the simple yearly rate. With the
compounded rate, worked out from the same daily share prices, every rate we can check is within **0.02 points** of the
report from July to September: the steady gaps of about 0.06 (Spark) and 0.1 (Maple) were our formula, not Entropy's.
The headline comes out at **190 bps** (155 without USDai). Maple stays "unclear" only because one date can't be read off
the chart. Gauntlet Core: +0.94 / +0.80 in August under the one fixed formula. **The result is unchanged: mostly holds.**

`python3 compounded.py` prints every line both ways. The report is now version 2; version 1 stays at
[report-arbitrum-atm-julaug-2026-v1.pdf](../report-arbitrum-atm-julaug-2026-v1.pdf). The tables below are version 1, kept
as published. The match rule in `PREREG.md` is unchanged.

## What this checks

The Arbitrum Treasury Management council's July & August 2026 report, prepared by Entropy Advisors, gives a 30-day APY for
each stablecoin position (a chart on page 10) and says the stablecoins beat their benchmark by about 190 bps. Entropy's Q3
2026 report carries the same chart through September.

These scripts rebuild those rates from public blockchain data: each vault's share price, read for every day, turned into a
30-day rate. What counts as a match was written down and committed before each rebuild ran: see [`PREREG.md`](PREREG.md).
Our forum post: [t/29627, post 27](https://forum.arbitrum.foundation/t/atm-council-updates/29627/27). The two-page report:
[report-arbitrum-atm-julaug-2026.pdf](../report-arbitrum-atm-julaug-2026.pdf).

## Result: mostly holds

| Position | Report vs our rebuild | Outcome |
|---|---|---|
| Aave USDC on Arbitrum (the benchmark) | within 0.03 points at every date | matches |
| Spark sUSDC | report about 0.06 points higher, steadily | matches |
| Maple syrupUSDC | report about 0.1 points higher; 15 July can't be read off the July & August chart | unclear, on that technicality |
| Morpho Gauntlet USDC Core | in August the report is 0.6 to 0.9 points above our rebuild, Morpho's own figures and Entropy's own balance data, which agree with each other | not reproduced (Entropy: private terms) |
| USDai | exactly 5.01% on every date, April to September | can't be checked (private terms) |
| "~190 bps" above the benchmark | 188 bps with USDai at 5.01%; 150 bps without it | adds up, but about 40 bps rest on USDai |
| September (Q3 report) | benchmark, sUSDC and syrupUSDC match: at most 0.03, about 0.07 and about 0.12 points high | matches |

## What this does not cover

- It checks the rate each product paid. It does not check that the DAO held these amounts (the report gives no wallet
  addresses) or the dollar interest figures.
- The tokenised money-market funds, the ETH positions and the Morpho USDG vaults (from October) are left out.
- On Arbitrum the chain is read through one public endpoint. For Gauntlet Core, Morpho's own share-price data agrees with
  ours exactly (`morpho_api_gtUSDCc_history.json`).
- The report's charts are images (July & August) or drawn shapes (Q3); the reported values are read off them. The Aave line,
  which we can rebuild exactly, is the test of that reading.

## How to run it

Python 3.10 or later, plus `requests`. The chart readers also need `numpy` and `Pillow` (July & August) or `pymupdf` (Q3).
No keys needed.

    python3 score_lines.py data/julaug/gtUSDCc/series.csv gauntlet_core     # July & August, one line at a time
    python3 score_lines.py data/julaug/sUSDC/series.csv susdc
    python3 score_lines.py data/julaug/syrupUSDC/series.csv syrupusdc
    python3 score_lines.py data/julaug/aaveUSDC/series.csv aave_bench
    python3 score_sep.py data/sep/sUSDC/series.csv susdc data/julaug/sUSDC/series.csv   # September
    python3 headline.py                                                     # the ~190 bps

To re-read the chain yourself (a few minutes per vault on free endpoints):

    python3 oc1_vault_return.py --vault 0x7e97fa6893871A2751B5fE961978DCCb2c201E65 --chain arbitrum --start 2026-05-15 --end 2026-09-05 --out data/julaug/gtUSDCc

| File | What it does |
|---|---|
| [`oc1_vault_return.py`](oc1_vault_return.py), [`ocrpc.py`](ocrpc.py), [`oc_crosscheck.py`](oc_crosscheck.py) | Reads a vault's share price every day and writes `series.csv`; the last file compares it with Morpho's own figures |
| [`score_lines.py`](score_lines.py), [`score_sep.py`](score_sep.py) | Compare our 30-day rates with the report's, under the rule in `PREREG.md` |
| [`headline.py`](headline.py) | The ~190 bps, with and without USDai (version 1, simple rate) |
| [`compounded.py`](compounded.py) | Version 2: every line and the headline with the compounded rate |
| [`digitize_apy_chart.py`](digitize_apy_chart.py), [`extract_q3_chart.py`](extract_q3_chart.py) | Read the report's chart values (needs the report itself, from the forum thread) |
| [`reported_apy_digitised.txt`](reported_apy_digitised.txt), [`reported_apy_q3_vector.txt`](reported_apy_q3_vector.txt) | The values we read off the two charts |
| `data/` | Our daily share prices and summaries for each vault |

**Addresses:** Gauntlet USDC Core `0x7e97fa6893871A2751B5fE961978DCCb2c201E65` (Arbitrum) · Spark sUSDC
`0x940098b108fB7D0a7E374f6eDED7760787464609` (Arbitrum) · Aave USDC static-aToken `0x7F6501d3B98eE91f9b9535E4b0ac710Fb0f9e0bc`
(Arbitrum) · Maple syrupUSDC `0x80ac24aA929eaF5013f6436cdA2a7ba190f5Cc0b` (Ethereum, where its rate is set).

## Who we are

Arcobaleno Research checks investment numbers independently: https://arcobaleno.cloud. Nobody paid for this. We hold no ARB
and no money in any of these vaults. One of our research tests trades on paper only (no real money) across every listed
futures market; it closed two paper ARB trades in October (+20.9% and +6.7%) and holds none now. Questions or corrections:
dvt@arcobaleno.cloud.
