cache = []

def przetworz_partie(n):
    partia = [str(i) * 10 for i in range(n)]
    cache.append(partia)  # nigdy nie czyszczone - narasta z kazdym wywolaniem
    return len(partia)

def main():
    for _ in range(20):
        przetworz_partie(5000)
    print("cache ma", len(cache), "partii")

if __name__ == "__main__":
    main()
