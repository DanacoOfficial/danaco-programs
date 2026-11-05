# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Moduł próbny."""


def add(a, b):
    """Dodaje liczby."""
    return a + b


class Counter:
    def __init__(self):
        self.value = 0

    def increase(self):
        self.value += 1
        return self.value
