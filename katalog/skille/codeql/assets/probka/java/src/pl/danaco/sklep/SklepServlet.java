// skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/probka/java/src/pl/danaco/sklep/SklepServlet.java
package pl.danaco.sklep;

import java.io.File;
import java.io.ObjectInputStream;
import java.nio.file.Files;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.Statement;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

public class SklepServlet extends HttpServlet {
    private static final File KATALOG_PLIKOW = new File("/srv/sklep/pliki");
    private Connection polaczenie;

    @Override
    protected void doGet(HttpServletRequest zadanie, HttpServletResponse odpowiedz) throws Exception {
        String nazwa = zadanie.getParameter("nazwa");
        Statement instrukcja = polaczenie.createStatement();
        instrukcja.executeQuery("SELECT * FROM produkty WHERE nazwa = '" + nazwa + "'"); // [V:sqli]

        PreparedStatement przygotowana = polaczenie.prepareStatement("SELECT * FROM produkty WHERE nazwa = ?");
        przygotowana.setString(1, nazwa);
        przygotowana.executeQuery(); // [S:sqli]

        byte[] dane = Files.readAllBytes(new File(KATALOG_PLIKOW, nazwa).toPath()); // [V:sciezka]
        odpowiedz.getWriter().println(dane.length);

        File cel = new File(KATALOG_PLIKOW, nazwa).getCanonicalFile();
        if (!cel.getPath().startsWith(KATALOG_PLIKOW.getPath() + File.separator)) {
            throw new IllegalArgumentException("nieprawidlowa nazwa");
        }
        odpowiedz.getWriter().println(Files.size(cel.toPath())); // [S:sciezka]

        odpowiedz.getWriter().println("<h1>Witaj, " + zadanie.getParameter("imie") + "</h1>"); // [V:xss]
        odpowiedz.getWriter().println("<h1>Witaj, " + zadanie.getParameter("imie").length() + "</h1>"); // [S:xss]
    }

    @Override
    protected void doPost(HttpServletRequest zadanie, HttpServletResponse odpowiedz) throws Exception {
        ObjectInputStream strumien = new ObjectInputStream(zadanie.getInputStream());
        strumien.readObject(); // [V:deserializacja]
        odpowiedz.getWriter().println("przyjeto");
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `codeql` · danaco-id-0059 · plik `assets/probka/java/src/pl/danaco/sklep/SklepServlet.java`
