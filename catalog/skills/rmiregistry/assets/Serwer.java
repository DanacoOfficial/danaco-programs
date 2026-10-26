// skill: rmiregistry
// danaco-id: danaco-id-0850
// program: rmiregistry
// plik: assets/Serwer.java
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.rmi.server.UnicastRemoteObject;

public class Serwer implements Usluga {
    public String powitaj(String kto) {
        return "Witaj, " + kto + "!";
    }

    public static void main(String[] argumenty) throws Exception {
        int port = Integer.parseInt(argumenty[0]);
        Usluga zdalna = (Usluga) UnicastRemoteObject.exportObject(new Serwer(), 0);
        Registry rejestr = LocateRegistry.getRegistry("127.0.0.1", port);
        rejestr.rebind("Usluga", zdalna);
        System.out.println("zarejestrowano: " + String.join(",", rejestr.list()));
        Thread.sleep(Long.parseLong(argumenty[1]) * 1000);
        System.exit(0);
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `rmiregistry` · danaco-id-0850 · plik `assets/Serwer.java`
