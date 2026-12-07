// Gera a máscara de pessoa de cada imagem com o Vision (recorte nativo do macOS).
import Foundation
import Vision
import CoreImage

let args = CommandLine.arguments
let outDir = args[1]
let ctx = CIContext()
for path in args.dropFirst(2) {
    let name = URL(fileURLWithPath: path).deletingPathExtension().lastPathComponent
    let handler = VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:])
    let fg = VNGenerateForegroundInstanceMaskRequest()
    do {
        try handler.perform([fg])
        guard let result = fg.results?.first else { print(name, "sem resultado"); continue }
        for i in result.allInstances {
            let buf = try result.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: handler)
            let img = CIImage(cvPixelBuffer: buf)
            let url = URL(fileURLWithPath: "\(outDir)/\(name)-mask\(i).png")
            try ctx.writePNGRepresentation(of: img, to: url, format: .L8, colorSpace: CGColorSpace(name: CGColorSpace.linearGray)!)
        }
        print(name, "instâncias:", result.allInstances.count)
    } catch { print(name, error) }
}
