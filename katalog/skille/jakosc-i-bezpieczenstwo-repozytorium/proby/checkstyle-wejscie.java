package pl.danaco.przyklad;

public class Faktura{
    public int Numer_Faktury;
    private String klient;

    public Faktura(int n,String k){
        Numer_Faktury=n;
        klient = k;
    }

    public String opisz()
    {
        return "Faktura " + Numer_Faktury + " dla " + klient;
    }
}
