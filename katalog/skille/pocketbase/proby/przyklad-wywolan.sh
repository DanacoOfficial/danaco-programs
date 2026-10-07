pocketbase --dir ./dane superuser create admin@danaco.local HasloTestowe123
pocketbase --dir ./dane serve --http=127.0.0.1:18090 &
curl -s http://127.0.0.1:18090/api/health
TOKEN=$(curl -s -X POST http://127.0.0.1:18090/api/collections/_superusers/auth-with-password \
  -H "Content-Type: application/json" \
  -d '{"identity":"admin@danaco.local","password":"HasloTestowe123"}' | python3 -c "import json,sys;print(json.load(sys.stdin)['token'])")
curl -s -X POST http://127.0.0.1:18090/api/collections -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"zadania","type":"base","fields":[{"name":"tytul","type":"text","required":true}]}'
