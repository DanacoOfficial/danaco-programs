defmodule Sklep do
  @moduledoc "Prosta logika sklepu - fixtura demonstracyjna."

  def cena_z_rabatem(cena, procent) when procent >= 0 and procent <= 100 do
    Float.round(cena * (1 - procent / 100), 2)
  end

  def podsumuj(pozycje) do
    total = Enum.reduce(pozycje, 0, fn {_nazwa, cena}, acc -> acc + cena end)
    IO.inspect(total, label: "suma debugowa")
    total
  end
end
