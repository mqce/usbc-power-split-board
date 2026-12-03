import json, subprocess, time
parts=["C165948","C18198349","C19077523","C8678","C4747954","C37308","C15850","C25905","C11702","C2286","C474881","C158012"]
out={}
for c in parts:
    r=subprocess.run(["curl","-s","-m","20","-X","POST","https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",
        "-H","Content-Type: application/json","-H","User-Agent: Mozilla/5.0","-d",json.dumps({"keyword":c,"currentPage":1,"pageSize":5})],capture_output=True,text=True)
    jl=None
    try:
        d=json.loads(r.stdout); lst=d["data"]["componentPageInfo"]["list"] or []
        for x in lst:
            if x.get("componentCode")==c: jl=dict(stock=x.get("stockCount"),type=x.get("componentLibraryType"),pref=x.get("preferredComponentFlag"),mpn=x.get("componentModelEn"),price=(x.get("componentPrices") or [{}])[0].get("productPrice"))
    except Exception as e: jl=f"ERR {r.stdout[:120]}"
    r2=subprocess.run(["curl","-s","-m","20","-H","User-Agent: Mozilla/5.0",f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}"],capture_output=True,text=True)
    lc=None
    try:
        d=json.loads(r2.stdout)["result"]; lc=dict(stock=d.get("stockNumber"),mpn=d.get("productModel"),price=(d.get("productPriceList") or [{}])[0].get("usdPrice"))
    except Exception as e: lc=f"ERR {r2.stdout[:120]}"
    out[c]=dict(jlc=jl,lcsc=lc); print(c,out[c]); time.sleep(0.5)
json.dump(dict(checked_at=time.strftime('%Y-%m-%d %H:%M JST'),parts=out),open('stock_check.json','w'),indent=1,ensure_ascii=False)
