// skill: netcoredbg
// danaco-id: danaco-id-0793
// program: netcoredbg
// plik: assets/Program.cs
using System;

namespace Kalkulator
{
    class Program
    {
        static decimal Netto(decimal brutto, decimal stawkaVat)
        {
            decimal netto = brutto / (1 + stawkaVat);
            return Math.Round(netto, 2);
        }

        static void Main(string[] args)
        {
            decimal brutto = 123.00m;
            decimal stawka = 0.23m;
            decimal wynik = Netto(brutto, stawka);
            Console.WriteLine($"Netto: {wynik}");
        }
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `netcoredbg` · danaco-id-0793 · plik `assets/Program.cs`
