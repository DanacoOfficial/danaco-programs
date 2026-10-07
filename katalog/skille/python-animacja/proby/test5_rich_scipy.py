from rich.console import Console
import scipy, networkx as nx
console = Console()
console.print("[bold magenta]Test środowiska manim[/bold magenta]: scipy", scipy.__version__, "networkx", nx.__version__)
g = nx.cycle_graph(5)
print("liczba wezlow:", g.number_of_nodes(), "polaczony:", nx.is_connected(g))
