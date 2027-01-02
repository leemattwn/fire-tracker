"""Fetch daily prices, compute the small-value filter signal, write data/market.json.

Signal (same rule as the backtests): ON while the S&P 500 OR AVGS (global small value) closes above
its own 150-day average; OFF only when BOTH are below. The state only flips after the new condition
has held for 2 closes in a row. No volatility rule.
Standard library only, so the GitHub Action needs no installs."""
import json, math, os, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "market.json")
FUNDS = {  # tracker name -> Yahoo symbol
    "VOO": "VOO", "AVUV": "AVUV", "VUAA": "VUAA.L", "AVGS": "AVGS.L",
    "IB01": "IB01.L", "IUMO": "IUMO.L", "MTUM": "MTUM", "RSST": "RSST",
}
# Strategy A's sector funds (from Dec 2026): SPDR US-listed for small buys, Invesco Irish (same indices, US$ lines) for big ones.
SECTORS = {"XLB": "XLBS", "XLC": "XLCS", "XLE": "XLES", "XLF": "XLFS", "XLI": "XLIS", "XLK": "XLKS",
           "XLP": "XLPS", "XLRE": "XRES", "XLU": "XLUS", "XLV": "XLVS", "XLY": "XLYS"}
for _us, _ie in SECTORS.items():
    FUNDS[_us] = _us
    FUNDS[_ie] = _ie + ".L"
UA = {"User-Agent": "Mozilla/5.0 (fire-tracker data job)"}


def yahoo(sym, rng="2y", closed_only=False):
    last = None
    for host in ("query1", "query2"):
        url = f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range={rng}&interval=1d"
        for attempt in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                    res = json.load(r)["chart"]["result"][0]
                ts = res.get("timestamp") or []
                cl = res["indicators"]["quote"][0].get("close") or []
                meta = res["meta"]
                # During trading, Yahoo's last daily bar is today's unfinished session. Keep it for live
                # prices, but flag it so the signal only ever uses finished closes.
                reg = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
                live_from = reg.get("start") if reg.get("start") and time.time() < reg.get("end", 0) else None
                rows = [(datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d"), c) for t, c in zip(ts, cl)
                        if c is not None and not (live_from and t >= live_from and closed_only)]
                if rows:
                    return meta, rows
            except Exception as e:  # network hiccup or rate limit: back off and retry
                last = e
                time.sleep(2 + 3 * attempt)
    raise RuntimeError(f"{sym}: {last}")


def splits_of(sym):
    """Share splits in the last year: [(date, new shares per old share)]. Read from Yahoo's split events."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range=1y&interval=1d&events=split"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        res = json.load(r)["chart"]["result"][0]
    return parse_splits(res)


def parse_splits(res):
    out = []
    for ev in ((res.get("events") or {}).get("splits") or {}).values():
        num, den = float(ev.get("numerator") or 0), float(ev.get("denominator") or 0)
        if num > 0 and den > 0 and abs(num / den - 1) > 1e-9:
            out.append((datetime.fromtimestamp(ev["date"], timezone.utc).strftime("%Y-%m-%d"), round(num / den, 6)))
    return sorted(out)


# Splits already known, kept even if a data source misses them (MTUM 4-for-1, 5 Nov 2026).
KNOWN_SPLITS = {"MTUM": [("2026-11-05", 4.0)]}


def backup_spx():
    """Backup source for S&P 500 daily closes (CNBC) if Yahoo is down. Drops today's bar while New York is still trading."""
    now = datetime.now(timezone.utc)
    start = (now.replace(year=now.year - 3)).strftime("%Y%m%d000000"); end = now.strftime("%Y%m%d235959")
    url = f"https://ts-api.cnbc.com/harmony/app/bars/.SPX/1D/{start}/{end}/adjusted/EST5EDT.json"
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36", "Accept": "application/json"}
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=30) as r:
                bars = json.load(r)["barData"]["priceBars"]
            rows = [(f"{b['tradeTime'][:4]}-{b['tradeTime'][4:6]}-{b['tradeTime'][6:8]}", float(b["close"])) for b in bars if b.get("close")]
            if rows and rows[-1][0] == now.strftime("%Y-%m-%d") and now.weekday() < 5 and 13 <= now.hour < 21:
                rows = rows[:-1]                       # unfinished session
            if len(rows) > 260: return rows
            raise RuntimeError(f"only {len(rows)} rows")
        except Exception as e:
            last = e; time.sleep(3 + 3 * attempt)
    raise RuntimeError(f"backup source: {last}")


MA = 150   # days in each moving average


def sma_series(rows, n=MA):
    """{date: (close, n-day average)} for every row that has n closes behind it."""
    closes = [c for _, c in rows]; out = {}; run = sum(closes[:n - 1]) if len(closes) >= n else 0
    for i in range(n - 1, len(closes)):
        run += closes[i]
        out[rows[i][0]] = (closes[i], run / n)
        run -= closes[i - n + 1]
    return out


def signal(sp_rows, sv_rows):
    """sp_rows / sv_rows: finished daily closes of the S&P 500 and AVGS. Evaluated on S&P 500 trading days,
    using the latest AVGS close on or before each day (London closes before New York)."""
    sp, sv = sma_series(sp_rows), sma_series(sv_rows)
    sv_dates = sorted(sv); j = -1
    days = []
    for d, _ in sp_rows:
        if d not in sp: continue
        while j + 1 < len(sv_dates) and sv_dates[j + 1] <= d: j += 1
        if j < 0: continue
        days.append((d, sp[d], sv[sv_dates[j]], sv_dates[j]))
    if len(days) < 3: raise RuntimeError(f"only {len(days)} days with both averages")
    state = since = None; streak = 0
    for d, (spc, spm), (svc, svm), _ in days:
        raw = spc > spm or svc > svm
        if state is None:
            state, since = raw, d; continue
        streak = streak + 1 if raw != state else 0
        if streak >= 2:
            state, since, streak = raw, d, 0
    d, (spc, spm), (svc, svm), svd = days[-1]
    raw = spc > spm or svc > svm
    return dict(rule="sp_or_avgs_150", date=d, close=round(spc, 2), sma150=round(spm, 2), sp_above=spc > spm,
                avgs_close=round(svc, 4), avgs_sma150=round(svm, 4), avgs_date=svd, avgs_above=svc > svm,
                raw=raw, on=state, since=since, pending=(raw != state))


def hk_cpi():
    """Hong Kong Composite CPI, monthly, from the Census and Statistics Department (table 510-60001)."""
    url = "https://www.censtatd.gov.hk/api/get.php?id=510-60001&lang=en&full_series=1"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
        ds = json.load(r)["dataSet"]
    idx, yoy = {}, {}
    for d in ds:
        if d.get("freq") != "M" or d.get("sv") != "CC_CM_1920" or d.get("figure") in (None, ""): continue
        p = str(d["period"]); key = f"{p[:4]}-{p[4:6]}"
        if d.get("svDesc") == "Index": idx[key] = float(d["figure"])
        elif d.get("svDesc") == "Year-on-year % change": yoy[key] = float(d["figure"])
    if not idx: raise RuntimeError("no Composite CPI rows")
    months = sorted(idx); last = months[-1]
    def ago(n):
        y, m = int(last[:4]), int(last[5:]) - n
        while m <= 0: y, m = y - 1, m + 12
        return f"{y}-{m:02d}"
    avg = lambda yrs: round(((idx[last] / idx[ago(12 * yrs)]) ** (1 / yrs) - 1) * 100, 2) if ago(12 * yrs) in idx else None
    return {"latest": last, "yoy": yoy.get(last), "avg5": avg(5), "avg10": avg(10), "avg20": avg(20),
            "index": {k: idx[k] for k in months if k >= "1995-01"}}


def main():
    try:
        old = json.load(open(OUT))
    except Exception:
        old = {}
    data = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "errors": []}
    fx_cache = {"USD": 1.0}

    def to_usd(cur):
        if cur in fx_cache: return fx_cache[cur]
        base = "GBP" if cur in ("GBp", "GBX") else cur
        _, r = yahoo(f"{base}USD=X", "5d")
        rate = r[-1][1] / (100 if cur in ("GBp", "GBX") else 1)
        fx_cache[cur] = rate
        return rate

    try:
        try:
            if os.environ.get("FORCE_BACKUP"): raise RuntimeError("forced")
            meta, rows = yahoo("^GSPC", closed_only=True)   # the signal uses finished closes only
            data["signal_source"] = "yahoo"
        except Exception as e:
            data["errors"].append(f"S&P 500 (Yahoo): {e}; using the backup source")
            rows = backup_spx(); data["signal_source"] = "cnbc"
        _, sv_rows = yahoo(FUNDS["AVGS"], closed_only=True)
        data["signal"] = signal(rows, sv_rows)
    except Exception as e:
        data["errors"].append(f"Signal (S&P 500 / AVGS): {e}")
        if "signal" in old: data["signal"] = old["signal"]
        data["signal_stale"] = True

    prices = {}
    for name, sym in FUNDS.items():
        try:
            meta, rows = yahoo(sym, "5d")
            cur = meta.get("currency", "USD")
            px = meta.get("regularMarketPrice") or rows[-1][1]                # latest trade (about 15 min delayed)
            when = meta.get("regularMarketTime")
            prices[name] = dict(symbol=sym, currency=cur, price=round(px, 4), usd=round(px * to_usd(cur), 4), date=rows[-1][0],
                                time=datetime.fromtimestamp(when, timezone.utc).isoformat(timespec="minutes") if when else None)
        except Exception as e:
            data["errors"].append(f"{name}: {e}")
            if name in old.get("prices", {}): prices[name] = {**old["prices"][name], "stale": True}
    data["prices"] = prices

    # Splits: the tracker multiplies your saved shares once per split, so a split doesn't look like a crash.
    splits = {t: {s["date"]: s["ratio"] for s in v} for t, v in (old.get("splits") or {}).items()}
    for t, v in KNOWN_SPLITS.items():
        for d, r in v: splits.setdefault(t, {})[d] = r
    for name, sym in FUNDS.items():
        try:
            for d, r in splits_of(sym): splits.setdefault(name, {})[d] = r
        except Exception as e:
            print(f"{name} splits: {e}")   # not shown in the app: missing split data only matters on a split day
    data["splits"] = {t: [{"date": d, "ratio": r} for d, r in sorted(v.items())] for t, v in splits.items() if v}

    try:
        m, r = yahoo("HKD=X", "5d")
        data["usdhkd"] = round(m.get("regularMarketPrice") or r[-1][1], 4)
    except Exception as e:
        data["errors"].append(f"USD/HKD: {e}")
        data["usdhkd"] = old.get("usdhkd", 7.8)

    # A flip creates an alert that stays in the file until it has been delivered, so a failed send is retried next run.
    was, now = old.get("signal", {}).get("on"), data.get("signal", {}).get("on")
    alert = old.get("alert")
    if isinstance(was, bool) and isinstance(now, bool) and was != now:
        sg = data["signal"]
        alert = {"flip": "ON" if now else "OFF", "date": sg["date"], "sent": False,
                 "detail": f"S&P 500 {sg['close']:,} vs its 150-day average {sg['sma150']:,} ({'above' if sg['sp_above'] else 'below'}); "
                           f"AVGS {sg['avgs_close']:,} vs its 150-day average {sg['avgs_sma150']:,} ({'above' if sg['avgs_above'] else 'below'})"}
    if alert: data["alert"] = alert
    stale_days = (datetime.now(timezone.utc) - datetime.fromisoformat(data["signal"]["date"]).replace(tzinfo=timezone.utc)).days if data.get("signal") else 99
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            if alert and not alert.get("sent"):
                f.write(f"flip={alert['flip']}\ndate={alert['date']}\ndetail={alert['detail']}\n")
            f.write(f"stale_days={stale_days}\n")

    try:
        data["cpi"] = hk_cpi()
    except Exception as e:
        data["errors"].append(f"HK CPI: {e}")
        if "cpi" in old: data["cpi"] = old["cpi"]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps({k: v for k, v in data.items() if k not in ("signal", "cpi")}, indent=1))
    if "cpi" in data: print({k: v for k, v in data["cpi"].items() if k != "index"})
    if "signal" in data: print(data["signal"])
    if not data.get("signal") and not prices:
        sys.exit("No data fetched at all")


if __name__ == "__main__":
    main()
