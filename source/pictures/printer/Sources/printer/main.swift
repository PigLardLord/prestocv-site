import Foundation
import CVRendering
import CVBundledDesigns
import CVBundledHeadings
import CVDesignCatalog
import CVDocumentModel
#if os(macOS)
import AppKit
import CVRenderingMacOS
import CVRenderingWebKitSupport
#endif

// printer <out dir> <document.json>...: each document in every bundled design, as the app renders it. A Mac writes the
// PDFs with the app's own renderer; Linux writes the HTML.
@MainActor func run() async throws {
    let out = CommandLine.arguments[1]
    let designs = try await BundleDesignSource().bundledPackages().map { ($0.name, try DesignPackageValidator().validate($0.data)) }
    #if os(macOS)
    let renderer = MacPDFRenderer(rules: try await SecureWebViewConfiguration.compileRules())
    #endif
    for path in CommandLine.arguments.dropFirst(2) {
        let url = URL(fileURLWithPath: path)
        let document = try JSONDecoder().decode(CVDocument.self, from: Data(contentsOf: url))
        let headings = try HeadingsCatalog(source: BundleHeadingTableSource()).headings(for: document.language)
        for (name, design) in designs {
            let stem = "\(out)/\(url.deletingPathExtension().lastPathComponent)-\(name)"
            let html = DocumentHTMLBuilder().render(document, stylesheet: design.stylesheet, palette: design.manifest.defaultPalette.palette,
                                                    fonts: design.manifest.defaultFonts, headings: headings).html
            #if os(macOS)
            let pdf = try await renderer.render(html: html, page: .a4)
            try pdf.data.write(to: URL(fileURLWithPath: stem + ".pdf"))
            print(stem, "pages", pdf.pageCount, "truncated", pdf.truncated)
            #else
            try html.write(toFile: stem + ".html", atomically: true, encoding: .utf8)
            print(stem)
            #endif
        }
    }
}

#if os(macOS)
_ = NSApplication.shared
Task { @MainActor in
    do { try await run(); exit(0) } catch { print("FAILED", error); exit(1) }
}
RunLoop.main.run()
#else
try await run()
#endif
