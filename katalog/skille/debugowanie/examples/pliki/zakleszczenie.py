import threading, time
konto_a, konto_b = threading.Lock(), threading.Lock()
def przelew(pierwsza, druga, nazwa):
    with pierwsza:
        time.sleep(0.1)          # okno wyścigu
        with druga:
            print(nazwa, "ok")
t1 = threading.Thread(target=przelew, args=(konto_a, konto_b, "A→B"))
t2 = threading.Thread(target=przelew, args=(konto_b, konto_a, "B→A"))
t1.start(); t2.start(); t1.join(); t2.join()
