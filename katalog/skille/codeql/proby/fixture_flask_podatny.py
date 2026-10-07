import os
from flask import Flask, request

app = Flask(__name__)

@app.route('/uruchom')
def uruchom():
    nazwa_pliku = request.args.get('plik')
    os.system('cat ' + nazwa_pliku)
    return 'ok'
