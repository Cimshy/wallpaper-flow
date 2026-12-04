import json,urllib.request,urllib.parse
PROXY={"http":'http://127.0.0.1:7897',"https":'http://127.0.0.1:7897'}
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"}
op=urllib.request.build_opener(urllib.request.ProxyHandler(PROXY))
def get(u,t=20):
    r=op.open(urllib.request.Request(u,headers=UA),timeout=t)
    return r.read()
tests={
 "danbooru":"https://danbooru.donmai.us/posts.json?tags=rating%3Ageneral+order%3Arandom+score%3A%3E50&limit=3",
 "safebooru":"https://safebooru.org/index.php?page=dapi&s=post&q=index&json=1&limit=3&tags=portrait",
 "konachan":"https://konachan.net/post.json?tags=rating%3Asafe+order%3Arandom&limit=3",
 "yandere":"https://yande.re/post.json?tags=rating%3Asafe+order%3Arandom&limit=3",
}
for k,u in tests.items():
    try:
        d=get(u)
        j=json.loads(d)
        print(k,"OK",len(j), str(j[0].get("file_url") or j[0].get("directory"))[:80] if j else "")
    except Exception as e:
        print(k,"FAIL",type(e).__name__,str(e)[:90])
