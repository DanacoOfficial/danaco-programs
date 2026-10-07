public class FuzzTarget {
    public static void fuzzerTestOneInput(byte[] data) {
        if (data.length >= 4 && data[0]=='B' && data[1]=='O' && data[2]=='O' && data[3]=='M') {
            throw new RuntimeException("Znaleziono usterke testowa: sygnatura BOOM w danych wejsciowych");
        }
    }
}
