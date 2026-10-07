import time

def licz_kwadraty(n):
    return sum(i*i for i in range(n))

def petla_glowna():
    suma = 0
    for _ in range(40):
        suma += licz_kwadraty(300000)
        time.sleep(0.05)
    print("gotowe", suma)

if __name__ == "__main__":
    petla_glowna()
