// swift-tools-version: 6.1
import PackageDescription

let package = Package(
    name: "Sklep",
    targets: [
        .executableTarget(name: "Sklep"),
        .testTarget(name: "SklepTests", dependencies: ["Sklep"]),
    ]
)
