// Merge PDFs with Apple PDFKit, keeping link annotations (the macOS "join" tool drops them).
// Usage: swift scripts/pdf_zusammenfuegen.swift out.pdf in1.pdf in2.pdf ...
import PDFKit

let args = CommandLine.arguments
let out = PDFDocument()
for path in args[2...] {
    guard let doc = PDFDocument(url: URL(fileURLWithPath: path)) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    for i in 0..<doc.pageCount {
        if let page = doc.page(at: i) { out.insert(page, at: out.pageCount) }
    }
}
if !out.write(to: URL(fileURLWithPath: args[1])) { fputs("cannot write \(args[1])\n", stderr); exit(1) }
print("\(out.pageCount) pages")
