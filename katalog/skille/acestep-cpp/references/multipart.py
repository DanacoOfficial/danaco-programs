# multipart.py ODPOWIEDZ NAGLOWKI KATALOG – rozpakowanie odpowiedzi multipart/mixed z /synth (audio + latent)
import email, sys, os
naglowki = open(sys.argv[2], encoding="latin-1").read()
typ = [l.split(":", 1)[1].strip() for l in naglowki.splitlines() if l.lower().startswith("content-type:")][-1]
wiad = email.message_from_bytes(b"Content-Type: " + typ.encode() + b"\r\n\r\n" + open(sys.argv[1], "rb").read())
os.makedirs(sys.argv[3], exist_ok=True)
for i, cz in enumerate(wiad.walk()):
    if cz.is_multipart(): continue
    t = cz.get_content_type(); dane = cz.get_payload(decode=True)
    roz = {"audio/mpeg": "mp3", "audio/wav": "wav", "audio/x-wav": "wav"}.get(t, "bin")
    p = os.path.join(sys.argv[3], f"czesc{i}.{roz}"); open(p, "wb").write(dane); print(p, t, len(dane))
