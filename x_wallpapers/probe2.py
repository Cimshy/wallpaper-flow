import json,urllib.request
PROXY={"http":'http://127.0.0.1:7897',"https":'http://127.0.0.1:7897'}
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36","Referer":"https://safebooru.donmai.us/"}
op=urllib.request.build_opener(urllib.request.ProxyHandler(PROXY))
def j(u):
    return json.loads(op.open(urllib.request.Request(u,headers=UA),timeout=25).read())
for name,u in {
 "safebooru.donmai.us":"https://safebooru.donmai.us/posts.json?tags=1girl+solo+portrait+score%3A%3E80&limit=5",
}.items():
    try:
        d=j(u); print(name,"OK",len(d))
        for p in d[:5]:
            print("  ",p.get("image_width"),"x",p.get("image_height"),(p.get("file_url") or "")[:70])
    except Exception as e: print(name,"FAIL",type(e).__name__,str(e)[:100])
