import os
from flask import Flask
app = Flask(__name__)

# ruleid: danaco-sekret-w-kodzie
app.secret_key = "tajny-klucz-produkcja-2026"
# ruleid: danaco-sekret-w-kodzie
app.config["SECRET_KEY"] = "inny-tajny-klucz-123"
# ruleid: danaco-sekret-w-kodzie
HASLO_BAZY = "Haslo-Do-Bazy-1"
# ok: danaco-sekret-w-kodzie
HASLO_BAZY = os.environ["HASLO_BAZY"]
# ok: danaco-sekret-w-kodzie
TOKEN_NAGLOWEK = "Bearer"
# ok: danaco-sekret-w-kodzie
NAZWA_SKLEPU = "Sklep Danaco sp. z o.o."
