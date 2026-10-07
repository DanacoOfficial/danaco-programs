# Token JWT HS256 dla PostgREST bez biblioteki pyjwt. Uzycie: python3 jwt-hs256.py SUB [TTL_s] (sekret z pliku jwtsekret, 0600).
import hmac, hashlib, base64, json, sys, time
def b64(x): return base64.urlsafe_b64encode(x).rstrip(b'=').decode()
def token(sub, role='klient', ttl=3600, sekret=None):
    h=b64(json.dumps({'alg':'HS256','typ':'JWT'}).encode()); p=b64(json.dumps({'role':role,'sub':sub,'exp':int(time.time())+ttl}).encode())
    s=b64(hmac.new(sekret.encode(), f'{h}.{p}'.encode(), hashlib.sha256).digest()); return f'{h}.{p}.{s}'
if __name__=='__main__':
    print(token(sys.argv[1], ttl=int(sys.argv[2]) if len(sys.argv)>2 else 3600, sekret=open('jwtsekret').read().strip()))
