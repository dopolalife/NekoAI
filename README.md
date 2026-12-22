# NekoAI

![NekoAI](Assets/Branding/banner.png)

25 original animated desktop companions with local Ollama chat, speech, a focus timer and reversible document organization. Italian and English. Built with Tauri 2, Rust, React and SQLite.

**Pre-release** • Use copies of your documents for evaluation. This project has no account requirement, advertising or analytics. Ollama is installed separately. Online providers are optional and can charge for usage.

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
