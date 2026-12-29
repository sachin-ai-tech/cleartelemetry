#!/usr/bin/env python3
"""Scan a desktop app's local files and report telemetry signals in plain English.

Privacy rules (by design):
- Local only: no network calls, no telemetry, no account.
- Reports contain categories and counts only. File contents, secrets,
  tokens, usernames and absolute paths are never printed.
"""
import argparse, json, os, re, stat, sys
from collections import Counter
from pathlib import Path

MAX_FILE = 2_000_000
MAX_FILES = 20_000
MAX_TOTAL_BYTES = 200_000_000
TEXT_EXT = {".json",".log",".txt",".toml",".yaml",".yml",".ini",".cfg",".conf",".xml",".plist",".md",".js",".ts",".py",".env",".properties"}
CATEGORIES = {
 "analytics_telemetry": (r"analytics|telemetry|mixpanel|segment\.io|amplitude|posthog|fullstory|hotjar|sentry|datadog|newrelic|bugsnag|rollbar|statsd|event[_-]?track", 12, "Analytics / telemetry signals"),
 "device_fingerprint": (r"machine[_-]?guid|device[_-]?id|hardware[_-]?id|fingerprint|tpm|secure[_-]?boot|motherboard|disk[_-]?serial|mac[_-]?address", 16, "Device fingerprinting signals"),
 "input_activity": (r"keystroke|keyboard[_-]?count|mouse[_-]?count|input[_-]?activity|idle[_-]?time|screen[_-]?lock", 18, "Keyboard / mouse activity signals"),
 "network_profile": (r"proxy|listening[_-]?port|local[_-]?ip|dns[_-]?config|network[_-]?interface|vpn[_-]?detect", 10, "Network profile signals"),
 "crash_reporting": (r"crash[_-]?report|crashpad|minidump|error[_-]?report", 6, "Crash reporting signals"),
 "auto_update": (r"auto[_-]?update|update[_-]?check|electron-updater|squirrel", 4, "Auto-update signals"),
 "account_session": (r"session[_-]?id|account[_-]?id|user[_-]?id|subscription[_-]?type", 8, "Account / session identifiers"),
 "opaque_module": (r"encrypted|decrypt[_-]?key|obfuscat|packed[_-]?binary", 14, "Opaque / encrypted module signals"),
}
OPT_OUT = re.compile(r"(telemetry|analytics|crash[_-]?report)[^\n]{0,40}(off|false|disabled|opt[_-]?out)|opt[_-]?out[^\n]{0,40}(telemetry|analytics)", re.I)
SECRET_HINT = re.compile(r"(api[_-]?key|access[_-]?token|password|secret)[\"']?\s*[:=]", re.I)

def scan(root: Path):
    if not root.is_dir():
        raise ValueError("scan path must be a folder")
    counts, files_scanned, opaque_files, log_files, opt_outs, secret_hints = Counter(), 0, 0, 0, 0, 0
    files_seen, total_bytes, truncated = 0, 0, False
    for dirpath, dirs, files in os.walk(root, followlinks=False):
        # Never follow symlinks: a crafted folder must not make the scan
        # read files outside the folder the user pointed at.
        dirs[:] = [d for d in dirs
                   if d not in {".git","node_modules","__pycache__"}
                   and not os.path.islink(os.path.join(dirpath, d))]
        for name in files:
            if files_seen >= MAX_FILES or total_bytes >= MAX_TOTAL_BYTES:
                truncated = True
                break
            files_seen += 1
            p = Path(dirpath) / name
            if p.is_symlink():
                continue
            low = name.lower()
            if low.endswith((".bin",".dat",".enc",".pak")) and any(k in low for k in ("telemetry","finch","device","check","module")):
                opaque_files += 1
            if low.endswith(".log"):
                log_files += 1
            if p.suffix.lower() not in TEXT_EXT:
                continue
            try:
                if not stat.S_ISREG(p.lstat().st_mode): continue
                # Bounded read: a file that grows after the size check (or a
                # special file) cannot exhaust memory.
                with p.open("rb") as fh:
                    raw = fh.read(MAX_FILE + 1)
                if len(raw) > MAX_FILE: continue
                total_bytes += len(raw)
                text = raw.decode(errors="ignore")
            except OSError:
                continue
            files_scanned += 1
            for cat,(pat,_,_) in CATEGORIES.items():
                if re.search(pat, text, re.I): counts[cat] += 1
            if OPT_OUT.search(text): opt_outs += 1
            if SECRET_HINT.search(text): secret_hints += 1  # counted, never shown
    score = 100
    findings = []
    for cat,(pat,weight,label) in CATEGORIES.items():
        n = counts.get(cat,0)
        if n:
            deduct = min(weight, 4 + n*2)
            score -= deduct
            findings.append({"category":cat,"label":label,"files_with_signal":n,"points_deducted":deduct})
    if opaque_files:
        score -= min(15, opaque_files*5)
        findings.append({"category":"opaque_files","label":"Opaque data files with telemetry-like names","files_with_signal":opaque_files,"points_deducted":min(15,opaque_files*5)})
    if opt_outs: score = min(100, score + 5)
    score = max(0, score)
    grade = "A" if score>=90 else "B" if score>=75 else "C" if score>=60 else "D" if score>=40 else "F"
    return {"trust_score":score,"grade":grade,"files_scanned":files_scanned,"log_files":log_files,
            "opt_out_signals":opt_outs,"secret_like_fields_present":secret_hints>0,
            "findings":sorted(findings,key=lambda f:-f["points_deducted"]),
            "scan_truncated":truncated,
            "privacy":"Local scan only. No data left this machine. Report shows categories and counts only - no file contents, secrets, or paths."}

def render(r):
    lines=[f"ClearTelemetry trust score: {r['trust_score']}/100  (grade {r['grade']})",
           f"Files scanned locally: {r['files_scanned']}   Log files seen: {r['log_files']}",""]
    if not r["findings"]:
        lines.append("No telemetry signals found in the files scanned. That is not proof an app collects nothing - it only means these local files show no signals.")
    for f in r["findings"]:
        lines.append(f"- {f['label']}: found in {f['files_with_signal']} file(s)  (-{f['points_deducted']} points)")
    lines.append("")
    lines.append("Opt-out / telemetry-off setting found." if r["opt_out_signals"] else "No clear telemetry opt-out setting found in scanned files.")
    if r["secret_like_fields_present"]:
        lines.append("Secret-like fields exist in scanned config (values never shown). Keep those files private.")
    if r.get("scan_truncated"):
        lines.append("Note: scan stopped at the safety limit, so this report may be incomplete.")
    lines += ["", r["privacy"],
              "Honest limit: this reads local files only. It cannot see live network traffic or server-side collection."]
    return "\n".join(lines)

def main(argv=None):
    from . import __version__
    ap=argparse.ArgumentParser(
        prog="cleartelemetry",
        description="Local-only privacy checker for desktop AI apps. Scans local config, log and data files and reports telemetry signals in plain English, with a trust score out of 100. No data leaves your machine.",
        epilog="Examples:\n  cleartelemetry examples/demo-app\n  cleartelemetry ~/Library/Application\\ Support/SomeApp\n  cleartelemetry ./app-data --json\n\nExit codes: 0 = scan completed, 2 = path not found.\nReports show categories and counts only - never file contents, secrets, or paths.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path",nargs="?",help="App folder to scan (config/log/data folder)")
    ap.add_argument("--json",action="store_true",help="Output JSON (categories and counts only)")
    ap.add_argument("--version",action="version",version=f"cleartelemetry {__version__}")
    a=ap.parse_args(argv)
    if not a.path:
        ap.print_help(); return 2
    root=Path(a.path).expanduser()
    if not root.is_dir():
        print("Path not found or not a folder. Point ClearTelemetry at an app config/log folder.",file=sys.stderr); return 2
    r=scan(root)
    print(json.dumps(r,indent=2) if a.json else render(r))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
