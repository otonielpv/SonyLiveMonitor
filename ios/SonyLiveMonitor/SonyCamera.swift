import Foundation
import Darwin

struct CameraError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

/// Reescritura generica del host devuelto por SSDP/description. Solo se
/// sustituye 192.168.122.1 (IP del modo P2P) por la IP real de la camara;
/// puerto, ruta, query y fragmento se conservan. Cualquier otra URL queda
/// intacta, de modo que el funcionamiento P2P original no se altera.
enum CameraHostRewriter {

    static let legacyHost = "192.168.122.1"

    static func host(of urlString: String?) -> String? {
        guard let urlString, !urlString.isEmpty,
              let host = URLComponents(string: urlString)?.host, !host.isEmpty else { return nil }
        return plainHost(host)
    }

    /// El source IP del datagrama SSDP manda; si no esta disponible se usa el
    /// host del endpoint conocido. Un source IP legacy se devuelve tal cual.
    static func preferredHost(sourceIp: String?, endpoint: String?) -> String? {
        if let source = sourceIp?.trimmingCharacters(in: .whitespacesAndNewlines), !source.isEmpty {
            return plainHost(source)
        }
        return host(of: endpoint)
    }

    static func rewriteHost(_ urlString: String, to actualHost: String?) -> String {
        guard let candidate = actualHost?.trimmingCharacters(in: .whitespacesAndNewlines),
              !candidate.isEmpty,
              var parts = URLComponents(string: urlString),
              let current = parts.host else { return urlString }
        let plain = plainHost(candidate)
        guard plain.caseInsensitiveCompare(legacyHost) != .orderedSame,
              plainHost(current).caseInsensitiveCompare(legacyHost) == .orderedSame else { return urlString }
        parts.host = plain
        guard var result = parts.string else { return urlString }
        // URLComponents no añade corchetes a un host IPv6.
        if plain.contains(":") {
            result = result.replacingOccurrences(of: "://\(plain)", with: "://[\(plain)]")
        }
        return result
    }

    /// Host sin zona (scope id) ni corchetes: comparable y reutilizable.
    static func plainHost(_ host: String) -> String {
        let stripped = host.split(separator: "%", maxSplits: 1).first.map(String.init) ?? host
        return stripped.trimmingCharacters(in: .whitespacesAndNewlines)
            .trimmingCharacters(in: CharacterSet(charactersIn: "[]"))
    }
}

/// Cliente minimo de la Sony Camera Remote API (JSON-RPC sobre HTTP).
enum SonyCamera {

    static let defaultEndpoint = "http://192.168.122.1:8080/sony/camera"
    private static let defaultContentEndpoint = "http://192.168.122.1:8080/sony/avContent"

    private static let endpointLock = NSLock()
    private static var storedCameraEndpoint = defaultEndpoint
    private static var storedContentEndpoint = defaultContentEndpoint
    private static var storedCameraHost: String?
    private static var storedModelName: String?

    /// Endpoint descubierto (o el fixed por defecto si no hubo SSDP).
    static var cameraEndpoint: String {
        endpointLock.lock(); defer { endpointLock.unlock() }
        return storedCameraEndpoint
    }
    /// Endpoint de contenido (galeria) descubierto; mismo host que la camara.
    static var contentEndpoint: String {
        endpointLock.lock(); defer { endpointLock.unlock() }
        return storedContentEndpoint
    }
    static var avContentEndpoint: String { contentEndpoint }
    /// IP real aprendida del source IP del UDP de SSDP; nil si solo hubo ping.
    static var cameraHost: String? {
        endpointLock.lock(); defer { endpointLock.unlock() }
        return storedCameraHost
    }
    static var modelName: String? {
        endpointLock.lock(); defer { endpointLock.unlock() }
        return storedModelName
    }

    private static let ssdpAddr = "239.255.255.250"
    private static let ssdpPort: UInt16 = 1900
    private static let ssdpSt = "urn:schemas-sony-com:service:ScalarWebAPI:1"

    private static let idLock = NSLock()
    private static var nextId = 0
    private static let eventTaskLock = NSLock()
    private static var eventTask: URLSessionDataTask?

    private static let session: URLSession = {
        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 10
        config.allowsCellularAccess = false  // la camara solo es alcanzable por WiFi
        return URLSession(configuration: config)
    }()

    /// Comprueba el endpoint actual y, si falla, busca la camara por SSDP.
    /// Sincrono: llamar fuera del hilo principal.
    static func locate() -> Bool {
        // No reutilizar una IP DHCP de una sesion anterior si ahora la camara
        // responde por su IP P2P fija.
        endpointLock.lock(); storedCameraHost = nil; endpointLock.unlock()

        let directFound = ping(endpoint: cameraEndpoint)
        let found: Bool
        if directFound {
            if modelName == nil || cameraHost == nil { _ = discover(timeout: 1.2) }
            found = true
        } else {
            found = discover(timeout: 2.5) && ping(endpoint: cameraEndpoint)
        }
        return found
    }

    private static func ping(endpoint: String) -> Bool {
        do {
            try call("getVersions", endpoint: endpoint, timeout: 2)
            return true
        } catch {
            return false
        }
    }

    /// M-SEARCH SSDP; actualiza endpoints con la IP de origen del datagrama.
    private static func discover(timeout: TimeInterval) -> Bool {
        let fd = socket(AF_INET, SOCK_DGRAM, 0)
        guard fd >= 0 else { return false }
        defer { close(fd) }

        var tv = timeval(
            tv_sec: Int(timeout),
            tv_usec: Int32((timeout - Double(Int(timeout))) * 1_000_000)
        )
        setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, socklen_t(MemoryLayout<timeval>.size))

        let message = "M-SEARCH * HTTP/1.1\r\n" +
            "HOST: \(ssdpAddr):\(ssdpPort)\r\n" +
            "MAN: \"ssdp:discover\"\r\n" +
            "MX: 2\r\n" +
            "ST: \(ssdpSt)\r\n\r\n"
        var target = sockaddr_in()
        target.sin_family = sa_family_t(AF_INET)
        target.sin_port = ssdpPort.bigEndian
        target.sin_addr.s_addr = ssdpAddr.withCString { inet_addr($0) }

        let sent = message.withCString { msg -> ssize_t in
            withUnsafePointer(to: &target) { ptr in
                ptr.withMemoryRebound(to: sockaddr.self, capacity: 1) { sockaddrPtr in
                    sendto(fd, msg, strlen(msg), 0, sockaddrPtr,
                           socklen_t(MemoryLayout<sockaddr_in>.size))
                }
            }
        }
        guard sent > 0 else { return false }

        let deadline = Date().addingTimeInterval(timeout)
        while Date() < deadline {
            var buf = [CChar](repeating: 0, count: 4096)
            var from = sockaddr_in()
            var fromLen = socklen_t(MemoryLayout<sockaddr_in>.size)
            let count = withUnsafeMutablePointer(to: &from) { ptr -> ssize_t in
                ptr.withMemoryRebound(to: sockaddr.self, capacity: 1) { sockaddrPtr in
                    buf.withUnsafeMutableBytes { raw in
                        recvfrom(fd, raw.baseAddress, raw.count, 0, sockaddrPtr, &fromLen)
                    }
                }
            }
            if count <= 0 { return false }
            let bytes = buf.prefix(Int(count)).map { UInt8(bitPattern: $0) }
            let response = String(decoding: bytes, as: UTF8.self)
            guard let location = locationHeader(in: response),
                  let sourceIp = sourceAddress(from) else { continue }
            if parseDescription(location: location, sourceIp: sourceIp) { return true }
        }
        return false
    }

    private static func locationHeader(in response: String) -> String? {
        for line in response.split(separator: "\r\n") {
            let text = String(line)
            if let range = text.range(of: "location:", options: .caseInsensitive) {
                let value = String(text[range.upperBound...])
                    .trimmingCharacters(in: .whitespacesAndNewlines)
                if !value.isEmpty { return value }
            }
        }
        return nil
    }

    private static func sourceAddress(_ address: sockaddr_in) -> String? {
        var copy = address
        guard let text = inet_ntoa(copy.sin_addr) else { return nil }
        let value = String(cString: text)
        return value.isEmpty ? nil : value
    }

    private static func tagValue(_ tag: String, in xml: String) -> String? {
        let open = "<\(tag)>"
        let close = "</\(tag)>"
        guard let start = xml.range(of: open),
              let end = xml.range(of: close, range: start.upperBound..<xml.endIndex) else { return nil }
        return String(xml[start.upperBound..<end.lowerBound])
    }

    /// Descarga el XML UPnP y corrige el ActionList_URL legacy con el source IP.
    private static func parseDescription(location: String, sourceIp: String) -> Bool {
        guard let url = URL(string: CameraHostRewriter.rewriteHost(location, to: sourceIp)) else {
            return false
        }
        var request = URLRequest(url: url)
        request.timeoutInterval = 3
        let semaphore = DispatchSemaphore(value: 0)
        var received: Data?
        session.dataTask(with: request) { data, _, _ in
            received = data
            semaphore.signal()
        }.resume()
        semaphore.wait()
        guard let received, let xml = String(data: received, encoding: .utf8),
              let declared = tagValue("av:X_ScalarWebAPI_ActionList_URL", in: xml) else { return false }

        let actualHost = CameraHostRewriter.preferredHost(sourceIp: sourceIp, endpoint: cameraEndpoint)
        var base = CameraHostRewriter.rewriteHost(
            declared.trimmingCharacters(in: .whitespacesAndNewlines), to: actualHost
        )
        while base.hasSuffix("/") { base.removeLast() }
        let model = tagValue("friendlyName", in: xml)

        endpointLock.lock()
        storedCameraEndpoint = base + "/camera"
        storedContentEndpoint = base + "/avContent"
        storedCameraHost = CameraHostRewriter.host(of: base) ?? actualHost
        storedModelName = model
        endpointLock.unlock()
        return true
    }

    /// Llamada JSON-RPC sincrona: usar siempre fuera del hilo principal.
    @discardableResult
    static func call(_ method: String, params: [Any] = [], endpoint: String? = nil,
                     version: String = "1.0", timeout: TimeInterval = 10,
                     eventWait: Bool = false) throws -> [Any] {
        idLock.lock()
        nextId += 1
        let id = nextId
        idLock.unlock()

        let target = endpoint ?? cameraEndpoint
        let payload: [String: Any] = ["method": method, "params": params, "id": id, "version": version]
        guard let url = URL(string: target) else { throw CameraError("bad endpoint: \(target)") }
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.timeoutInterval = timeout
        request.httpBody = try JSONSerialization.data(withJSONObject: payload)

        let semaphore = DispatchSemaphore(value: 0)
        var outcome: Result<Data, Error> = .failure(CameraError("\(method): no response"))
        let task = session.dataTask(with: request) { data, _, error in
            if let error {
                outcome = .failure(error)
            } else if let data {
                outcome = .success(data)
            }
            semaphore.signal()
        }
        if eventWait {
            eventTaskLock.lock()
            eventTask = task
            eventTaskLock.unlock()
        }
        task.resume()
        semaphore.wait()
        if eventWait {
            eventTaskLock.lock()
            if eventTask === task { eventTask = nil }
            eventTaskLock.unlock()
        }

        let data = try outcome.get()
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any] else {
            throw CameraError("\(method): invalid response")
        }
        if let error = json["error"] as? [Any], error.count >= 2 {
            throw CameraError("\(method) failed: [\(error[0])] \(error[1])")
        }
        if let result = json["result"] as? [Any] { return result }
        if let result = json["results"] as? [Any] { return result }
        throw CameraError("\(method): no result")
    }

    /// Cancela inmediatamente el long polling al cerrar la sesion.
    static func cancelEventWait() {
        eventTaskLock.lock()
        let task = eventTask
        eventTask = nil
        eventTaskLock.unlock()
        task?.cancel()
    }

    /// Informe legible para compartir desde la app: con esto un tester con un
    /// modelo no probado nos dice exactamente que soporta su camara.
    /// Sincrono: llamar fuera del hilo principal.
    static func diagnostics() -> String {
        func probe(_ method: String, endpoint: String? = nil, version: String = "1.0") -> String {
            do { return try String(describing: call(method, endpoint: endpoint, version: version)) }
            catch { return "ERROR: \(error.localizedDescription)" }
        }

        var api: [String] = []
        if let list = try? call("getAvailableApiList").first as? [String] {
            api = list.sorted()
        }

        var out = "SonyLiveMonitor diagnostics (iOS)\n"
        out += "Camera endpoint: \(cameraEndpoint)\n"
        out += "Camera host: \(cameraHost ?? "unknown (SSDP not used)")\n"
        out += "getVersions: \(probe("getVersions"))\n"
        out += "getApplicationInfo: \(probe("getApplicationInfo"))\n"
        out += "avContent getSchemeList: \(probe("getSchemeList", endpoint: avContentEndpoint))\n"
        out += "getAvailableApiList (\(api.count)):\n"
        for method in api { out += "- \(method)\n" }
        return out
    }

    /// Prepara la camara y devuelve la URL del stream de liveview.
    static func startLiveview(endpoint: String? = nil) throws -> String {
        let target = endpoint ?? cameraEndpoint
        // La a6000 exige startRecMode antes del liveview; en otros modelos
        // puede no existir o estar ya activo — ambos casos son ignorables.
        do {
            try call("startRecMode", endpoint: target)
        } catch is CameraError {
        }
        guard let raw = try call("startLiveview", endpoint: target).first as? String else {
            throw CameraError("startLiveview: no URL in response")
        }
        // Corregir una URL legacy sin tocar puerto/path/query.
        return CameraHostRewriter.rewriteHost(
            raw, to: cameraHost ?? CameraHostRewriter.host(of: target)
        )
    }
}
