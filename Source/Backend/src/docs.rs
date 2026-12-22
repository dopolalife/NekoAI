//! Local, bounded document previews. Nothing returned by an AI is executed here.
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{
    collections::HashSet,
    fs::{self, File, OpenOptions},
    io::{Cursor, Read, Write},
    path::{Path, PathBuf},
    process::{Command, Stdio},
    sync::Mutex,
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};
use tauri::Manager;

type Res<T> = Result<T, String>;
const LIMIT: u64 = 24 * 1024 * 1024;
static LOCK: Mutex<()> = Mutex::new(());
fn err(e: impl std::fmt::Display) -> String {
    e.to_string()
}
fn digest(data: &[u8]) -> String {
    format!("{:x}", Sha256::digest(data))
}
fn load(p: &Path) -> Res<Vec<u8>> {
    let m = p.symlink_metadata().map_err(err)?;
    if !m.is_file() || m.len() > LIMIT {
        return Err("Only regular files up to 24 MiB".into());
    }
    let mut b = Vec::new();
    File::open(p)
        .map_err(err)?
        .take(LIMIT + 1)
        .read_to_end(&mut b)
        .map_err(err)?;
    if b.len() as u64 > LIMIT {
        return Err("File too large".into());
    }
    Ok(b)
}
fn clip(s: &str) -> String {
    s.chars().take(12000).collect::<String>().trim().to_owned()
}

pub fn pdf_worker() -> bool {
    if std::env::args_os().nth(1).as_deref() != Some(std::ffi::OsStr::new("--neko-extract-pdf")) {
        return false;
    }
    let mut data = Vec::new();
    if std::io::stdin()
        .take(LIMIT + 1)
        .read_to_end(&mut data)
        .is_ok()
        && data.len() as u64 <= LIMIT
    {
        if let Ok(s) = pdf_extract::extract_text_from_mem(&data) {
            print!("{}", clip(&s))
        }
    }
    true
}

fn subprocess(data: &[u8], pdf: bool) -> Res<String> {
    let mut cmd = if pdf {
        let mut c = Command::new(std::env::current_exe().map_err(err)?);
        c.arg("--neko-extract-pdf");
        c
    } else {
        #[cfg(target_os = "macos")]
        let paths = ["/opt/homebrew/bin/tesseract", "/usr/local/bin/tesseract"];
        #[cfg(target_os = "windows")]
        let paths = [r"C:\Program Files\Tesseract-OCR\tesseract.exe"];
        #[cfg(not(any(target_os = "windows", target_os = "macos")))]
        let paths = ["/usr/bin/tesseract"];
        let path = paths
            .iter()
            .find(|p| Path::new(p).is_file())
            .ok_or("OCR • Tesseract required")?;
        let mut c = Command::new(path);
        c.args(["stdin", "stdout"]);
        c
    };
    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x08000000);
    }
    let mut child = cmd
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .map_err(err)?;
    let mut input = child.stdin.take().ok_or("stdin")?;
    let out = child.stdout.take().ok_or("stdout")?;
    let bytes = data.to_vec();
    let writer = std::thread::spawn(move || input.write_all(&bytes));
    let reader = std::thread::spawn(move || {
        let mut b = Vec::new();
        out.take(65536).read_to_end(&mut b).map_err(err)?;
        Ok::<String, String>(clip(&String::from_utf8_lossy(&b)))
    });
    let t = Instant::now();
    loop {
        if let Some(status) = child.try_wait().map_err(err)? {
            if !status.success() {
                return Err("Read error".into());
            }
            break;
        }
        if t.elapsed() > Duration::from_secs(12) {
            let _ = child.kill();
            let _ = child.wait();
            return Err("Timeout".into());
        }
        std::thread::sleep(Duration::from_millis(40));
    }
    writer.join().map_err(|_| "stdin")?.map_err(err)?;
    let s = reader.join().map_err(|_| "stdout")??;
    if s.is_empty() {
        Err("No text".into())
    } else {
        Ok(s)
    }
}

fn office(data: &[u8], ext: &str) -> Res<String> {
    use quick_xml::{events::Event, Reader};
    let mut zip = zip::ZipArchive::new(Cursor::new(data)).map_err(err)?;
    if zip.len() > 2048 {
        return Err("Too many entries".into());
    }
    let mut budget = 8 * 1024 * 1024;
    let mut output = String::new();
    let mut shared = Vec::<String>::new();
    let mut names = zip
        .file_names()
        .filter(|n| match ext {
            "docx" => *n == "word/document.xml",
            "xlsx" => {
                *n == "xl/sharedStrings.xml"
                    || n.starts_with("xl/worksheets/sheet") && n.ends_with(".xml")
            }
            "pptx" => n.starts_with("ppt/slides/slide") && n.ends_with(".xml"),
            _ => false,
        })
        .map(String::from)
        .collect::<Vec<_>>();
    names.sort_by_key(|s| (s.len(), s.clone()));
    for name in names {
        let mut buf = Vec::new();
        zip.by_name(&name)
            .map_err(err)?
            .take(budget + 1)
            .read_to_end(&mut buf)
            .map_err(err)?;
        budget = budget.checked_sub(buf.len() as u64).ok_or("XML limit")?;
        let mut r = Reader::from_reader(buf.as_slice());
        let (mut text, mut index) = (false, false);
        let mut item = String::new();
        let dict = name == "xl/sharedStrings.xml";
        loop {
            match r.read_event().map_err(err)? {
                Event::Start(e) => match e.local_name().as_ref() {
                    b"c" => {
                        index = e
                            .attributes()
                            .flatten()
                            .any(|a| a.key.as_ref() == b"t" && a.value.as_ref() == b"s")
                    }
                    b"t" | b"v" => text = true,
                    _ => (),
                },
                Event::Text(e) if text => {
                    let v = e.unescape().map_err(err)?;
                    if dict {
                        item.push_str(&v)
                    } else if index {
                        if let Some(s) = v.parse::<usize>().ok().and_then(|i| shared.get(i)) {
                            output.push_str(s)
                        }
                    } else {
                        output.push_str(&v)
                    }
                }
                Event::End(e) => match e.local_name().as_ref() {
                    b"t" | b"v" => text = false,
                    b"si" => shared.push(std::mem::take(&mut item)),
                    b"c" => output.push('\t'),
                    b"p" | b"row" => output.push('\n'),
                    _ => (),
                },
                Event::DocType(_) => return Err("DTD".into()),
                Event::Eof => break,
                _ => (),
            }
            if output.len() > 48000 {
                return Ok(clip(&output));
            }
        }
    }
    Ok(clip(&output))
}

#[derive(Serialize)]
pub struct Preview {
    source: PathBuf,
    hash: String,
    name: String,
    folder: String,
    text: String,
    dates: Vec<String>,
    duplicate: bool,
    warning: String,
}
fn gather(
    p: &Path,
    depth: u8,
    files: &mut Vec<PathBuf>,
    issues: &mut Vec<String>,
    budget: &mut usize,
) {
    if *budget == 0 {
        return;
    }
    *budget -= 1;
    if files.len() >= 100 || issues.len() >= 100 || depth > 5 {
        return;
    }
    let Ok(meta) = p.symlink_metadata() else {
        issues.push(p.display().to_string());
        return;
    };
    if meta.is_file() {
        files.push(p.into())
    } else if meta.is_dir() {
        let Ok(entries) = p.read_dir() else {
            issues.push(p.display().to_string());
            return;
        };
        for entry in entries.take(500).flatten() {
            if files.len() >= 100 || *budget == 0 {
                break;
            }
            if !entry.file_name().to_string_lossy().starts_with('.') {
                gather(&entry.path(), depth + 1, files, issues, budget)
            }
        }
    } else {
        issues.push(p.display().to_string())
    }
}
#[tauri::command]
pub async fn inspect_documents(
    paths: Vec<PathBuf>,
    ocr: bool,
    en: bool,
) -> Res<(Vec<Preview>, Vec<String>)> {
    tauri::async_runtime::spawn_blocking(move || inspect(paths, ocr, en))
        .await
        .map_err(err)?
}
fn inspect(paths: Vec<PathBuf>, ocr: bool, en: bool) -> Res<(Vec<Preview>, Vec<String>)> {
    let (mut files, mut issues, mut rows, mut seen) =
        (Vec::new(), Vec::new(), Vec::new(), HashSet::new());
    let date = regex::Regex::new(
        r"\b(?:20\d\d[-/.][01]?\d[-/.][0-3]?\d|[0-3]?\d[-/.][01]?\d[-/.]20\d\d)\b",
    )
    .map_err(err)?;
    let mut budget = 2000;
    for p in paths.into_iter().take(100) {
        gather(&p, 0, &mut files, &mut issues, &mut budget)
    }
    if budget == 0 {
        issues.push("Limit: 2000".into())
    }
    let mut total = 0;
    for source in files {
        let data = match load(&source) {
            Ok(d) => d,
            Err(e) => {
                issues.push(format!("{} • {}", source.display(), e));
                continue;
            }
        };
        total += data.len();
        if total > 256 * 1024 * 1024 {
            issues.push("256 MiB".into());
            break;
        }
        let hash = digest(&data);
        let duplicate = !seen.insert(hash.clone());
        let name = source
            .file_name()
            .ok_or("Name")?
            .to_string_lossy()
            .into_owned();
        let ext = source
            .extension()
            .unwrap_or_default()
            .to_string_lossy()
            .to_lowercase();
        let image = matches!(
            ext.as_str(),
            "png" | "jpeg" | "jpg" | "webp" | "tif" | "tiff"
        );
        let preview = match ext.as_str() {
            "txt" | "csv" | "md" | "log" | "json" | "tsv" => Ok(clip(&String::from_utf8_lossy(
                &data[..data.len().min(48000)],
            ))),
            "docx" | "pptx" | "xlsx" => office(&data, &ext),
            "pdf" => subprocess(&data, true),
            _ if image && ocr => subprocess(&data, false),
            _ => Err(if en {
                "Name only".into()
            } else {
                "Solo nome".into()
            }),
        };
        let warning = preview.as_ref().err().cloned().unwrap_or_default();
        let text = preview.unwrap_or_default();
        let key = format!("{name} {text}").to_lowercase();
        let dates: Vec<String> = date
            .find_iter(&key)
            .take(10)
            .map(|m| m.as_str().into())
            .collect();
        let cat = if ["fattura", "invoice", "ricevuta", "receipt", "bonifico"]
            .iter()
            .any(|k| key.contains(k))
        {
            ("Contabilità", "Finance")
        } else if key.contains("contratt") || key.contains("contract") {
            ("Contratti", "Contracts")
        } else if image {
            ("Immagini", "Images")
        } else if matches!(ext.as_str(), "csv" | "xlsx" | "tsv") {
            ("Tabelle", "Tables")
        } else if ext == "pptx" {
            ("Presentazioni", "Slides")
        } else {
            ("Documenti", "Documents")
        };
        let folder = if en { cat.1 } else { cat.0 }.to_string();
        let name = match dates.first() {
            Some(d) if !name.contains(d) => {
                format!("{}_{}_{}", d.replace(['/', '.'], "-"), folder, name)
            }
            _ => name,
        };
        rows.push(Preview {
            source,
            hash,
            name,
            folder,
            text,
            dates,
            duplicate,
            warning,
        })
    }
    Ok((rows, issues))
}

#[derive(Deserialize, Clone)]
pub struct Plan {
    source: PathBuf,
    hash: String,
    name: String,
    folder: String,
}
#[derive(Serialize, Deserialize)]
struct Entry {
    source: PathBuf,
    copy: PathBuf,
    hash: String,
}
#[derive(Serialize, Deserialize)]
struct Batch {
    time: u64,
    entries: Vec<Entry>,
}
#[derive(Serialize, Default)]
pub struct ResultInfo {
    count: usize,
    issues: Vec<String>,
}
#[derive(Serialize)]
pub struct Log {
    time: u64,
    count: usize,
}

fn component(value: &str) -> bool {
    let head = value.split('.').next().unwrap_or("").trim().to_uppercase();
    !(value.is_empty()
        || value.trim() != value
        || value.starts_with('.')
        || value.ends_with('.')
        || value.len() > 240
        || value.contains(['/', '\\', ':', '*', '?', '"', '<', '>', '|'])
        || value
            .chars()
            .any(|c| c.is_control() || matches!(c,'\u{202a}'..='\u{202e}'|'\u{2066}'..='\u{2069}'))
        || matches!(head.as_str(), "CON" | "PRN" | "AUX" | "NUL")
        || ((head.starts_with("COM") || head.starts_with("LPT")) && head.len() == 4))
}
fn copy_one(root: &Path, p: &Plan) -> Res<Entry> {
    if !component(&p.folder)
        || !component(&p.name)
        || Path::new(&p.name).extension() != p.source.extension()
    {
        return Err("Invalid name / extension".into());
    }
    let bytes = load(&p.source)?;
    if digest(&bytes) != p.hash {
        return Err("Source changed".into());
    }
    let dir = root.join(&p.folder);
    if !dir.try_exists().map_err(err)? {
        fs::create_dir(&dir).map_err(err)?
    }
    if !dir.symlink_metadata().map_err(err)?.is_dir()
        || dir.canonicalize().map_err(err)?.parent() != Some(root)
    {
        return Err("Unsafe destination".into());
    }
    let copy = dir.join(&p.name);
    let mut file = OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&copy)
        .map_err(err)?;
    if let Err(e) = file.write_all(&bytes).and_then(|_| file.sync_all()) {
        drop(file);
        let _ = fs::remove_file(&copy);
        return Err(err(e));
    }
    Ok(Entry {
        source: p.source.clone(),
        copy: copy.canonicalize().map_err(err)?,
        hash: p.hash.clone(),
    })
}
fn store(app: &tauri::AppHandle) -> Res<PathBuf> {
    let d = app.path().app_data_dir().map_err(err)?.join("organizer");
    fs::create_dir_all(&d).map_err(err)?;
    Ok(d)
}
fn journal_key() -> Res<[u8; 32]> {
    #[cfg(test)]
    let seed = [81u8; 32];
    #[cfg(not(test))]
    let seed = crate::vault::key()?;
    use ring::hmac;
    let k = hmac::Key::new(hmac::HMAC_SHA256, &seed);
    hmac::sign(&k, b"org.nekoai.companion/organizer/v1")
        .as_ref()
        .try_into()
        .map_err(err)
}
fn save_batch(d: &Path, b: &Batch) -> Res<()> {
    let tmp = d.join(format!("{}.tmp", b.time));
    let bytes = crate::vault::crypt(&journal_key()?, serde_json::to_vec(b).map_err(err)?, true)?;
    let mut f = OpenOptions::new()
        .create_new(true)
        .write(true)
        .open(&tmp)
        .map_err(err)?;
    f.write_all(&bytes).map_err(err)?;
    f.sync_all().map_err(err)?;
    drop(f);
    fs::rename(tmp, d.join(format!("{}.nklog", b.time))).map_err(err)
}
fn get_batch(p: &Path) -> Res<Batch> {
    let bytes = crate::vault::crypt(&journal_key()?, load(p)?, false)?;
    let b: Batch = serde_json::from_slice(&bytes).map_err(err)?;
    if p.file_name() != Some(std::ffi::OsStr::new(&format!("{}.nklog", b.time))) {
        return Err("Invalid log".into());
    }
    Ok(b)
}

#[tauri::command]
pub fn document_log(app: tauri::AppHandle) -> Res<Vec<Log>> {
    let d = store(&app)?;
    let mut result = Vec::new();
    for file in d.read_dir().map_err(err)?.flatten() {
        if file.path().extension() == Some("nklog".as_ref()) {
            let b = get_batch(&file.path())?;
            if !b.entries.is_empty() {
                result.push(Log {
                    time: b.time,
                    count: b.entries.len(),
                })
            }
        }
    }
    result.sort_by_key(|l| std::cmp::Reverse(l.time));
    Ok(result)
}
#[tauri::command]
pub async fn copy_documents(
    app: tauri::AppHandle,
    root: PathBuf,
    plans: Vec<Plan>,
) -> Res<ResultInfo> {
    tauri::async_runtime::spawn_blocking(move || copy_all(&store(&app)?, &root, &plans))
        .await
        .map_err(err)?
}
fn copy_all(d: &Path, root: &Path, plans: &[Plan]) -> Res<ResultInfo> {
    let _guard = LOCK.lock().map_err(err)?;
    if plans.len() > 100 || !root.symlink_metadata().map_err(err)?.is_dir() {
        return Err("Invalid selection".into());
    }
    let root = root.canonicalize().map_err(err)?;
    let mut batch = Batch {
        time: SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(err)?
            .as_millis() as u64,
        entries: vec![],
    };
    if d.join(format!("{}.nklog", batch.time)).exists() {
        return Err("Busy".into());
    }
    save_batch(d, &batch)?;
    let mut info = ResultInfo::default();
    for p in plans {
        match copy_one(&root, p) {
            Ok(entry) => {
                batch.entries.push(entry);
                save_batch(d, &batch)?;
                info.count += 1
            }
            Err(e) => info.issues.push(format!("{} • {}", p.name, e)),
        }
    }
    Ok(info)
}
#[tauri::command]
pub async fn undo_documents(app: tauri::AppHandle, time: u64) -> Res<ResultInfo> {
    tauri::async_runtime::spawn_blocking(move || undo(&store(&app)?, time))
        .await
        .map_err(err)?
}
fn undo(d: &Path, time: u64) -> Res<ResultInfo> {
    let _guard = LOCK.lock().map_err(err)?;
    let mut b = get_batch(&d.join(format!("{time}.nklog")))?;
    let mut info = ResultInfo::default();
    b.entries.retain(|e| {
        if !matches!(e.copy.try_exists(), Ok(false)) {
            if e.copy.canonicalize().ok().as_deref() == Some(e.copy.as_path())
                && e.copy != e.source
                && load(&e.source).map(|v| digest(&v)) == Ok(e.hash.clone())
                && load(&e.copy).map(|v| digest(&v)) == Ok(e.hash.clone())
                && fs::remove_file(&e.copy).is_ok()
            {
                info.count += 1;
                return false;
            }
            info.issues.push(e.copy.display().to_string());
            return true;
        }
        false
    });
    save_batch(d, &b)?;
    Ok(info)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn unsafe_names() {
        for n in [
            "",
            ".",
            "..",
            "a/../b",
            "c:\\evil",
            "evil.tab.",
            "NUL",
            "COM1.txt",
            "evil\u{202e}exe.txt",
        ] {
            assert!(!component(n))
        }
        assert!(component("Riepilogo attività.xlsx"));
    }
    #[test]
    fn roundtrip() {
        let dir = std::env::temp_dir().join(format!(
            "neko-test-{}-{}",
            std::process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir(&dir).unwrap();
        let source = dir.join("a.txt");
        fs::write(&source, "Fattura 2026-07-14").unwrap();
        let (rows, _) = inspect(vec![source.clone(), source.clone()], false, false).unwrap();
        assert_eq!(rows[0].folder, "Contabilità");
        assert_eq!(rows[0].dates, ["2026-07-14"]);
        assert!(rows[1].duplicate);
        let mut p = Plan {
            source: source.clone(),
            folder: "Doc".into(),
            hash: rows[0].hash.clone(),
            name: "a.txt".into(),
        };
        let root = dir.canonicalize().unwrap();
        let copy = root.join("Doc/a.txt");
        let r = copy_all(&dir, &root, &[p.clone(), p.clone()]).unwrap();
        assert_eq!(r.count, 1);
        assert_eq!(r.issues.len(), 1);
        let f = dir
            .read_dir()
            .unwrap()
            .flatten()
            .map(|e| e.path())
            .find(|p| p.extension() == Some("nklog".as_ref()))
            .unwrap();
        let time = get_batch(&f).unwrap().time;
        let mut bytes = fs::read(&f).unwrap();
        assert!(!String::from_utf8_lossy(&bytes).contains("a.txt"));
        bytes[16] ^= 1;
        fs::write(&f, &bytes).unwrap();
        assert!(undo(&dir, time).is_err());
        assert!(copy.exists());
        bytes[16] ^= 1;
        fs::write(&f, &bytes).unwrap();
        fs::write(&copy, "changed").unwrap();
        assert_eq!(undo(&dir, time).unwrap().count, 0);
        assert!(copy.exists());
        fs::copy(&source, &copy).unwrap();
        assert_eq!(undo(&dir, time).unwrap().count, 1);
        assert!(!copy.exists() && source.exists());
        p.name = "a.exe".into();
        assert!(copy_one(&root, &p).is_err());
        p.name = "a.txt".into();
        p.folder = "../".into();
        assert!(copy_one(&root, &p).is_err());
        #[cfg(unix)]
        {
            std::os::unix::fs::symlink(&dir, dir.join("link")).unwrap();
            p.folder = "link".into();
            assert!(copy_one(&root, &p).is_err());
        }
        fs::remove_dir_all(dir).unwrap();
    }

    fn package(parts: &[(&str, &str)]) -> Vec<u8> {
        let mut writer = zip::ZipWriter::new(Cursor::new(Vec::new()));
        for (name, xml) in parts {
            writer
                .start_file(*name, zip::write::SimpleFileOptions::default())
                .unwrap();
            writer.write_all(xml.as_bytes()).unwrap();
        }
        writer.finish().unwrap().into_inner()
    }
    #[test]
    fn office_preview() {
        let doc = package(&[(
            "word/document.xml",
            "<w:p><w:r><w:t>Neko &amp; Kuro</w:t></w:r></w:p>",
        )]);
        assert_eq!(office(&doc, "docx").unwrap(), "Neko & Kuro");
        let slides = package(&[
            ("ppt/slides/slide2.xml", "<a:p><a:t>World</a:t></a:p>"),
            ("ppt/slides/slide1.xml", "<a:p><a:t>Hello</a:t></a:p>"),
        ]);
        assert_eq!(office(&slides, "pptx").unwrap(), "Hello\nWorld");
        let sheet = package(&[
            (
                "xl/worksheets/sheet1.xml",
                r#"<row><c t="s"><v>0</v></c><c><v>42</v></c></row>"#,
            ),
            ("xl/sharedStrings.xml", "<sst><si><t>Hello</t></si></sst>"),
        ]);
        assert_eq!(office(&sheet, "xlsx").unwrap(), "Hello\t42");
    }
    #[test]
    fn unsafe_xml() {
        let doc = package(&[("word/document.xml", "<!DOCTYPE test><w:p/>")]);
        assert!(office(&doc, "docx").is_err());
        assert!(office(b"invalid", "docx").is_err());
    }
}
