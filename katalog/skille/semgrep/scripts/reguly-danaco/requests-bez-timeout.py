import requests
# ruleid: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status")
# ruleid: danaco-requests-bez-timeout
requests.post("https://api.example.pl/zamowienie", json={"a": 1})
# ok: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status", timeout=5)
