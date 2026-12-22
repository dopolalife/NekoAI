use serde_json::{json, Value};
use std::time::Duration;
use tauri::{AppHandle, Emitter};
fn http() -> Result<reqwest::Client, String> {
    reqwest::Client::builder()
        .no_proxy()
        .redirect(reqwest::redirect::Policy::none())
        .connect_timeout(Duration::from_secs(8))
        .timeout(Duration::from_secs(240))
        .build()
        .map_err(err)
}
fn err(e: impl std::fmt::Display) -> String {
    e.to_string()
}
fn secret(provider: &str) -> Result<keyring::Entry, String> {
    keyring::Entry::new("org.nekoai.companion.api", provider).map_err(err)
}
#[tauri::command]
pub fn set_token(provider: String, token: String) -> Result<(), String> {
    let k = secret(&provider)?;
    if token.is_empty() {
        k.delete_credential().map_err(err)
    } else {
        k.set_password(&token).map_err(err)
    }
}
#[tauri::command]
pub async fn models() -> Result<Vec<String>, String> {
    let v: Value = http()?
        .get("http://127.0.0.1:11434/api/tags")
        .send()
        .await
        .map_err(err)?
        .json()
        .await
        .map_err(err)?;
    Ok(v["models"]
        .as_array()
        .ok_or("Ollama")?
        .iter()
        .filter_map(|m| m["name"].as_str().map(String::from))
        .collect())
}
#[tauri::command]
pub async fn pull() -> Result<(), String> {
    let v: Value = reqwest::Client::builder()
        .no_proxy()
        .redirect(reqwest::redirect::Policy::none())
        .timeout(Duration::from_secs(1800))
        .build()
        .map_err(err)?
        .post("http://127.0.0.1:11434/api/pull")
        .json(&json!({"model":"qwen2.5:0.5b","stream":false}))
        .send()
        .await
        .map_err(err)?
        .json()
        .await
        .map_err(err)?;
    if v["status"] == "success" {
        Ok(())
    } else {
        Err(v.to_string())
    }
}
fn fragment(line: &str) -> Result<String, String> {
    let line = line.trim().strip_prefix("data:").unwrap_or(line).trim();
    if !line.starts_with('{') {
        return Ok(String::new());
    }
    let v: Value = serde_json::from_str(line).map_err(err)?;
    if !v["error"].is_null() {
        return Err(v["error"].to_string());
    }
    Ok(v["choices"][0]["delta"]["content"]
        .as_str()
        .or_else(|| v["delta"]["text"].as_str())
        .unwrap_or_default()
        .into())
}
#[tauri::command]
pub async fn chat(
    app: AppHandle,
    provider: String,
    model: String,
    system: String,
    messages: Vec<Value>,
    approved: bool,
) -> Result<String, String> {
    let local = provider == "Ollama";
    if !local && !approved {
        return Err("Consent required".into());
    }
    if local && (model.contains("cloud") || !models().await?.contains(&model)) {
        return Err(
            "Select an installed local model / Seleziona un modello locale installato".into(),
        );
    }
    let endpoint = match provider.as_str() {
        "Ollama" => "http://127.0.0.1:11434/v1/chat/completions",
        "OpenAI" => "https://api.openai.com/v1/chat/completions",
        "Gemini" => "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "OpenRouter" => "https://openrouter.ai/api/v1/chat/completions",
        "Anthropic" => "https://api.anthropic.com/v1/messages",
        s if s.starts_with("https://") => s,
        _ => return Err("HTTPS required".into()),
    };
    let mut req = http()?.post(endpoint);
    let mut payload = json!({"model":model,"messages":messages,"stream":true});
    if provider == "Anthropic" {
        req = req
            .header("x-api-key", secret(&provider)?.get_password().map_err(err)?)
            .header("anthropic-version", "2023-06-01");
        payload["system"] = json!(system);
        payload["max_tokens"] = json!(4096);
    } else {
        if !local {
            req = req.bearer_auth(secret(&provider)?.get_password().map_err(err)?)
        }
        payload["messages"]
            .as_array_mut()
            .unwrap()
            .insert(0, json!({"role":"system","content":system}));
    }
    let mut res = req
        .json(&payload)
        .send()
        .await
        .map_err(err)?
        .error_for_status()
        .map_err(err)?;
    let mut buf = Vec::new();
    let mut result = String::new();
    while let Some(bytes) = res.chunk().await.map_err(err)? {
        buf.extend_from_slice(&bytes);
        if buf.len() > 2_000_000 || result.len() > 2_000_000 {
            return Err("Limit".into());
        }
        while let Some(i) = buf.iter().position(|&b| b == 10) {
            let chunk = fragment(std::str::from_utf8(&buf[..i]).map_err(err)?)?;
            buf.drain(..=i);
            if !chunk.is_empty() {
                app.emit_to("main", "token", &chunk).map_err(err)?;
                result.push_str(&chunk)
            }
        }
    }
    result.push_str(&fragment(std::str::from_utf8(&buf).map_err(err)?)?);
    if result.is_empty() {
        Err("Empty response".into())
    } else {
        Ok(result)
    }
}
#[test]
fn sse() {
    assert_eq!(
        fragment(r#"data: {"choices":[{"delta":{"content":"È"}}]}"#).unwrap(),
        "È"
    );
    assert!(fragment(r#"{"error":"x"}"#).is_err());
    assert_eq!(fragment("data: [DONE]").unwrap(), "");
}
