def buduj_liste():
    dane = [i * i for i in range(500000)]
    return dane

def main():
    wynik = buduj_liste()
    print(len(wynik))

if __name__ == "__main__":
    main()
