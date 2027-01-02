# Investment plan

A personal investment plan tracker for a 50% small value / 30% momentum (strategy A) / 20% RSST plan, with a live market-trend signal.

**Open it:** https://leemattwn.github.io/fire-tracker/

The app only shows what to do and what happened. This page explains the rules behind it.

## The plan

- **Split (from 2 Jan 2027):** 50% small value, 30% strategy A (industry momentum), 20% RSST. RSST is the Return Stacked US Stocks & Managed Futures ETF: about 1x US stocks plus 1x trend-following futures in one fund (fee 0.99%). Small value and A split the other 80% as 62.5/37.5.
  - RSST is US-listed with no Irish version, so it is never moved to an Irish fund. On the plan's path it passes the US$60,000 US estate-tax line for non-residents at about age 29 (plan about US$300,000). That exposure was accepted on 2 Jan 2027; the app notes it but doesn't act.
  - Nothing is sold to make room for it: the monthly buys fill it.
  - **RSST check (from late 2028, once RSST has 5 years of history):** compare RSST's return minus the S&P 500's with the average of several managed-futures funds (DBMF, KMLM, CTA) each minus T-bills (BIL), over the last 5 years. RSST's stacked layer already pays for its financing, while those funds also earn interest on their cash, so subtracting T-bills makes the comparison fair. Reconsider RSST only if it lags by 6+ points a year. Managed-futures funds differ a lot: since 2010, a single fund was 2+ points a year behind the others' average 36% of the time even over 5 years, but 6+ points only 4% of the time.
  - **RSST band:** when RSST leaves 15–25% of the plan (checked once the plan is worth US$5,000), sell or buy to bring it back to 20%. In the 1985–2026 backtest (20-year windows at HK$25,000 a month), without a band RSST drifted above 25% in 74% of windows; the band trades about once in 20 years and ended a median 0.5% ahead.
- **Strategy A:** each month, rank the 11 US sector funds by their return over the past 12 months, skipping the latest month. Hold 3 of them: any you already hold that still rank in the top 5, topped up with the best-ranked others. When one you hold drops below 5th, the app shows a task to swap it. The ranking comes from the paper test (`data/paper_a.json`), updated on the first trading days of each month.
  - New momentum money goes to whichever of the 3 you hold least.
  - Any other fund on the momentum side is swapped into A's three sectors in equal amounts. A London-listed one is swapped only from US$100, because below that the US$1.70 sell isn't worth it.
- **Which funds:**
  - Small value: AVUV (US-listed) for buys under US$800, AVGS (Irish) for bigger ones. AVUV is US small value only; AVGS is global small value, about two-thirds US and one-third international, so the switch also adds international exposure, not just a lower dividend tax.
  - Strategy A: the US-listed SPDR sector funds (XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY) until A is worth US$50,000 in total, or all US-listed holdings together (AVUV, A's US funds, RSST, any MTUM/VOO) reach US$55,000, whichever comes first. After that, buys of US$800 or more use the Invesco Irish versions (XLBS, XLCS, XLES, XLFS, XLIS, XLKS, XLPS, XRES, XLUS, XLVS, XLYS). A swaps about 3.4 sectors a year. The cost model (2 Jan 2027) puts break-even near US$20–30k of A: below that, the extra London costs (US$1.70 vs US$0.35 a trade, 0.14% vs 0.08% fund fee, wider spreads) outweigh the Irish funds' dividend-tax saving (15% vs 30% tax on a ~2.15% yield). On the plan's path the US$55,000 trigger comes at about age 25, with A near US$33k: just past break-even, and it keeps the US-listed total under US$60,000.
  - All of these trade in fractions at IBKR.
- **Monthly buy (the 15th):** up to US$600, the whole amount goes to the one part that is furthest below its target in US$ (RSST, small value, or the A sector you hold least). Above US$600 it is split: RSST first gets what brings it back toward 20%, then small value gets what brings it back toward 50%, and the rest goes to A's three sectors, the least-held first, so they end level. No order is under US$200, a tiny one is folded into the next order, and once A is held in Irish funds each sector order is at least US$800. Anything that can't be balanced this month is balanced by next month's buy. "I bought it" then shows one row per order. If the 15th is a weekend or a New York/London market holiday, buy on the next day both are open; the app and the reminder show that date. The amount rises with Hong Kong inflation once a year from the plan start.
- **Move to Irish funds:** once AVUV passes US$1,500, sell it and buy AVGS. Once A is worth US$50,000, or all US-listed holdings reach US$55,000, A's US sector funds move to their Invesco twins in one batch. This keeps US-listed holdings under the US$60,000 US estate-tax line, and Irish funds pay less dividend tax.
- **Cash waiting in IBKR:** cash beyond this month's buy (for example after selling a fund) gets its own task: it tops up RSST first if it is below 20%, then whichever of small value and A is below target, split across A's sectors so they stay even. It is not treated as small value. Orders under US$50 are folded into the other side: a US order's US$0.35 fee is about one month of expected return (8.5% a year, the app's 6% plus inflation) on US$50, so smaller amounts are better left for the next monthly buy. London orders are used only from US$800 (DIRECT_MIN), where the US$1.70 minimum stops mattering. Monthly split orders use a higher floor (US$200) because there the money is invested either way; only the balance between sleeves waits a month.
- **Rebalance:** whenever small value drifts more than 10 points from 62.5% of the small value + A part (52.5–72.5%) (RSST is not part of this check). Monthly buys normally keep it inside the band, so this is rare.
- **Emergency fund (from full-time work):** 6 months of living costs in savings or IB01 comes first. It sits outside the plan. The plan line, the FI age and the chart all pause during those months (nothing is added to the plan), and the chart marks where the fund is full and investing starts.

## The signal

- **ON** while the S&P 500 **or** AVGS closes above its own 150-day average.
- **OFF** only when **both** close below their 150-day averages for two closes in a row. It turns back ON when either is above for two closes.
- **For now it is only a read on the market trend.** It is shown in the tracker and sent as an alert, but nothing is sold when it turns OFF, and rebalancing ignores it.
- **Never sell in a crash.** Falls of about 50% are possible. Keep buying as the tracker shows.
- **From 60% of the FI target,** crash protection goes on (the tracker tells you): when the signal turns OFF, sell AVUV/AVGS and buy IB01; when it turns ON again, buy back small value. 1 to 2 years of spending is also built up in IB01, to protect the years just before FI.
- Alerts go to your phone (ntfy) and email (a GitHub issue) when the signal flips, plus a reminder before each month's buy.

## Phases

- **Studying (until full-time work):** invest the student amount each month. Protect your grades first.
- **Building:** emergency fund first, then the full monthly amount. Raise it with every pay rise.
- **Final approach (from 60% of the FI target):** turn crash protection back on: the filter (OFF: small value moves to IB01) plus 1 to 2 years of spending kept in IB01. The tracker tells you when you reach 60%. A crash in these years would delay FI the most.
- **Retired:** withdraw your retirement income (4% of the target a year), raised with inflation, spending from the IB01 buffer after bad years. MPF from 65.

## Numbers in the app

- **Target** = monthly retirement income × 12 ÷ 4%, in today's money. It rises with inflation, so the app also shows it in future dollars.
- **Projection:** 6% a year after inflation (bad 4%, good 8%), starting from your latest balance. Future inflation is assumed to be Hong Kong's 20-year average CPI. Past inflation uses the actual CPI.
- **Plan says by now:** where the plan expected you to be today. It assumes each month's buy happens on the 15th, and that the first months of work go to the emergency fund (less what you already held when the plan started), not into the plan.
- **Monthly check-in:** each time you open the app, it saves this month's balance (shares × latest prices, in HK$). The last one each month stays. The chart's past line is made of these check-ins.
- **History:** every buy, strategy A swap, rebalance and move to Irish funds, on the day it happened, with your balance right after.
- **Share splits:** when a fund splits, the app multiplies your saved shares once, so the split doesn't look like a crash. If your shares were saved after the split day (you may have already typed IBKR's new number), it asks first instead.

## How the data works

- `index.html` is the whole tracker. Your plan, shares and history are saved in your own browser only (use Backup now and then). Nothing personal is stored in this repository.
- `.github/workflows/update-data.yml` runs hourly on weekdays while markets are open. It runs `scripts/update_data.py`, which downloads prices from Yahoo Finance (CNBC as a backup for the S&P 500) and writes `data/market.json`.
- `data/market.json` holds:
  - **signal**: S&P 500 and AVGS closes, each one's 150-day average, and whether the signal is ON or OFF (shown in the tracker as the market trend).
  - **prices** in US$ for AVUV, AVGS, IB01, the 22 strategy-A sector funds, and a few other funds the app can still recognise in your account.
  - **usdhkd**: the USD/HKD rate.
  - **splits**: each fund's share splits (from Yahoo Finance, plus any known ones).
  - **cpi**: Hong Kong Composite CPI (Census and Statistics Department).

### IBKR sync (optional)

`.github/workflows/ibkr-sync.yml` runs `scripts/ibkr_sync.py` each weekday morning. It downloads your positions with an IBKR **Flex Query** and writes them to `data/ibkr.enc.json`, **encrypted** (AES-256-GCM, key from your passphrase), because this repository is public. The app decrypts it on your phone and updates your shares when IBKR's statement is at least as new as your last change. Cash in IBKR (USD, and HKD at today's rate) is split automatically: your emergency fund (if you set it as kept in IBKR, as cash or IB01; never counted), and the rest is money waiting to invest (counted in your balance, not in either side, and added to this month's buy). Once crash protection is back on, cash held while the signal is OFF counts as small-value money waiting instead. Shares and cash always come from the same IBKR statement, so a buy is never counted twice. Syncs don't add history lines: IBKR keeps the trade record. Holdings outside the plan are shown but not counted.

Setup: create an Activity Flex Query (Open Positions, Cash Report, optionally Trades; XML; Last Business Day), turn on the Flex Web Service and generate a token, then add three repository secrets: `IBKR_FLEX_TOKEN`, `IBKR_FLEX_QUERY_ID` and `PLAN_SYNC_KEY` (a long passphrase you also enter once in the app). The token is read-only: it can't trade. Without the secrets the job does nothing.

To refresh the data by hand: Actions tab → "Update market data" → Run workflow.

This is a planning aid, not financial advice.

## Paper test: industry momentum (pretend money)

Strategy A is part of the plan, and the paper test keeps running alongside it as a check, with pretend
money only. Each month, `scripts/paper_a.py` ranks the 11 SPDR sector ETFs by their return over the past 12 months (skipping
the latest month) and "buys" at the close of the month's first trading day, tracking two versions against simply holding VOO:
plain A (always the top 3) and the top-5 rule the plan uses (keep a held sector while it ranks in the top 5). Costs are
included (0.10% of each pretend trade, 0.10%/yr fees). Results build up in `data/paper_a.json`, and you get a quiet phone
message each month. The tracker reads the latest ranking from this file to choose strategy A's sectors. We review the
results around June 2027.
