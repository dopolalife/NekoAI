use base64::{engine::general_purpose::STANDARD, Engine};
use ring::{
    aead::*,
    rand::{SecureRandom, SystemRandom},
};
use rusqlite::{Connection, OptionalExtension};
use std::sync::Mutex;
use tauri::Manager;
fn err(e: impl std::fmt::Display) -> String {
    e.to_string()
}
static CACHE: Mutex<Option<[u8; 32]>> = Mutex::new(None);
pub fn key() -> Result<[u8; 32], String> {
    let mut guard = CACHE.lock().map_err(err)?;
    if let Some(k) = *guard {
        return Ok(k);
    }
    let entry = keyring::Entry::new("org.nekoai.companion", "vault").map_err(err)?;
    let k = match entry.get_password() {
        Ok(v) => STANDARD
            .decode(v)
            .map_err(err)?
            .try_into()
            .map_err(|_| "Key")?,
        Err(keyring::Error::NoEntry) => {
            let mut b = [0; 32];
            SystemRandom::new().fill(&mut b).map_err(err)?;
            entry.set_password(&STANDARD.encode(b)).map_err(err)?;
            b
        }
        Err(e) => return Err(err(e)),
    };
    *guard = Some(k);
    Ok(k)
}
pub fn crypt(k: &[u8; 32], mut bytes: Vec<u8>, save: bool) -> Result<Vec<u8>, String> {
    let cipher = LessSafeKey::new(UnboundKey::new(&AES_256_GCM, k).map_err(err)?);
    if save {
        let mut n = [0; 12];
        SystemRandom::new().fill(&mut n).map_err(err)?;
        cipher
            .seal_in_place_append_tag(Nonce::assume_unique_for_key(n), Aad::empty(), &mut bytes)
            .map_err(err)?;
        return Ok([n.to_vec(), bytes].concat());
    }
    if bytes.len() < 28 {
        return Err("Invalid record".into());
    }
    let n = Nonce::try_assume_unique_for_key(&bytes[..12]).map_err(err)?;
    Ok(cipher
        .open_in_place(n, Aad::empty(), &mut bytes[12..])
        .map_err(err)?
        .to_vec())
}
#[tauri::command]
pub fn vault(app: tauri::AppHandle, data: Option<String>) -> Result<String, String> {
    let dir = app.path().app_data_dir().map_err(err)?;
    std::fs::create_dir_all(&dir).map_err(err)?;
    let db = Connection::open(dir.join("neko.sqlite")).map_err(err)?;
    db.execute_batch("CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY, payload BLOB)")
        .map_err(err)?;
    if let Some(s) = data {
        db.execute(
            "REPLACE INTO state VALUES(1,?)",
            [crypt(&key()?, s.into_bytes(), true)?],
        )
        .map_err(err)?;
        return Ok(String::new());
    }
    let row: Option<Vec<u8>> = db
        .query_row("SELECT payload FROM state WHERE id=1", [], |r| r.get(0))
        .optional()
        .map_err(err)?;
    match row {
        Some(b) => String::from_utf8(crypt(&key()?, b, false)?).map_err(err),
        None => Ok(String::new()),
    }
}
#[test]
fn roundtrip() {
    let mut b = crypt(&[7; 32], b"gatto".to_vec(), true).unwrap();
    assert_eq!(crypt(&[7; 32], b.clone(), false).unwrap(), b"gatto");
    b[13] ^= 1;
    assert!(crypt(&[7; 32], b, false).is_err())
}
