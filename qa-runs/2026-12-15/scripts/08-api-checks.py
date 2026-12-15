"""API checks for BevSupply and TaskFlow (run 15 Dec 2026)."""
import json, ssl, os, urllib.request, urllib.error
B='https://bevsupply-api.onrender.com'; T='https://shi-task-management-system.vercel.app'
ctx=ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt')
cases=[
 ('API-01','BevSupply','GET','/api/health',None,200,'Service is up'),
 ('API-02','BevSupply','GET','/api/products?limit=5',None,200,'Product list returned'),
 ('API-03','BevSupply','GET','/api/categories',None,200,'Category list returned'),
 ('API-04','BevSupply','POST','/api/auth/login',{'email':'qa.nobody@example.com','password':'WrongPass123!'},401,'Wrong credentials rejected with 401 and a clear message'),
 ('API-05','BevSupply','POST','/api/auth/login',{'email':'not-an-email'},400,'Invalid body rejected with 400 validation error'),
 ('API-06','BevSupply','GET','/api/auth/me',None,401,'No token → 401'),
 ('API-07','BevSupply','POST','/api/payments/checkout-session',{},401,'Payment session without login → 401'),
 ('API-08','BevSupply','POST','/api/coupons/validate',{'code':'FAKECODE','subtotal':3},'4xx','Unknown coupon rejected'),
 ('API-09','TaskFlow','GET','/api/health',None,200,'Service and database are up'),
 ('API-10','TaskFlow','GET','/api/search?q=test',None,401,'Search without a session → 401'),
 ('API-11','TaskFlow','GET','/api/notifications',None,401,'Notifications without a session → 401'),
]
out=[]
for cid,app,m,path,body,exp,desc in cases:
    url=(B if app=='BevSupply' else T)+path
    data=json.dumps(body).encode() if body is not None else (b'{}' if m=='POST' else None)
    req=urllib.request.Request(url,data=data,method=m,headers={'content-type':'application/json'})
    try:
        r=urllib.request.urlopen(req,timeout=90,context=ctx); s=r.status; txt=r.read().decode(errors='replace')
    except urllib.error.HTTPError as e: s=e.code; txt=e.read().decode(errors='replace')
    txt=' '.join(txt.split())[:140]
    ok = (400<=s<500) if exp=='4xx' else s==exp
    out.append(dict(id=cid,app=app,method=m,path=path,expected=str(exp),status=s,body=txt,desc=desc,result='PASS' if ok else 'FAIL'))
    print('PASS' if ok else 'FAIL',cid,m,path,'exp',exp,'got',s,txt[:90])
json.dump(out,open('api.json','w'),indent=1)
