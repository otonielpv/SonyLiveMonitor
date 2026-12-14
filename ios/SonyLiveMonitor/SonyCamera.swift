import Foundation

struct CameraError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

/// Modo STA (camara conectada a un router): la camara recibe otra IP por
/// DHCP pero sigue devolviendo URLs con la IP fija del modo P2P
/// (192.168.122.1). Solo se reescribe ese host; puerto, ruta y query se
/// conservan y cualquier otra URL queda intacta.
enum CameraHostRewriter {

    static let legacyHost = "192.168.122.1"

    /// Host sin corchetes ni zona IPv6, sin espacios.
    static func plainHost(_ host: String) -> String {
        let trimmed = host.trimmingCharacters(in: .whitespacesAndNewlines)
            .trimmingCharacters(in: CharacterSet(charactersIn: "[]"))
        return trimmed.split(separator: "%", maxSplits: 1).first.map(String.init) ?? trimmed
    }

    static func rewriteHost(_ urlString: String, to actualHost: String?) -> String {
        guard let candidate = actualHost.map(plainHost), !candidate.isEmpty,
              candidate != legacyHost,
              var parts = URLComponents(string: urlString),
              let current = parts.host, plainHost(current) == legacyHost else { return urlString }
        // URLComponents espera los literales IPv6 entre corchetes.
        parts.host = candidate.contains(":") ? "[\(candidate)]" : candidate
        return parts.string ?? urlString
    }
}

/// Cliente minimo de la Sony Camera Remote API (JSON-RPC sobre HTTP).
enum SonyCamera {

    private static let staHostKey = "sta_host"
    private static let hostLock = NSLock()
    private static var storedStaHost: String? = {
        let saved = UserDefaults.standard.string(forKey: "sta_host").map(CameraHostRewriter.plainHost)
        return saved?.isEmpty == false ? saved : nil
    }()

    /// IP de la camara en modo STA (introducida a mano); nil = modo P2P.
    static var staHost: String? {
        hostLock.lock(); defer { hostLock.unlock() }
        return storedStaHost
    }

    /// Guarda la IP STA; nil o vacio vuelve al modo P2P (192.168.122.1).
    static func setStaHost(_ host: String?) {
        let plain = host.map(CameraHostRewriter.plainHost).flatMap { $0.isEmpty ? nil : $0 }
        hostLock.lock()
        storedStaHost = plain
        hostLock.unlock()
        if let plain {
            UserDefaults.standard.set(plain, forKey: staHostKey)
        } else {
            UserDefaults.standard.removeObject(forKey: staHostKey)
        }
    }

    private static var baseUrl: String {
        guard let host = staHost else { return "http://\(CameraHostRewriter.legacyHost):8080/sony" }
        return "http://\(host.contains(":") ? "[\(host)]" : host):8080/sony"
    }

    static var defaultEndpoint: String { baseUrl + "/camera" }
    static var contentEndpoint: String { baseUrl + "/avContent" }

    /// Corrige URLs devueltas por la camara (liveview, galeria) en modo STA.
    static func rewrite(_ urlString: String) -> String {
        CameraHostRewriter.rewriteHost(urlString, to: staHost)
    }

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

    /// Llamada JSON-RPC sincrona: usar siempre fuera del hilo principal.
    @discardableResult
    static func call(_ method: String, params: [Any] = [], endpoint: String = defaultEndpoint,
                     version: String = "1.0", timeout: TimeInterval = 10,
                     eventWait: Bool = false) throws -> [Any] {
        idLock.lock()
        nextId += 1
        let id = nextId
        idLock.unlock()

        let payload: [String: Any] = ["method": method, "params": params, "id": id, "version": version]
        guard let url = URL(string: endpoint) else { throw CameraError("bad endpoint: \(endpoint)") }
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
        func probe(_ method: String, endpoint: String = defaultEndpoint, version: String = "1.0") -> String {
            do { return try String(describing: call(method, endpoint: endpoint, version: version)) }
            catch { return "ERROR: \(error.localizedDescription)" }
        }

        var api: [String] = []
        if let list = try? call("getAvailableApiList").first as? [String] {
            api = list.sorted()
        }

        var out = "SonyLiveMonitor diagnostics (iOS)\n"
        out += "Network mode: \(staHost.map { "STA (\($0))" } ?? "P2P")\n"
        out += "Camera endpoint: \(defaultEndpoint)\n"
        out += "getVersions: \(probe("getVersions"))\n"
        out += "getApplicationInfo: \(probe("getApplicationInfo"))\n"
        out += "avContent getSchemeList: \(probe("getSchemeList", endpoint: contentEndpoint))\n"
        out += "getAvailableApiList (\(api.count)):\n"
        for method in api { out += "- \(method)\n" }
        return out
    }

    /// Prepara la camara y devuelve la URL del stream de liveview.
    static func startLiveview(endpoint: String = defaultEndpoint) throws -> String {
        // La a6000 exige startRecMode antes del liveview; en otros modelos
        // puede no existir o estar ya activo — ambos casos son ignorables.
        do {
            try call("startRecMode", endpoint: endpoint)
        } catch is CameraError {
        }
        guard let url = try call("startLiveview", endpoint: endpoint).first as? String else {
            throw CameraError("startLiveview: no URL in response")
        }
        return rewrite(url)
    }
}
