import CoreGraphics
import Foundation

public enum SVGPathParser {
    /// Parses a standard SVG path `d` attribute into an immutable `CGPath`.
    /// Supports M/m, L/l, H/h, V/v, C/c, S/s, Q/q, T/t, A/a, Z/z and compound subpaths.
    public static func parse(_ pathData: String, transform: String? = nil) -> CGPath {
        let path = CGMutablePath()
        var scanner = TokenScanner(pathData)

        var current = CGPoint.zero
        var subpathStart = CGPoint.zero
        var lastCubicControl: CGPoint?
        var lastQuadControl: CGPoint?
        var activeCommand: Character?

        while !scanner.advancePastDelimitersIsAtEnd() {
            if let cmd = scanner.scanCommand() {
                activeCommand = cmd
            }
            guard let command = activeCommand else { break }

            switch command {
            case "M", "m":
                guard let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let target = command == "m"
                    ? CGPoint(x: current.x + x, y: current.y + y)
                    : CGPoint(x: x, y: y)
                path.move(to: target)
                current = target
                subpathStart = target
                lastCubicControl = nil
                lastQuadControl = nil
                // Subsequent coordinate pairs after M/m are treated as implicit L/l
                activeCommand = (command == "m") ? "l" : "L"

            case "L", "l":
                guard let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let target = command == "l"
                    ? CGPoint(x: current.x + x, y: current.y + y)
                    : CGPoint(x: x, y: y)
                path.addLine(to: target)
                current = target
                lastCubicControl = nil
                lastQuadControl = nil

            case "H", "h":
                guard let x = scanner.scanNumber() else { break }
                let target = CGPoint(x: command == "h" ? current.x + x : x, y: current.y)
                path.addLine(to: target)
                current = target
                lastCubicControl = nil
                lastQuadControl = nil

            case "V", "v":
                guard let y = scanner.scanNumber() else { break }
                let target = CGPoint(x: current.x, y: command == "v" ? current.y + y : y)
                path.addLine(to: target)
                current = target
                lastCubicControl = nil
                lastQuadControl = nil

            case "C", "c":
                guard let x1 = scanner.scanNumber(), let y1 = scanner.scanNumber(),
                      let x2 = scanner.scanNumber(), let y2 = scanner.scanNumber(),
                      let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let isRel = command == "c"
                let cp1 = CGPoint(x: isRel ? current.x + x1 : x1, y: isRel ? current.y + y1 : y1)
                let cp2 = CGPoint(x: isRel ? current.x + x2 : x2, y: isRel ? current.y + y2 : y2)
                let end = CGPoint(x: isRel ? current.x + x : x, y: isRel ? current.y + y : y)
                path.addCurve(to: end, control1: cp1, control2: cp2)
                current = end
                lastCubicControl = cp2
                lastQuadControl = nil

            case "S", "s":
                guard let x2 = scanner.scanNumber(), let y2 = scanner.scanNumber(),
                      let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let isRel = command == "s"
                let cp1: CGPoint
                if let prev = lastCubicControl {
                    cp1 = CGPoint(x: 2 * current.x - prev.x, y: 2 * current.y - prev.y)
                } else {
                    cp1 = current
                }
                let cp2 = CGPoint(x: isRel ? current.x + x2 : x2, y: isRel ? current.y + y2 : y2)
                let end = CGPoint(x: isRel ? current.x + x : x, y: isRel ? current.y + y : y)
                path.addCurve(to: end, control1: cp1, control2: cp2)
                current = end
                lastCubicControl = cp2
                lastQuadControl = nil

            case "Q", "q":
                guard let x1 = scanner.scanNumber(), let y1 = scanner.scanNumber(),
                      let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let isRel = command == "q"
                let cp = CGPoint(x: isRel ? current.x + x1 : x1, y: isRel ? current.y + y1 : y1)
                let end = CGPoint(x: isRel ? current.x + x : x, y: isRel ? current.y + y : y)
                path.addQuadCurve(to: end, control: cp)
                current = end
                lastQuadControl = cp
                lastCubicControl = nil

            case "T", "t":
                guard let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let isRel = command == "t"
                let cp: CGPoint
                if let prev = lastQuadControl {
                    cp = CGPoint(x: 2 * current.x - prev.x, y: 2 * current.y - prev.y)
                } else {
                    cp = current
                }
                let end = CGPoint(x: isRel ? current.x + x : x, y: isRel ? current.y + y : y)
                path.addQuadCurve(to: end, control: cp)
                current = end
                lastQuadControl = cp
                lastCubicControl = nil

            case "A", "a":
                guard let rx = scanner.scanNumber(), let ry = scanner.scanNumber(),
                      let rotation = scanner.scanNumber(),
                      let largeArcFlag = scanner.scanFlag(),
                      let sweepFlag = scanner.scanFlag(),
                      let x = scanner.scanNumber(), let y = scanner.scanNumber() else { break }
                let isRel = command == "a"
                let end = CGPoint(x: isRel ? current.x + x : x, y: isRel ? current.y + y : y)
                addSVGArc(
                    to: path,
                    from: current,
                    to: end,
                    rx: abs(rx),
                    ry: abs(ry),
                    xAxisRotationDegrees: rotation,
                    largeArc: largeArcFlag,
                    sweep: sweepFlag
                )
                current = end
                lastCubicControl = nil
                lastQuadControl = nil

            case "Z", "z":
                path.closeSubpath()
                current = subpathStart
                lastCubicControl = nil
                lastQuadControl = nil
                activeCommand = nil

            default:
                activeCommand = nil
            }
        }

        if let transformString = transform, !transformString.isEmpty {
            var affine = parseTransform(transformString)
            if let transformed = path.copy(using: &affine) {
                return transformed
            }
        }
        return path.copy() ?? path
    }

    /// Parses SVG `transform` attributes (`translate`, `scale`, `rotate`, `matrix`).
    public static func parseTransform(_ transform: String) -> CGAffineTransform {
        var result = CGAffineTransform.identity
        let pattern = #"([a-zA-Z]+)\s*\(([^)]*)\)"#
        guard let regex = try? NSRegularExpression(pattern: pattern) else { return result }
        let nsString = transform as NSString
        let matches = regex.matches(in: transform, range: NSRange(location: 0, length: nsString.length))

        for match in matches {
            guard match.numberOfRanges >= 3 else { continue }
            let op = nsString.substring(with: match.range(at: 1)).lowercased()
            let argsStr = nsString.substring(with: match.range(at: 2))
            let values = argsStr
                .split { $0 == "," || $0 == " " || $0 == "\t" || $0 == "\n" }
                .compactMap { Double($0) }

            var step = CGAffineTransform.identity
            switch op {
            case "translate":
                let tx = values.first ?? 0
                let ty = values.count > 1 ? values[1] : 0
                step = CGAffineTransform(translationX: tx, y: ty)
            case "scale":
                let sx = values.first ?? 1
                let sy = values.count > 1 ? values[1] : sx
                step = CGAffineTransform(scaleX: sx, y: sy)
            case "rotate":
                let angleRad = (values.first ?? 0) * .pi / 180.0
                if values.count >= 3 {
                    let cx = values[1]
                    let cy = values[2]
                    step = CGAffineTransform(translationX: cx, y: cy)
                        .rotated(by: angleRad)
                        .translatedBy(x: -cx, y: -cy)
                } else {
                    step = CGAffineTransform(rotationAngle: angleRad)
                }
            case "matrix":
                if values.count >= 6 {
                    step = CGAffineTransform(
                        a: values[0], b: values[1],
                        c: values[2], d: values[3],
                        tx: values[4], ty: values[5]
                    )
                }
            default:
                continue
            }
            result = step.concatenating(result)
        }
        return result
    }

    // MARK: - Elliptical Arc Conversion (W3C SVG F.6.5 / F.6.6)

    private static func addSVGArc(
        to path: CGMutablePath,
        from p1: CGPoint,
        to p2: CGPoint,
        rx rxIn: Double,
        ry ryIn: Double,
        xAxisRotationDegrees phiDeg: Double,
        largeArc: Bool,
        sweep: Bool
    ) {
        if p1 == p2 { return }
        if rxIn == 0 || ryIn == 0 {
            path.addLine(to: p2)
            return
        }

        let phi = phiDeg * .pi / 180.0
        let cosPhi = cos(phi)
        let sinPhi = sin(phi)

        let dx2 = (p1.x - p2.x) / 2.0
        let dy2 = (p1.y - p2.y) / 2.0
        let x1p = cosPhi * dx2 + sinPhi * dy2
        let y1p = -sinPhi * dx2 + cosPhi * dy2

        var rx = rxIn
        var ry = ryIn
        let lambda = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
        if lambda > 1.0 {
            let scale = sqrt(lambda)
            rx *= scale
            ry *= scale
        }

        let rxSq = rx * rx
        let rySq = ry * ry
        let x1pSq = x1p * x1p
        let y1pSq = y1p * y1p

        let num = max(0.0, rxSq * rySq - rxSq * y1pSq - rySq * x1pSq)
        let den = rxSq * y1pSq + rySq * x1pSq
        let coef = (largeArc == sweep ? -1.0 : 1.0) * (den > 1e-12 ? sqrt(num / den) : 0.0)
        let cxp = coef * ((rx * y1p) / ry)
        let cyp = coef * (-(ry * x1p) / rx)

        let cx = cosPhi * cxp - sinPhi * cyp + (p1.x + p2.x) / 2.0
        let cy = sinPhi * cxp + cosPhi * cyp + (p1.y + p2.y) / 2.0

        func angleBetween(_ ux: Double, _ uy: Double, _ vx: Double, _ vy: Double) -> Double {
            let dot = ux * vx + uy * vy
            let mag = sqrt((ux * ux + uy * uy) * (vx * vx + vy * vy))
            guard mag > 1e-12 else { return 0 }
            let clamped = max(-1.0, min(1.0, dot / mag))
            let sign = (ux * vy - uy * vx) < 0 ? -1.0 : 1.0
            return sign * acos(clamped)
        }

        let ux = (x1p - cxp) / rx
        let uy = (y1p - cyp) / ry
        let vx = (-x1p - cxp) / rx
        let vy = (-y1p - cyp) / ry

        let theta1 = angleBetween(1, 0, ux, uy)
        var dTheta = angleBetween(ux, uy, vx, vy)
        if !sweep && dTheta > 0 { dTheta -= 2 * .pi }
        if sweep && dTheta < 0 { dTheta += 2 * .pi }

        let segments = max(1, Int(ceil(abs(dTheta) / (.pi / 2.0))))
        let delta = dTheta / Double(segments)
        let alpha = (4.0 / 3.0) * tan(delta / 4.0)

        for i in 0..<segments {
            let t1 = theta1 + Double(i) * delta
            let t2 = t1 + delta

            let cos1 = cos(t1), sin1 = sin(t1)
            let cos2 = cos(t2), sin2 = sin(t2)

            let e1x = cos1 - alpha * sin1
            let e1y = sin1 + alpha * cos1
            let e2x = cos2 + alpha * sin2
            let e2y = sin2 - alpha * cos2

            func mapPoint(_ x: Double, _ y: Double) -> CGPoint {
                let px = rx * x
                let py = ry * y
                return CGPoint(
                    x: cosPhi * px - sinPhi * py + cx,
                    y: sinPhi * px + cosPhi * py + cy
                )
            }

            let cp1 = mapPoint(e1x, e1y)
            let cp2 = mapPoint(e2x, e2y)
            let endPt = mapPoint(cos2, sin2)
            path.addCurve(to: endPt, control1: cp1, control2: cp2)
        }
    }

    // MARK: - Fast Byte Scanner

    private struct TokenScanner {
        private let bytes: [UInt8]
        private var index: Int = 0

        init(_ string: String) {
            self.bytes = Array(string.utf8)
        }

        mutating func advancePastDelimitersIsAtEnd() -> Bool {
            skipDelimiters()
            return index >= bytes.count
        }

        private mutating func skipDelimiters() {
            while index < bytes.count {
                let b = bytes[index]
                if b == 32 || b == 9 || b == 10 || b == 13 || b == 44 { // space, tab, LF, CR, comma
                    index += 1
                } else {
                    break
                }
            }
        }

        mutating func scanCommand() -> Character? {
            skipDelimiters()
            guard index < bytes.count else { return nil }
            let b = bytes[index]
            if (b >= 65 && b <= 90) || (b >= 97 && b <= 122) {
                index += 1
                return Character(UnicodeScalar(b))
            }
            return nil
        }

        mutating func scanFlag() -> Bool? {
            skipDelimiters()
            guard index < bytes.count else { return nil }
            let b = bytes[index]
            if b == 48 { // '0'
                index += 1
                return false
            } else if b == 49 { // '1'
                index += 1
                return true
            }
            return nil
        }

        mutating func scanNumber() -> Double? {
            skipDelimiters()
            guard index < bytes.count else { return nil }
            let start = index
            var hasDot = false
            var hasExp = false

            if bytes[index] == 43 || bytes[index] == 45 { // + or -
                index += 1
            }

            let digitsStart = index
            while index < bytes.count {
                let b = bytes[index]
                if b >= 48 && b <= 57 {
                    index += 1
                } else if b == 46 && !hasDot && !hasExp { // '.'
                    hasDot = true
                    index += 1
                } else if (b == 101 || b == 69) && !hasExp && index > digitsStart { // e / E
                    hasExp = true
                    index += 1
                    if index < bytes.count && (bytes[index] == 43 || bytes[index] == 45) {
                        index += 1
                    }
                } else {
                    break
                }
            }

            guard index > digitsStart else {
                index = start
                return nil
            }
            let slice = bytes[start..<index]
            guard let text = String(bytes: slice, encoding: .utf8) else { return nil }
            return Double(text)
        }
    }
}
