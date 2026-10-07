import requests, time, sys
n = int(sys.argv[1]); s = requests.Session(); t = time.perf_counter()
for _ in range(n): s.get(f"http://127.0.0.1:{sys.argv[2] if len(sys.argv) > 2 else 14103}/zdrowie").raise_for_status()
print(f"{n} żądań: {(time.perf_counter()-t)/n*1000:.3f} ms/żądanie")
