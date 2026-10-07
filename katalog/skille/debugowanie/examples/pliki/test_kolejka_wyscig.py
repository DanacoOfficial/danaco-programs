import os, random, threading

def test_licznik_watkow():
    # błąd: inkrementacja bez blokady; „sleep(0)” w środku zwiększa okno wyścigu
    random.seed(int(os.environ.get("ZIARNO", "0")))
    licznik = {"n": 0}
    def dodaj():
        for _ in range(200):
            v = licznik["n"]
            if random.random() < 0.00005:
                threading.Event().wait(0.0005)
            licznik["n"] = v + 1
    w = [threading.Thread(target=dodaj) for _ in range(4)]
    [t.start() for t in w]; [t.join() for t in w]
    assert licznik["n"] == 800
