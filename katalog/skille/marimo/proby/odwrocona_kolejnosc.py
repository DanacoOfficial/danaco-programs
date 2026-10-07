import marimo
app = marimo.App()

@app.cell
def __(suma):
    wynik_koncowy = suma * 2
    print("Wynik koncowy (komorka NAPISANA JAKO PIERWSZA w pliku):", wynik_koncowy)
    return (wynik_koncowy,)

@app.cell
def __():
    x = 5
    y = 10
    suma = x + y
    print("Suma (komorka NAPISANA JAKO DRUGA w pliku):", suma)
    return (suma, x, y)

if __name__ == "__main__":
    app.run()
