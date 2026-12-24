// Wapas for Mac: the same app from files inside the bundle. No internet, one saved list, a Dock badge for medicines that need action.
import Cocoa
import WebKit
import UniformTypeIdentifiers

let web = Bundle.main.resourceURL!.appendingPathComponent("web")
let types = ["html":"text/html","js":"text/javascript","css":"text/css","webp":"image/webp","png":"image/png","webmanifest":"application/manifest+json"]

final class Files: NSObject, WKURLSchemeHandler {   // wapas://app/… → files in the app. The policy line blocks every internet address.
    func webView(_ w: WKWebView, start t: WKURLSchemeTask) {
        let u = t.request.url!, name = u.path.isEmpty || u.path == "/" ? "index.html" : String(u.path.dropFirst())
        let f = web.appendingPathComponent(name).standardizedFileURL
        guard f.path.hasPrefix(web.standardizedFileURL.path + "/"), let d = try? Data(contentsOf: f) else { t.didFailWithError(URLError(.fileDoesNotExist)); return }
        t.didReceive(HTTPURLResponse(url: u, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: ["Content-Type": (types[f.pathExtension] ?? "application/octet-stream") + "; charset=utf-8", "Content-Length": "\(d.count)", "Content-Security-Policy": "default-src wapas: data: blob: 'unsafe-inline'"])!)
        t.didReceive(d); t.didFinish()
    }
    func webView(_ w: WKWebView, stop t: WKURLSchemeTask) {}
}

final class App: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    var win: NSWindow!, view: WKWebView!
    // copy and save go through the Mac, because a page inside an app cannot do them alone
    let tweak = """
    Object.defineProperty(navigator,'share',{configurable:true,value:undefined});
    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{webkit.messageHandlers.wapas.postMessage({copy:t});return Promise.resolve()}}});
    (()=>{const o=HTMLAnchorElement.prototype.click,m=new Map(),c=URL.createObjectURL.bind(URL);URL.createObjectURL=b=>{const u=c(b);m.set(u,b);return u};
    HTMLAnchorElement.prototype.click=function(){const b=m.get(this.href);if(!this.download||!b)return o.call(this);m.delete(this.href);const n=this.download;b.text().then(t=>webkit.messageHandlers.wapas.postMessage({save:t,name:n}))}})();
    """
    func applicationDidFinishLaunching(_ n: Notification) {
        let c = WKWebViewConfiguration(); c.setURLSchemeHandler(Files(), forURLScheme: "wapas")
        c.userContentController.addUserScript(WKUserScript(source: tweak, injectionTime: .atDocumentStart, forMainFrameOnly: true)); c.userContentController.add(self, name: "wapas")
        view = WKWebView(frame: .zero, configuration: c); view.navigationDelegate = self; view.uiDelegate = self; view.underPageBackgroundColor = .white
        win = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1240, height: 820), styleMask: [.titled, .closable, .miniaturizable, .resizable, .fullSizeContentView], backing: .buffered, defer: false)
        win.title = "Wapas"; win.titleVisibility = .hidden; win.titlebarAppearsTransparent = true; win.minSize = NSSize(width: 400, height: 600); win.isReleasedWhenClosed = false
        win.appearance = NSAppearance(named: .aqua); win.backgroundColor = .white; win.contentView = view; win.center(); win.setFrameAutosaveName("main")
        menus(); view.load(URLRequest(url: URL(string: "wapas://app/index.html")!)); show()
    }
    func show() { win.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true) }
    func applicationShouldHandleReopen(_ a: NSApplication, hasVisibleWindows v: Bool) -> Bool { show(); return true }
    func applicationSupportsSecureRestorableState(_ a: NSApplication) -> Bool { true }
    // dates move on while the app is open, so redraw when it comes back to the front
    func applicationDidBecomeActive(_ n: Notification) { view?.evaluateJavaScript("typeof draw==='function'&&!sheet.open&&!main.contains(document.activeElement?.closest('input,select'))&&draw();1") }

    func userContentController(_ u: WKUserContentController, didReceive m: WKScriptMessage) {
        guard let d = m.body as? [String: Any] else { return }
        if let n = d["due"] as? Int { NSApp.dockTile.badgeLabel = n > 0 ? "\(n)" : nil }
        if let s = d["copy"] as? String { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(s, forType: .string) }
        if let s = d["save"] as? String { let p = NSSavePanel(); p.nameFieldStringValue = d["name"] as? String ?? "wapas.txt"
            #if TEST
            saved = s
            #else
            p.beginSheetModal(for: win) { if $0 == .OK, let t = p.url { do { try Data(s.utf8).write(to: t) } catch { NSAlert(error: error).beginSheetModal(for: self.win) } } }
            #endif
        }
    }
    func webView(_ w: WKWebView, runOpenPanelWith o: WKOpenPanelParameters, initiatedByFrame f: WKFrameInfo, completionHandler h: @escaping ([URL]?) -> Void) {
        let p = NSOpenPanel(); p.allowedContentTypes = [.json]; p.beginSheetModal(for: win) { h($0 == .OK ? p.urls : nil) }
    }
    func webView(_ w: WKWebView, decidePolicyFor a: WKNavigationAction, decisionHandler d: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let u = a.request.url else { return d(.cancel) }
        if u.scheme != "wapas" { if u.scheme == "https" { NSWorkspace.shared.open(u) }; return d(.cancel) }
        d(.allow)
    }
    func webViewWebContentProcessDidTerminate(_ w: WKWebView) { w.reload() }
    #if TEST
    var saved = "", ran = false
    func webView(_ w: WKWebView, didFinish n: WKNavigation!) { if !ran { ran = true; test() } }
    #endif

    @objc func go(_ i: NSMenuItem) { show(); view.evaluateJavaScript("sheet.open&&sheet.close();document.querySelector('[data-tab=\(["today", "stock", "returns", "shop"][i.tag])]').click();1") }
    @objc func addMed() { show(); view.evaluateJavaScript("sheet.open||DO.add();1") }
    @objc func backup() { show(); view.evaluateJavaScript("DO.backup();1") }
    @objc func restore() { show(); view.evaluateJavaScript("DO.restore();1") }
    func add(_ m: NSMenu, _ t: String, _ a: Selector?, _ k: String = "", _ mod: NSEvent.ModifierFlags = .command, own: Bool = false, tag: Int = 0) { let i = NSMenuItem(title: t, action: a, keyEquivalent: k); i.keyEquivalentModifierMask = mod; i.tag = tag; if own { i.target = self }; m.addItem(i) }
    func menus() {
        let bar = NSMenu(); func sub(_ t: String) -> NSMenu { let i = NSMenuItem(), m = NSMenu(title: t); i.submenu = m; bar.addItem(i); return m }
        let a = sub("Wapas"); add(a, "About Wapas", #selector(NSApplication.orderFrontStandardAboutPanel(_:))); a.addItem(.separator()); add(a, "Settings…", #selector(go(_:)), ",", own: true, tag: 3); a.addItem(.separator()); add(a, "Hide Wapas", #selector(NSApplication.hide(_:)), "h"); add(a, "Quit Wapas", #selector(NSApplication.terminate(_:)), "q")
        let f = sub("File"); add(f, "Add Medicine", #selector(addMed), "n", own: true); f.addItem(.separator()); add(f, "Save a Backup…", #selector(backup), "s", own: true); add(f, "Open a Backup…", #selector(restore), "o", own: true); f.addItem(.separator()); add(f, "Close", #selector(NSWindow.performClose(_:)), "w")
        let e = sub("Edit"); add(e, "Undo", Selector(("undo:")), "z"); add(e, "Redo", Selector(("redo:")), "z", [.command, .shift]); e.addItem(.separator()); add(e, "Cut", #selector(NSText.cut(_:)), "x"); add(e, "Copy", #selector(NSText.copy(_:)), "c"); add(e, "Paste", #selector(NSText.paste(_:)), "v"); add(e, "Select All", #selector(NSText.selectAll(_:)), "a")
        let v = sub("View"); for (i, t) in ["Today", "Stock", "Returns"].enumerated() { add(v, t, #selector(go(_:)), "\(i+1)", own: true, tag: i) }
        let w = sub("Window"); add(w, "Minimise", #selector(NSWindow.performMiniaturize(_:)), "m"); NSApp.mainMenu = bar; NSApp.windowsMenu = w
    }

    #if TEST
    func test() {
        let out = FileManager.default.temporaryDirectory
        func js(_ s: String) async -> Any { (try? await view.evaluateJavaScript(s)) ?? "nil" }
        func snap(_ n: String) async { if let i = try? await view.takeSnapshot(configuration: nil), let r = NSBitmapImageRep(data: i.tiffRepresentation!) { let f = out.appendingPathComponent(n + ".png"); try? r.representation(using: .png, properties: [:])?.write(to: f); print("PIC", f.path) } }
        func nap(_ s: Double) async { try? await Task.sleep(nanoseconds: UInt64(s * 1e9)) }
        Task { @MainActor in
            await nap(1.2)
            if await js("localStorage.getItem('wapas1')") as? String ?? "" != "" { print("kept after quitting:", await js("db.items.some(b=>b.name==='Kept item')")); _ = await js("localStorage.clear();1"); await nap(0.5); print("END2"); fflush(stdout); NSApp.terminate(nil); return }
            print("sandbox", ProcessInfo.processInfo.environment["APP_SANDBOX_CONTAINER_ID"] ?? "none"); print("pictures missing:", await js("[...document.images].filter(i=>!i.naturalWidth).length")); print("badge:", NSApp.dockTile.badgeLabel ?? "none"); print("install button hidden:", await js("!document.querySelector('.get')")); await snap("today")
            _ = await js("DO.bulk();1"); await nap(0.5); print("slips:", await js("db.slips.filter(s=>s.state==='draft').length"), "badge now:", NSApp.dockTile.badgeLabel ?? "none"); await snap("returns")
            _ = await js("document.querySelector('[data-do=share]').click();1"); await nap(0.4); print("copied slip:", (NSPasteboard.general.string(forType: .string) ?? "").contains("Total"))
            backup(); await nap(0.5); print("backup:", saved.contains("\"wapas\":1"), await js("!!readBackup(\(String(data: try! JSONSerialization.data(withJSONObject: [saved]), encoding: .utf8)!)[0])"))
            _ = await js("DO.csv();1"); await nap(0.4); print("sheet:", saved.contains("Medicine"))
            _ = await js("db.items.push({...db.items[0],id:'k',name:'Kept item'});save();draw();1"); addMed(); await nap(0.4); print("add form:", await js("!!document.querySelector('#f')")); await snap("add")
            _ = await js("window.net='?';fetch('https://example.com').then(()=>net='SENT',()=>net='blocked');1"); await nap(1.5); print("internet:", await js("net")); print("END"); fflush(stdout); NSApp.terminate(nil)
        }
    }
    #endif
}
#if TEST
setvbuf(stdout, nil, _IONBF, 0)
#endif
let app = NSApplication.shared, delegate = App(); app.delegate = delegate; app.setActivationPolicy(.regular); app.run()
