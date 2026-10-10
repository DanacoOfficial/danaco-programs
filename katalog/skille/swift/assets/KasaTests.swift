// skill: swift · danaco-id-0894 · program: swift · plik: assets/KasaTests.swift
import Testing
@testable import Kasa

@Test func sumaGroszy() throws {
  #expect(try suma([Pozycja(nazwa: "a", groszy: 199), Pozycja(nazwa: "b", groszy: 1)]) == 200)
}

@Test func ujemnaRzuca() {
  #expect(throws: BladKasy.ujemnaKwota("zwrot")) { try suma([Pozycja(nazwa: "zwrot", groszy: -5)]) }
}

@Test(arguments: [0, 1, 99]) func pojedyncza(g: Int) throws {
  #expect(try suma([Pozycja(nazwa: "x", groszy: g)]) == g)
}

@Test func celowoZly() throws {
  #expect(try suma([]) == 1)
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
