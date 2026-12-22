// Fixed-format PCM output from macOS speech. Never interpret text as shell input.
#[cfg(any(test, target_os = "macos"))]
fn sculpt(b: &mut [u8], pitch: f32, tone: f32, robot: bool) -> Result<(), String> {
    if b.len() < 44
        || &b[0..4] != b"RIFF"
        || &b[8..16] != b"WAVEfmt "
        || b[20..24] != [1, 0, 1, 0]
        || b[34] != 16
    {
        return Err("PCM".into());
    }
    let start = b
        .windows(4)
        .skip(36)
        .position(|w| w == b"data")
        .ok_or("WAVE")?
        + 44;
    let hz = (24000. * pitch.clamp(0.75, 1.35)) as u32;
    b[24..28].copy_from_slice(&hz.to_le_bytes());
    b[28..32].copy_from_slice(&(hz * 2).to_le_bytes());
    let mut low = 0.;
    let mut delay = vec![0.; 983];
    for (i, s) in b
        .get_mut(start..)
        .ok_or("audio")?
        .chunks_exact_mut(2)
        .enumerate()
    {
        let v = i16::from_le_bytes([s[0], s[1]]) as f32;
        low += 0.23 * (v - low);
        let mut y = v + (v - low) * tone.clamp(-0.7, 0.6);
        if robot {
            let j = i % delay.len();
            y = y * (0.78 + 0.22 * (i as f32 * 0.017).sin()) + delay[j] * 0.22;
            delay[j] = v;
        }
        s.copy_from_slice(&((y * 0.92) as i16).to_le_bytes());
    }
    Ok(())
}
#[cfg(target_os = "macos")]
struct Temp(std::path::PathBuf);
#[cfg(target_os = "macos")]
impl Drop for Temp {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(self.0.join("speech.wav"));
        let _ = std::fs::remove_dir(&self.0);
    }
}
#[tauri::command]
pub async fn say(
    text: String,
    voice: String,
    rate: u32,
    pitch: f32,
    tone: f32,
    robot: bool,
) -> Result<(), String> {
    #[cfg(target_os = "macos")]
    {
        use ring::rand::{SecureRandom, SystemRandom};
        use std::{
            fs,
            io::Write,
            os::unix::fs::DirBuilderExt,
            process::{Command, Stdio},
        };
        let mut id = [0; 16];
        SystemRandom::new()
            .fill(&mut id)
            .map_err(|e| e.to_string())?;
        let path = std::env::temp_dir().join(format!("neko-{:x}", u128::from_le_bytes(id)));
        fs::DirBuilder::new()
            .mode(0o700)
            .create(&path)
            .map_err(|e| e.to_string())?;
        let temp = Temp(path);
        let wav = temp.0.join("speech.wav");
        let mut c = Command::new("/usr/bin/say");
        if !voice.is_empty() {
            c.arg("-v").arg(voice);
        }
        let mut p = c
            .args(["-r", &rate.clamp(90, 260).to_string(), "-o"])
            .arg(&wav)
            .args(["--file-format=WAVE", "--data-format=LEI16@24000"])
            .stdin(Stdio::piped())
            .spawn()
            .map_err(|e| e.to_string())?;
        p.stdin
            .take()
            .ok_or("stdin")?
            .write_all(
                text.replace("[[", " ")
                    .chars()
                    .take(3500)
                    .collect::<String>()
                    .as_bytes(),
            )
            .map_err(|e| e.to_string())?;
        if !p.wait().map_err(|e| e.to_string())?.success() {
            return Err("Speech synthesis".into());
        }
        let mut bytes = fs::read(&wav).map_err(|e| e.to_string())?;
        sculpt(&mut bytes, pitch, tone, robot)?;
        fs::write(&wav, bytes).map_err(|e| e.to_string())?;
        if Command::new("/usr/bin/afplay")
            .arg(&wav)
            .status()
            .map_err(|e| e.to_string())?
            .success()
        {
            return Ok(());
        }
    }
    Err("Voice unavailable".into())
}
#[test]
fn voice_pcm() {
    let mut wave = vec![0; 128];
    wave[..4].copy_from_slice(b"RIFF");
    wave[8..16].copy_from_slice(b"WAVEfmt ");
    wave[20] = 1;
    wave[22] = 1;
    wave[34] = 16;
    wave[36..40].copy_from_slice(b"data");
    wave[45] = 12;
    sculpt(&mut wave, 1.2, 0.35, true).unwrap();
    assert_eq!(&wave[24..28], &28800u32.to_le_bytes());
    assert_ne!(wave[45], 12);
    assert!(sculpt(&mut [], 1., 0., false).is_err())
}
