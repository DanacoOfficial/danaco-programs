// skill: rmiregistry
// danaco-id: danaco-id-0850
// program: rmiregistry
// plik: assets/Klient.java
import java.rmi.registry.LocateRegistry;

public class Klient {
    public static void main(String[] argumenty) throws Exception {
        int port = Integer.parseInt(argumenty[0]);
        Usluga usluga = (Usluga) LocateRegistry.getRegistry("127.0.0.1", port).lookup("Usluga");
        System.out.println(usluga.powitaj(argumenty[1]));
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `rmiregistry` · danaco-id-0850 · plik `assets/Klient.java`
