from hypothesis import given, strategies as st

def moj_abs(x):
    # celowy blad: zle dziala dla najmniejszej wartosci int
    if x == -2**31:
        return x
    return x if x >= 0 else -x

@given(st.integers(min_value=-2**31, max_value=2**31-1))
def test_abs_zawsze_nieujemny(x):
    wynik = moj_abs(x)
    assert wynik >= 0, f"abs({x}) = {wynik}, powinno byc >=0"

if __name__ == "__main__":
    test_abs_zawsze_nieujemny()
