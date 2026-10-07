import gdb
gdb.execute("break poziom")
gdb.execute("run")
val = gdb.parse_and_eval("n")
print(f"PYTHON_GDB: wartosc n przy pierwszym wywolaniu = {val}")
gdb.execute("continue")
gdb.execute("continue")
val2 = gdb.parse_and_eval("n")
print(f"PYTHON_GDB: wartosc n po dwoch continue = {val2}")
