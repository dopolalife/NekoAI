# NekoAI

![NekoAI](Assets/Branding/banner.png)

25 original animated desktop companions with local Ollama chat, speech, a focus timer and reversible document organization. Italian and English. Built with Tauri 2, Rust, React and SQLite.

**0.1.0-beta.2 • Pre-release** • Use copies of your documents for evaluation. This project has no account requirement, advertising or analytics. Ollama is installed separately. Online providers are optional and can charge for usage.

![Characters](Assets/Branding/companions.gif)

## Build

Install Node 24, stable Rust and the [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/) for your platform.

```sh
npm ci
npm run build
cd Source/Backend
cargo test --locked
../../node_modules/.bin/tauri build
```

The desktop overlay is draggable. Click to chat, use Ctrl+Alt+N to return or quit from the tray. See PROGRESS.md for verification status. MIT for original code and artwork, dependencies retain their respective licenses.

## Website and verification

The download website is built with `python3 Website/build.py`. Public builds use the GitHub Releases API; the offline copy reads adjacent local installers. Packages without a verified build are shown as unavailable. See [the test report](Documentation/TEST_REPORT.md), [release instructions](Documentation/RELEASE.md) and [privacy information](Documentation/PRIVACY.md).

The macOS Universal beta includes arm64 and x86_64. It has an ad hoc signature and is not Developer ID signed or notarized. Do not disable operating system protections. Windows and Linux runtime validation is pending. Local chat requires a separately installed Ollama model.

The mobile companion is under development in Source/Mobile. It does not overlay other apps on iPhone. No App Store or Google Play release is available yet.
