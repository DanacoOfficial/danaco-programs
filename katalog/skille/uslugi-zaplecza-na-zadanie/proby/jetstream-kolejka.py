# Kolejka zadan NATS JetStream surowym protokolem (bez nats-py): strumien workqueue, konsument trwaly z ack.
# Sprawdzone 02.10.2026 z nats-server -a 127.0.0.1 -p 13154 -js -sd KATALOG (zmien port na swoj).
import socket, json, time, uuid
s=socket.create_connection(('127.0.0.1',13154)); f=s.makefile('rb')
f.readline(); s.sendall(b'CONNECT {"verbose":false,"headers":true,"no_responders":true}\r\nPING\r\n'); f.readline()
skrzynka='_INBOX.'+uuid.uuid4().hex; s.sendall(f'SUB {skrzynka}.* 1\r\n'.encode())
def czytaj(timeout=3):
    s.settimeout(timeout)
    while True:
        l=f.readline().decode().strip()
        if l=='PING': s.sendall(b'PONG\r\n'); continue
        if l.startswith('MSG'):
            cz=l.split(); n=int(cz[-1]); dane=f.read(n); f.read(2); return cz[1], (cz[3] if len(cz)==5 else None), dane.decode()
        if l.startswith('HMSG'):
            cz=l.split(); hl, n=int(cz[-2]), int(cz[-1]); dane=f.read(n); f.read(2); return cz[1], (cz[3] if len(cz)==6 else None), dane.decode()
def zadaj(temat, tresc=''):
    r=f'{skrzynka}.{uuid.uuid4().hex[:6]}'; b=tresc.encode(); s.sendall(f'PUB {temat} {r} {len(b)}\r\n'.encode()+b+b'\r\n'); return json.loads(czytaj()[2])
print('strumien', zadaj('$JS.API.STREAM.CREATE.ZADANIA', json.dumps({'name':'ZADANIA','subjects':['zadania.>'],'retention':'workqueue','storage':'file','max_age':86400*10**9})).get('config',{}).get('retention'))
for i in range(3): print(' pub', zadaj(f'zadania.faktury', json.dumps({'nr':i})).get('seq'))
print('konsument', zadaj('$JS.API.CONSUMER.CREATE.ZADANIA.pracownik', json.dumps({'stream_name':'ZADANIA','config':{'durable_name':'pracownik','ack_policy':'explicit','ack_wait':2*10**9,'max_deliver':3}})).get('name'))
def pobierz():
    r=f'{skrzynka}.p{uuid.uuid4().hex[:4]}'; s.sendall(f'PUB $JS.API.CONSUMER.MSG.NEXT.ZADANIA.pracownik {r} 0\r\n\r\n'.encode()); return czytaj()
t,ack,d=pobierz(); print('odebrane 1:', d); s.sendall(f'PUB {ack} 0\r\n\r\n'.encode())
t,ack,d=pobierz(); print('odebrane 2 (bez ack):', d)
time.sleep(2.5)
t,ack2,d=pobierz(); print('po ack_wait ponownie:', d, '| licznik dostarczen w ack:', ack2.split('.')[5] if ack2 else None); s.sendall(f'PUB {ack2} 0\r\n\r\n'.encode())
t,ack,d=pobierz(); print('odebrane 3:', d); s.sendall(f'PUB {ack} 0\r\n\r\n'.encode()); time.sleep(0.3)
print('stan', {k:v for k,v in zadaj('$JS.API.STREAM.INFO.ZADANIA')['state'].items() if k in ('messages','first_seq','last_seq')})
