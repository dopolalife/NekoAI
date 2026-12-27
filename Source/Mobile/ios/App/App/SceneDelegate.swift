import UIKit
import Capacitor
import WebKit

#if DEBUG
private final class StartupLogger: NSObject, WKScriptMessageHandler {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        NSLog("Neko startup: %@", String(describing: message.body))
    }
}
#endif

final class NekoViewController: CAPBridgeViewController {
    override func capacitorDidLoad() {
        super.capacitorDidLoad()
        #if DEBUG
        let content = webView?.configuration.userContentController
        content?.add(StartupLogger(), name: "nekoStartup")
        let script = """
        (() => {
          const report = value => window.webkit.messageHandlers.nekoStartup.postMessage(value);
          window.addEventListener('error', e => report({kind:'error',message:e.message || e.target?.src || 'Resource load failed'}), true);
          window.addEventListener('unhandledrejection', e => report({kind:'rejection',message:String(e.reason)}));
          window.addEventListener('securitypolicyviolation', e => report({kind:'policy',directive:e.effectiveDirective,blocked:e.blockedURI}));
          window.addEventListener('load', () => report({kind:'loaded',children:document.querySelector('#root')?.childElementCount || 0}));
        })();
        """
        content?.addUserScript(WKUserScript(source: script, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        #endif
    }
}

class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }

        window = UIWindow(windowScene: windowScene)
        window?.rootViewController = NekoViewController()
        window?.makeKeyAndVisible()

        SceneDelegateProxy.shared.scene(scene, willConnectTo: session, options: connectionOptions)
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        SceneDelegateProxy.shared.scene(scene, openURLContexts: URLContexts)
    }

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
        SceneDelegateProxy.shared.scene(scene, continue: userActivity)
    }
}
