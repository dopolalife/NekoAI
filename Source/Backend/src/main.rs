#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
#[path = "../../AI/chat.rs"]
mod ai;
mod docs;
mod vault;
use serde_json::Value;
use std::sync::Mutex;
use tauri::{AppHandle, Emitter, Manager, WebviewUrl, WebviewWindowBuilder};
use tauri_plugin_global_shortcut::{GlobalShortcutExt, ShortcutState};
use tauri_plugin_opener::OpenerExt;
static PETS: Mutex<Vec<Value>> = Mutex::new(Vec::new());
fn show(app: &AppHandle, page: &str) {
    if let Some(w) = app.get_webview_window("main") {
        let _ = w.unminimize();
        let _ = w.show();
        let _ = w.set_focus();
        if !page.is_empty() {
            let _ = w.emit("page", page);
        }
    }
}
#[tauri::command]
fn reveal(app: AppHandle, page: String) {
    show(&app, &page)
}
#[tauri::command]
fn ollama_site(app: AppHandle) -> Result<(), String> {
    app.opener()
        .open_url("https://ollama.com/download", None::<&str>)
        .map_err(|e| e.to_string())
}
#[tauri::command]
fn pet_data(index: usize) -> Option<Value> {
    PETS.lock().ok()?.get(index).cloned()
}
#[tauri::command]
async fn pets(
    app: AppHandle,
    items: Vec<Value>,
    size: f64,
    top: bool,
    pass: bool,
) -> Result<(), String> {
    if items.len() > 5 || !(72.0..=280.0).contains(&size) {
        return Err("Limit".into());
    }
    *PETS.lock().unwrap() = items.clone();
    for i in 0..5 {
        let name = format!("pet{i}");
        let old = app.get_webview_window(&name);
        if i >= items.len() {
            if let Some(w) = old {
                let _ = w.destroy();
            }
            continue;
        }
        let w = if let Some(w) = old {
            w
        } else {
            let mut b = WebviewWindowBuilder::new(
                &app,
                &name,
                WebviewUrl::App(format!("index.html?pet={i}").into()),
            )
            .title("NekoAI")
            .transparent(true)
            .shadow(false)
            .decorations(false)
            .skip_taskbar(true)
            .resizable(false)
            .inner_size(size, size + 54.);
            if let Ok(Some(m)) = app.primary_monitor() {
                let p = m.position().to_logical::<f64>(m.scale_factor());
                let s = m.size().to_logical::<f64>(m.scale_factor());
                b = b.position(
                    p.x + (s.width - (size + 8.) * (i + 1) as f64 - 24.).max(0.),
                    p.y + s.height - size - 142.,
                );
            }
            b.build().map_err(|e| e.to_string())?
        };
        w.set_size(tauri::LogicalSize::new(size, size + 54.))
            .map_err(|e| e.to_string())?;
        w.set_always_on_top(top).map_err(|e| e.to_string())?;
        w.set_ignore_cursor_events(pass)
            .map_err(|e| e.to_string())?;
        let _ = w.emit("refresh", ());
    }
    Ok(())
}
fn main() {
    if docs::pdf_worker() {
        return;
    }
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_autostart::Builder::new().build())
        .plugin(
            tauri_plugin_global_shortcut::Builder::new()
                .with_handler(|app, _, event| {
                    if event.state == ShortcutState::Pressed {
                        show(app, "chat")
                    }
                })
                .build(),
        )
        .setup(|app| {
            use tauri::menu::MenuBuilder;
            let menu = MenuBuilder::new(app)
                .text("open", "NekoAI")
                .text("chat", "Chat   Ctrl+Alt+N")
                .text("quit", "Esci / Quit")
                .build()?;
            tauri::tray::TrayIconBuilder::new()
                .icon(app.default_window_icon().unwrap().clone())
                .menu(&menu)
                .on_menu_event(|app, event| match event.id().as_ref() {
                    "quit" => app.exit(0),
                    "chat" => show(app, "chat"),
                    _ => show(app, ""),
                })
                .build(app)?;
            let _ = app.global_shortcut().register("ctrl+alt+n");
            Ok(())
        })
        .on_window_event(|w, e| {
            if let tauri::WindowEvent::CloseRequested { api, .. } = e {
                if w.label() == "main" {
                    api.prevent_close();
                    let _ = w.hide();
                }
            }
        })
        .invoke_handler(tauri::generate_handler![
            ai::chat,
            say,
            native_voices,
            export_data,
            ai::models,
            ai::pull,
            ai::set_token,
            vault::vault,
            reveal,
            ollama_site,
            pets,
            pet_data,
            docs::inspect_documents,
            docs::copy_documents,
            docs::undo_documents,
            docs::document_log
        ])
        .run(tauri::generate_context!())
        .expect("NekoAI")
}
#[tauri::command]
async fn export_data(app: AppHandle, content: String, extension: String) -> Result<(), String> {
    use std::io::Write;
    use tauri_plugin_dialog::DialogExt;
    if !matches!(extension.as_str(), "nekopack" | "json" | "md") {
        return Err("Format".into());
    }
    if let Some(path) = app
        .dialog()
        .file()
        .set_file_name(format!("NekoAI.{extension}"))
        .blocking_save_file()
    {
        let path = path.into_path().map_err(|e| e.to_string())?;
        if path.extension().and_then(|e| e.to_str()) != Some(extension.as_str()) {
            return Err(extension);
        }
        std::fs::OpenOptions::new()
            .create_new(true)
            .write(true)
            .open(path)
            .and_then(|mut f| f.write_all(content.as_bytes()))
            .map_err(|e| e.to_string())?;
    }
    Ok(())
}
#[tauri::command]
fn native_voices() -> Vec<String> {
    #[cfg(target_os = "macos")]
    if let Ok(o) = std::process::Command::new("/usr/bin/say")
        .args(["-v", "?"])
        .output()
    {
        return String::from_utf8_lossy(&o.stdout)
            .lines()
            .filter_map(|s| {
                s.split_once('#')?
                    .0
                    .trim()
                    .rsplit_once(' ')
                    .map(|x| x.0.trim().to_owned())
            })
            .collect();
    }
    vec![]
}
#[tauri::command]
async fn say(text: String, voice: String) -> Result<(), String> {
    #[cfg(target_os = "macos")]
    {
        use std::{
            io::Write,
            process::{Command, Stdio},
        };
        let mut c = Command::new("/usr/bin/say");
        if !voice.is_empty() {
            c.arg("-v").arg(voice);
        }
        let mut p = c.stdin(Stdio::piped()).spawn().map_err(|e| e.to_string())?;
        p.stdin
            .take()
            .ok_or("stdin")?
            .write_all(text.chars().take(3500).collect::<String>().as_bytes())
            .map_err(|e| e.to_string())?;
        if p.wait().map_err(|e| e.to_string())?.success() {
            return Ok(());
        }
    }
    Err("Voice unavailable".into())
}
