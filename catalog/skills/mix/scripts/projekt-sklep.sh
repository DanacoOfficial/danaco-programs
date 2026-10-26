#!/bin/sh
# skill: mix
# danaco-id: danaco-id-0786
# program: mix
# plik: scripts/projekt-sklep.sh
# Zakłada w bieżącym katalogu projekt Mix „sklep”: moduł z doctestem, strażnikiem i funkcją bez testu
# (pokrycie poniżej progu) oraz test ExUnit sprawdzający błąd FunctionClauseError.
set -eu
mix new sklep < /dev/null > /dev/null
cat > sklep/lib/sklep.ex <<'EX'
defmodule Sklep do
  @moduledoc "Ceny i rabaty."

  @doc """
  Cena po rabacie w groszach.

      iex> Sklep.cena_z_rabatem(1000, 10)
      900
  """
  @spec cena_z_rabatem(non_neg_integer(), 0..100) :: non_neg_integer()
  def cena_z_rabatem(cena, rabat) when rabat in 0..100, do: div(cena * (100 - rabat), 100)

  def kategoria(cena) when cena > 10_000, do: :droga
  def kategoria(cena) when cena > 1_000, do: :srednia
  def kategoria(_), do: :tania
end
EX
cat > sklep/test/sklep_test.exs <<'EX'
defmodule SklepTest do
  use ExUnit.Case, async: true
  doctest Sklep

  test "rabat spoza zakresu" do
    assert_raise FunctionClauseError, fn -> Sklep.cena_z_rabatem(1000, 150) end
  end
end
EX
echo "utworzono projekt sklep/"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mix` · danaco-id-0786 · plik `scripts/projekt-sklep.sh`
