public struct Kalkulator {
    public static func cenaZRabatem(_ cena: Double, procent: Double) -> Double {
        (cena * (1 - procent / 100) * 100).rounded() / 100
    }
}
