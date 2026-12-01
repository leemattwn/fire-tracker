import urllib.request, json, time, zipfile, io, csv
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
log=open("vix/credit_log.txt","w")
def get(u,to=60):
    for a in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=to).read()
        except Exception as e: log.write(f"{u} try{a}: {e!r}\n"); time.sleep(3)
for s in ["IXC","IXG","IXJ","IXN","IXP","JXI","KXI","RXI","EXI","MXI","SPY","MTUM","IUMO.L","IWMO.L","URTH"]:
    d=get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=0&period2=9999999999&interval=1mo&events=div,split")
    if not d: continue
    j=json.loads(d)["chart"]["result"][0]; ts=j["timestamp"]; ad=j["indicators"]["adjclose"][0]["adjclose"]
    with open(f"vix/g_{s.replace('.','_')}.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["date","adjclose"])
        for t,v in zip(ts,ad):
            if v is not None: w.writerow([time.strftime("%Y-%m-%d",time.gmtime(t)),v])
    log.write(f"ok {s} {len(ts)}\n")
B="https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
for n in ["Developed_6_Portfolios_ME_Prior_12_2_CSV.zip","Developed_Mom_Factor_CSV.zip"]:
    d=get(B+n,120)
    if d:
        z=zipfile.ZipFile(io.BytesIO(d))
        for f in z.namelist(): open("vix/"+f,"wb").write(z.read(f)); log.write(f"ok {f}\n")
log.close()
