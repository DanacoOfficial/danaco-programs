// skill: swift · danaco-id-0894 · program: swift · plik: assets/Kasa.swift
public enum BladKasy: Error, Equatable { case ujemnaKwota(String) }

public struct Pozycja: Sendable {
  public let nazwa: String
  public let groszy: Int
  public init(nazwa: String, groszy: Int) { self.nazwa = nazwa; self.groszy = groszy }
}

public func suma(_ p: [Pozycja]) throws -> Int {
  try p.reduce(0) { acc, x in
    guard x.groszy >= 0 else { throw BladKasy.ujemnaKwota(x.nazwa) }
    return acc + x.groszy
  }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
