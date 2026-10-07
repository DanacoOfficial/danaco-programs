from hypothesis import given, strategies as st

def dodaj(a, b):
    return a + b

@given(st.integers(), st.integers())
def test_przemiennosc(a, b):
    assert dodaj(a, b) == dodaj(b, a)

if __name__ == "__main__":
    test_przemiennosc()
    print("WSZYSTKIE PRZYKLADY OK")
