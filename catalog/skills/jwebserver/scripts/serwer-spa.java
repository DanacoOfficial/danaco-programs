// skill: jwebserver
// danaco-id: danaco-id-1086
// program: jwebserver
// plik: scripts/serwer-spa.java
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;

public class SerwerSpa {
    private static final Map<String, String> TYPY = Map.ofEntries(
        Map.entry("html", "text/html; charset=utf-8"),
        Map.entry("css", "text/css; charset=utf-8"),
        Map.entry("js", "text/javascript; charset=utf-8"),
        Map.entry("mjs", "text/javascript; charset=utf-8"),
        Map.entry("json", "application/json; charset=utf-8"),
        Map.entry("map", "application/json; charset=utf-8"),
        Map.entry("txt", "text/plain; charset=utf-8"),
        Map.entry("svg", "image/svg+xml"),
        Map.entry("png", "image/png"),
        Map.entry("jpg", "image/jpeg"),
        Map.entry("webp", "image/webp"),
        Map.entry("woff2", "font/woff2"),
        Map.entry("wasm", "application/wasm"));

    public static void main(String[] args) throws IOException {
        if (args.length < 2) {
            System.err.println("Użycie: java serwer-spa.java <katalog bezwzględny> <port> [adres]");
            System.exit(2);
        }
        Path korzen = Path.of(args[0]).toRealPath();
        int port = Integer.parseInt(args[1]);
        InetAddress adres = InetAddress.getByName(args.length > 2 ? args[2] : "127.0.0.1");
        HttpServer serwer = HttpServer.create(new InetSocketAddress(adres, port), 0);
        serwer.createContext("/", wymiana -> obsluz(wymiana, korzen));
        serwer.start();
        System.out.println("Serwuję " + korzen + " na http://" + adres.getHostAddress() + ":" + port + "/");
    }

    private static void obsluz(HttpExchange wymiana, Path korzen) throws IOException {
        try (wymiana) {
            String metoda = wymiana.getRequestMethod();
            if (!metoda.equals("GET") && !metoda.equals("HEAD")) {
                wymiana.getResponseHeaders().add("Allow", "GET, HEAD");
                wymiana.sendResponseHeaders(405, -1);
                return;
            }
            Path plik = korzen.resolve("." + wymiana.getRequestURI().getPath()).normalize();
            if (!plik.startsWith(korzen)) {
                wymiana.sendResponseHeaders(404, -1);
                return;
            }
            if (Files.isDirectory(plik)) {
                plik = plik.resolve("index.html");
            }
            if (!Files.isRegularFile(plik)) {
                boolean trasaKlienta = !plik.getFileName().toString().contains(".");
                plik = trasaKlienta ? korzen.resolve("index.html") : null;
            }
            if (plik == null || !Files.isRegularFile(plik)) {
                wymiana.sendResponseHeaders(404, -1);
                return;
            }
            String nazwa = plik.getFileName().toString();
            String rozszerzenie = nazwa.substring(nazwa.lastIndexOf('.') + 1);
            wymiana.getResponseHeaders().add("Content-Type",
                TYPY.getOrDefault(rozszerzenie, "application/octet-stream"));
            long rozmiar = Files.size(plik);
            wymiana.sendResponseHeaders(200, metoda.equals("HEAD") ? -1 : rozmiar);
            if (metoda.equals("GET")) {
                Files.copy(plik, wymiana.getResponseBody());
            }
        }
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `jwebserver` · danaco-id-1086 · plik `scripts/serwer-spa.java`
