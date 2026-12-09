import urllib.request, json, time
H={"User-Agent":"Mozilla/5.0"}
log=open("vix/credit_log.txt","w")
for s in ["XLBS","XLCS","XLES","XLFS","XLIS","XLKS","XLPS","XRES","XLUS","XLVS","XLYS"]:
    for suf in [".L"]:
        try:
            d=json.loads(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}{suf}?range=5d&interval=1d",headers=H),timeout=30).read())
            m=d["chart"]["result"][0]["meta"]; log.write(f"{s}{suf} OK {m.get('currency')} {m.get('regularMarketPrice')} {m.get('longName') or m.get('shortName')}\n")
        except Exception as e: log.write(f"{s}{suf} FAIL {e!r}\n")
log.close()
