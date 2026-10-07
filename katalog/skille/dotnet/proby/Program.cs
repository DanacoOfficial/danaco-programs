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
