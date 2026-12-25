// swift-tools-version: 6.0
import PackageDescription
import Foundation
let src = ProcessInfo.processInfo.environment["CVSRC"] ?? "../../../../PrestoCV/CVPDFExporter"
// The native renderer builds on a Mac only; elsewhere the tool writes the HTML.
#if os(macOS)
let native: [Target.Dependency] = [.product(name: "CVRenderingMacOS", package: "CVPDFExporter"),
                                   .product(name: "CVRenderingWebKitSupport", package: "CVPDFExporter")]
#else
let native: [Target.Dependency] = []
#endif
let package = Package(
    name: "printer",
    platforms: [.macOS("26.0")],
    dependencies: [.package(name: "CVPDFExporter", path: src)],
    targets: [.executableTarget(name: "printer", dependencies: [
        .product(name: "CVRendering", package: "CVPDFExporter"),
        .product(name: "CVBundledDesigns", package: "CVPDFExporter"),
        .product(name: "CVBundledHeadings", package: "CVPDFExporter"),
        .product(name: "CVDesignCatalog", package: "CVPDFExporter"),
        .product(name: "CVDocumentModel", package: "CVPDFExporter"),
    ] + native)]
)
