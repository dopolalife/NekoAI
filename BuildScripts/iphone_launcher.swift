import AppKit
let app = NSApplication.shared
app.setActivationPolicy(.regular)
func show(_ message: String) {
    let alert = NSAlert()
    alert.messageText = "NekoIA · iPhone virtuale"
    alert.informativeText = message
    alert.addButton(withTitle: "OK")
    app.activate(ignoringOtherApps: true)
    alert.runModal()
}
guard let helper = Bundle.main.url(forResource: "iphone_simulator", withExtension: "py") else {
    show("L’avviatore non trova il suo script. Ripristina la cartella Tools dalla consegna.")
    exit(1)
}
let log = FileManager.default.temporaryDirectory.appendingPathComponent("neko-simulator-\(UUID().uuidString).log")
FileManager.default.createFile(atPath: log.path, contents: nil, attributes: [.posixPermissions: 0o600])
let output = try FileHandle(forWritingTo: log)
let process = Process()
process.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
process.arguments = [helper.path]
process.standardOutput = output
process.standardError = output
process.terminationHandler = { task in
    DispatchQueue.main.async {
        try? output.close()
        let message = (try? String(contentsOf: log, encoding: .utf8)) ?? "Avvio del simulatore non riuscito."
        try? FileManager.default.removeItem(at: log)
        if task.terminationStatus != 0 { show(String(message.prefix(1600))) }
        app.terminate(nil)
    }
}
do { try process.run() } catch { show(error.localizedDescription); exit(1) }
app.run()
