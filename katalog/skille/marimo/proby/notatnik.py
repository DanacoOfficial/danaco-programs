import marimo

app = marimo.App()

@app.cell
def __():
    import marimo as mo
    return (mo,)

@app.cell
def __(mo):
    mo.md("# Analiza Danaco")
    return

@app.cell
def __():
    x = 5
    y = 10
    suma = x + y
    suma
    return (suma, x, y)

if __name__ == "__main__":
    app.run()
