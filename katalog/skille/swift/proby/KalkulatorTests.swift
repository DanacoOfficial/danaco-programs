import Testing
@testable import Sklep

@Test func rabat10Procent() {
    #expect(Kalkulator.cenaZRabatem(100, procent: 10) == 90.0)
}

@Test func rabatZly() {
    #expect(Kalkulator.cenaZRabatem(100, procent: 10) == 999.0)
}
