# Investment plan

A personal investment plan tracker for a 60% small value / 40% momentum plan (strategy A), with a live market-trend signal.

**Open it:** https://leemattwn.github.io/fire-tracker/

The app only shows what to do and what happened. This page explains the rules behind it.

## The plan

- **Split (from 9 Dec 2026):** 60% small value (AVUV now, AVGS once larger), 40% momentum through strategy A. Other funds on the 40% side (MTUM, VOO, and VUAA or IUMO from US$100) are swapped into strategy A's three sectors in equal amounts (a one-time card, from 12 Dec 2026). Below US$100, VUAA or IUMO is kept, because the US$1.70 London sell isn't worth it.
- **Strategy A:** each month, rank the 11 US sector funds by their return over the past 12 months, skipping the latest month. Hold 3 of them: any you already hold that still rank in the top 5, topped up with the best-ranked others. When one you hold drops below 5th, the app shows a task to swap it. The ranking comes from the paper test (data/paper_a.json), updated on the first trading days of each month.
  - Small buys use the US-listed SPDR funds (XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY). Bigger ones use the Invesco Irish versions of the same indices (XLBS, XLCS, XLES, XLFS, XLIS, XLKS, XLPS, XRES, XLUS, XLVS, XLYS). All of them trade in fractions at IBKR, so their share price (about US$450–920) doesn't matter.
  - New momentum money goes to whichever of the 3 is furthest behind.
- **Monthly buy (the 15th):** the whole amount goes to whichever side is below its target. If the 15th is a weekend or a New York/London market holiday, buy on the next day both are open; the app and the reminder show that date.
  - Small value: buys under US$800 use AVUV (about US$0.35 a trade); bigger buys go straight to AVGS (about US$1.70 a trade).
  - Strategy A's sectors stay US-listed (XLK etc.) until they are worth US$50,000 in total. A swaps about 3.4 sectors a year, and on London each swap costs more, the Invesco funds charge 0.14% vs 0.08%, and spreads are wider. Together that outweighs the dividend-tax saving until roughly US$50k (central case, see alpha/irish_breakeven.py). After that, sector buys of US$800 or more use the Invesco Irish funds.
  - The amount rises with Hong Kong inflation once a year from the plan start.
- **Move to Irish funds:** once AVUV (plus any MTUM or VOO) passes US$1,500, sell it and buy AVGS (any VOO goes to IUMO). Strategy A's US sector funds are left alone until A is worth US$50,000; then they move to their Invesco twins in one batch. That keeps US-listed holdings under the US$60,000 US estate-tax line. Irish funds pay less dividend tax and avoid US estate tax.
- **Rebalance:** whenever small value drifts outside 50–70% (the signal no longer gates it; tested 10 Dec 2026, gating made no difference). Monthly buys normally keep it inside the band, so this is rare.
- **Emergency fund (from full-time work):** 6 months of living costs in savings or IB01 comes first. It sits outside the plan.

## The signal

- **ON** while the S&P 500 **or** AVGS closes above its own 150-day average.
- **OFF** only when **both** close below their 150-day averages for two closes in a row. It turns back ON when either is above for two closes.
- **Crash protection is off (decided 10 Dec 2026).** The signal is still worked out, shown in the tracker and sent as an alert, as a read on the market trend, but nothing is sold when it turns OFF, and rebalancing ignores it. In the backtests, switching to IB01 cost more than it saved while building up to financial independence; its benefit is near the finish line.
- **Never sell in a crash.** Without the filter, falls of about 50% are possible. Keep buying as the tracker shows.
- **Turning it back on:** when the plan reaches 60% of the FI target, the tracker says so. Then the filter goes back on (OFF: sell AVUV/AVGS and buy IB01; ON again: buy back small value) and 1 to 2 years of spending is built up in IB01, to protect the years just before FI.
- Alerts go to your phone (ntfy) and email (a GitHub issue) when the signal flips, plus a reminder before each month's buy.

## Phases

- **Studying (until full-time work):** invest the student amount each month. Protect your grades first.
- **Building:** emergency fund first, then the full monthly amount. Raise it with every pay rise.
- **Final approach (from 60% of the FI target):** turn crash protection back on: the filter (OFF: small value moves to IB01) plus 1 to 2 years of spending kept in IB01. The tracker tells you when you reach 60%. A crash in these years would delay FI the most.
- **Retired:** withdraw your retirement income (4% of the target a year), raised with inflation, spending from the IB01 buffer after bad years. MPF from 65.

## Numbers in the app

- **Target** = monthly retirement income × 12 ÷ 4%, in today's money. It rises with inflation, so the app also shows it in future dollars.
- **Projection:** 6% a year after inflation (bad 4%, good 8%), starting from your latest balance. Future inflation is assumed to be Hong Kong's 20-year average CPI. Past inflation uses the actual CPI.
- **Plan says by now:** where the plan expected you to be today. It assumes each month's buy happens on the 15th.
- **Monthly check-in:** each time you open the app, it saves this month's balance (shares × latest prices, in HK$). The last one each month stays. The chart's past line is made of these check-ins.
- **History:** every buy, strategy A swap, rebalance and move to Irish funds, on the day it happened, with your balance right after.
- **Share splits:** when a fund splits (MTUM went 4-for-1 on 5 Nov 2026), the app multiplies your saved shares once, so the split doesn't look like a crash. If your shares were saved after the split day (you may have already typed IBKR's new number), it asks first instead.

## How the data works

- `index.html` is the whole tracker. Your plan, shares and history are saved in your own browser only (use Backup now and then). Nothing personal is stored in this repository.
- `.github/workflows/update-data.yml` runs hourly on weekdays while markets are open. It runs `scripts/update_data.py`, which downloads prices from Yahoo Finance (CNBC as a backup for the S&P 500) and writes `data/market.json`.
- `data/market.json` holds:
  - **signal**: S&P 500 and AVGS closes, each one's 150-day average, and whether the signal is ON or OFF (shown in the tracker as the market trend).
  - **prices** in US$ for IUMO, MTUM, VOO, AVUV, VUAA, AVGS, IB01 and the 22 strategy-A sector funds.
  - **usdhkd**: the USD/HKD rate.
  - **splits**: each fund's share splits (from Yahoo Finance, plus any known ones).
  - **cpi**: Hong Kong Composite CPI (Census and Statistics Department).

### IBKR sync (optional)

`.github/workflows/ibkr-sync.yml` runs `scripts/ibkr_sync.py` each weekday morning. It downloads your positions with an IBKR **Flex Query** and writes them to `data/ibkr.enc.json`, **encrypted** (AES-256-GCM, key from your passphrase), because this repository is public. The app decrypts it on your phone and updates your shares when IBKR's statement is at least as new as your last change. Cash in IBKR (USD, and HKD at today's rate) is split automatically: your emergency fund (if you set it as kept in IBKR, as cash or IB01; never counted), and the rest is money waiting to invest (counted in your balance, not in either side, and added to this month's buy). Once crash protection is back on, cash held while the signal is OFF counts as small-value money waiting instead. Shares and cash always come from the same IBKR statement, so a buy is never counted twice. Syncs don't add history lines: IBKR keeps the trade record. Holdings outside the plan are shown but not counted.

Setup: create an Activity Flex Query (Open Positions, Cash Report, optionally Trades; XML; Last Business Day), turn on the Flex Web Service and generate a token, then add three repository secrets: `IBKR_FLEX_TOKEN`, `IBKR_FLEX_QUERY_ID` and `PLAN_SYNC_KEY` (a long passphrase you also enter once in the app). The token is read-only: it can't trade. Without the secrets the job does nothing.

To refresh the data by hand: Actions tab → "Update market data" → Run workflow.

This is a planning aid, not financial advice.

## Paper test: industry momentum (pretend money)

Strategy A is now part of the plan (from Dec 2026), and the paper test keeps running alongside it as a check, with pretend
money only. Each month, `scripts/paper_a.py` ranks the 11 SPDR sector ETFs by their return over the past 12 months (skipping
the latest month) and "buys" at the close of the month's first trading day, tracking two versions against simply holding VOO:
plain A (always the top 3) and the top-5 rule the plan uses (keep a held sector while it ranks in the top 5). Costs are
included (0.10% of each pretend trade, 0.10%/yr fees). Results build up in `data/paper_a.json`, and you get a quiet phone
message each month. The tracker reads the latest ranking from this file to choose strategy A's sectors. We review the
results around June 2027: if A looks badly off, new momentum money goes back to IUMO.
