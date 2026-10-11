// skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/probka/java/stub/javax/servlet/ServletRequest.java
package javax.servlet;

import java.io.IOException;
import java.io.InputStream;

public interface ServletRequest {
    String getParameter(String nazwa);

    InputStream getInputStream() throws IOException;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `codeql` · danaco-id-0059 · plik `assets/probka/java/stub/javax/servlet/ServletRequest.java`
