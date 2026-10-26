// skill: rmiregistry
// danaco-id: danaco-id-0850
// program: rmiregistry
// plik: assets/Usluga.java
import java.rmi.Remote;
import java.rmi.RemoteException;

public interface Usluga extends Remote {
    String powitaj(String kto) throws RemoteException;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `rmiregistry` · danaco-id-0850 · plik `assets/Usluga.java`
