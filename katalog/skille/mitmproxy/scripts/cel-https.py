# skill: mitmproxy · danaco-id: danaco-id-0072 · program: mitmproxy · plik: scripts/cel-https.py
import argparse
import http.server
import os
import ssl


def zbuduj_parser():
    parser = argparse.ArgumentParser(
        description="Lokalny cel HTTPS serwujący pliki z katalogu, do prób pośrednika."
    )
    parser.add_argument("port", type=int, help="port nasłuchu na 127.0.0.1")
    parser.add_argument("certyfikat", help="plik certyfikatu PEM")
    parser.add_argument("klucz", help="plik klucza prywatnego PEM")
    parser.add_argument("--katalog", default=".", help="katalog z serwowanymi plikami")
    return parser


def main():
    argumenty = zbuduj_parser().parse_args()
    os.chdir(argumenty.katalog)
    serwer = http.server.ThreadingHTTPServer(
        ("127.0.0.1", argumenty.port), http.server.SimpleHTTPRequestHandler
    )
    kontekst = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    kontekst.load_cert_chain(argumenty.certyfikat, argumenty.klucz)
    serwer.socket = kontekst.wrap_socket(serwer.socket, server_side=True)
    serwer.serve_forever()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmproxy` · danaco-id-0072 · plik `scripts/cel-https.py`
