// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "Anatomorf",
    defaultLocalization: "cs",
    platforms: [
        .iOS(.v17),
        .macOS(.v14)
    ],
    products: [
        .library(
            name: "AnatomorfCore",
            targets: ["AnatomorfCore"]
        ),
        .library(
            name: "AnatomorfResources",
            targets: ["AnatomorfResources"]
        )
    ],
    targets: [
        .target(
            name: "AnatomorfResources",
            path: "Resources",
            exclude: [
                "Illustrations/SVG"
            ],
            sources: ["AnatomorfResources.swift"],
            resources: [
                .copy("AnatomyCatalog"),
                .copy("Illustrations"),
                .copy("AssetManifest"),
                .copy("Licenses")
            ]
        ),
        .target(
            name: "AnatomorfCore",
            dependencies: ["AnatomorfResources"],
            path: "Sources/AnatomorfCore"
        ),
        .testTarget(
            name: "AnatomorfCoreTests",
            dependencies: ["AnatomorfCore", "AnatomorfResources"],
            path: "Tests/AnatomorfCoreTests"
        )
    ]
)
