export MEILI_MASTER_KEY="klucz-testowy"
meilisearch --http-addr 127.0.0.1:17700 --db-path ./dane --no-analytics --env development &
curl -s http://127.0.0.1:17700/health
curl -s -X POST http://127.0.0.1:17700/indexes -H "Authorization: Bearer $MEILI_MASTER_KEY" \
  -H "Content-Type: application/json" -d '{"uid":"produkty","primaryKey":"id"}'
