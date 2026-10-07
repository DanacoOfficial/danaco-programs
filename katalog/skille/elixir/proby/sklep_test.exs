defmodule SklepTest do
  use ExUnit.Case

  test "rabat 10% ze 100 daje 90.0" do
    assert Sklep.cena_z_rabatem(100, 10) == 90.0
  end

  test "podsumowanie pozycji" do
    assert Sklep.podsumuj([{"kubek", 39.9}, {"koszulka", 79.0}]) == 118.9
  end
end
