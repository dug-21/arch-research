// D3 synthetic smoke (workflow-harness-016, FINDINGS-W4 §3). std-only: no registry fetch.
// One binary, three modes: serve <addr> | health <addr> | probe <addr> <nonce-file> <out-file>
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::{env, fs, process, thread, time::Duration};

fn ask(addr: &str, line: &str) -> std::io::Result<String> {
    let mut s = TcpStream::connect(addr)?;
    s.set_read_timeout(Some(Duration::from_secs(5)))?;
    s.write_all(format!("{line}\n").as_bytes())?;
    let mut r = String::new();
    BufReader::new(s).read_line(&mut r)?;
    Ok(r.trim_end().to_string())
}

fn serve(addr: &str) {
    let l = TcpListener::bind(addr).expect("bind");
    let mut count: u64 = 0;
    for c in l.incoming().flatten() {
        let mut line = String::new();
        if BufReader::new(&c).read_line(&mut line).is_err() { continue; }
        let line = line.trim_end();
        let reply = if line == "health" {
            "ok".to_string()
        } else if let Some(n) = line.strip_prefix("ping ") {
            count += 1;
            format!("pong:{n}:{count}")
        } else {
            "err".to_string()
        };
        let _ = (&c).write_all(format!("{reply}\n").as_bytes());
    }
}

fn probe(addr: &str, nonce_file: &str, out: &str) -> i32 {
    let nonce = fs::read_to_string(nonce_file).expect("nonce").trim().to_string();
    let mut healthy = false;
    for _ in 0..50 {
        if ask(addr, "health").map(|r| r == "ok").unwrap_or(false) { healthy = true; break; }
        thread::sleep(Duration::from_millis(200));
    }
    if !healthy { eprintln!("server never healthy"); return 2; }
    let mut got = String::new();
    let mut ok = true;
    for i in 1..=3 {
        let r = ask(addr, &format!("ping {nonce}")).unwrap_or_default();
        ok &= r == format!("pong:{nonce}:{i}");
        got.push_str(&r);
        got.push('\n');
    }
    fs::write(out, &got).expect("write out");
    if ok { 0 } else { eprintln!("sequence mismatch"); 1 }
}

fn main() {
    let a: Vec<String> = env::args().collect();
    let code = match a.get(1).map(String::as_str) {
        Some("serve") if a.len() == 3 => { serve(&a[2]); 0 }
        Some("health") if a.len() == 3 => if ask(&a[2], "health").map(|r| r == "ok").unwrap_or(false) { 0 } else { 1 },
        Some("probe") if a.len() == 5 => probe(&a[2], &a[3], &a[4]),
        _ => { eprintln!("usage: d3 serve|health <addr> | probe <addr> <nonce-file> <out-file>"); 64 }
    };
    process::exit(code);
}
