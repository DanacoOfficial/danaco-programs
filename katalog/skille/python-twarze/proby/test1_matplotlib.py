import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
x = np.linspace(0, 10, 100)
plt.figure(figsize=(4,3))
plt.plot(x, np.sin(x))
plt.title("Test wykresu")
plt.savefig("wykres.png", dpi=80)
print("zapisano wykres.png")
