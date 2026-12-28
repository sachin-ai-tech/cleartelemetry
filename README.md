<p align="center">
  <img src="assets/banner.png" alt="ClearTelemetry — What is your AI app collecting?" width="100%">
</p>

<h1 align="center">ClearTelemetry</h1>

<p align="center">
  <strong>What is your AI app collecting?</strong><br>
  A local-only privacy checker for desktop AI apps — plain-English telemetry report, trust score out of 100, and no data ever leaves your machine.
</p>

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-teal">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-blue">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-zero-brightgreen">
  <img alt="Local only" src="https://img.shields.io/badge/local--only-no%20network-teal">
  <img alt="Version 0.2.0" src="https://img.shields.io/badge/version-0.2.0-lightgrey">
</p>

---

Desktop AI apps can see your files, your terminal, and your system. When a hidden device-check module in a popular AI desktop app sparked a privacy backlash in December 2026, ordinary users asked a fair question: **how would we ever know what an app collects?**

ClearTelemetry is a small, auditable answer. Point it at an app's local config, log, or data folder. It scans those files **on your machine only** and reports the telemetry signals it finds — in plain English, with a trust score.

## Demo

<p align="center">
  <img src="assets/demo.png" alt="ClearTelemetry demo run: trust score 76/100, grade B" width="90%">
</p>

```text
$ cleartelemetry examples/demo-app

ClearTelemetry trust score: 76/100  (grade B)
Files scanned locally: 2   Log files seen: 1

- Analytics / telemetry signals: found in 2 file(s)  (-8 points)
- Device fingerprinting signals: found in 1 file(s)  (-6 points)
- Crash reporting signals: found in 1 file(s)  (-6 points)
- Auto-update signals: found in 1 file(s)  (-4 points)

No clear telemetry opt-out setting found in scanned files.

Local scan only. No data left this machine. Report shows categories
and counts only - no file contents, secrets, or paths.
Honest limit: this reads local files only. It cannot see live network
traffic or server-side collection.
```

## Install

One command, zero dependencies, Python 3.9+:

```bash
pipx install git+https://github.com/sachin-ai-tech/cleartelemetry
```

No pipx? `pip install git+https://github.com/sachin-ai-tech/cleartelemetry` works too.
Prefer not to install anything? Clone the repo and run `python3 -m cleartelemetry <folder>` — it is one small Python file you can read first.

## Usage

```bash
cleartelemetry <app-config-or-log-folder>   # plain-English report
cleartelemetry <folder> --json              # machine-readable JSON
cleartelemetry --version
cleartelemetry --help
```

Try the bundled demo app:

```bash
cleartelemetry examples/demo-app
```

Exit codes: `0` = scan completed, `2` = path not found.

## What it checks

| Signal | Why it matters |
| --- | --- |
| Analytics / telemetry | Usage events sent to analytics services |
| Device fingerprinting | Machine IDs, hardware identifiers, TPM / secure-boot checks |
| Keyboard / mouse activity | Input counts, idle time, screen-lock monitoring |
| Network profile | Proxy, listening ports, local IP, VPN detection |
| Crash reporting | Crash dumps and error reports leaving the machine |
| Auto-update | Update checks that reveal version and timing |
| Account / session identifiers | User, account, and subscription identifiers in local files |
| Opaque / encrypted modules | Packed or encrypted components you cannot inspect |
| Telemetry opt-out | Whether a clear off / opt-out setting exists (raises the score) |

Each category found deducts points from 100. The grade runs A (90+) to F (below 40).

## Privacy guarantees

Privacy is the whole point, so the rules are strict and verifiable in the source:

- **Local only.** No network calls, no telemetry, no analytics, no account. Nothing leaves your machine.
- **Categories and counts only.** Reports never print file contents, secrets, tokens, usernames, or absolute paths.
- **Read-only.** ClearTelemetry never modifies the app it scans.
- **Zero dependencies.** Standard-library Python only — nothing to phone home through.
- **Open source (MIT).** Read the code yourself before you run it. That is the point.

## Honest limits

- It reads **local files only**. It cannot see live network traffic or server-side collection.
- A clean report is **not proof** an app collects nothing — it means these local files show no signals.
- The trust score is a heuristic signal for humans, not a security audit or legal advice.
- Signals can have innocent explanations — crash reports and auto-update are normal. Context matters.
- Pattern matching can miss renamed or encoded signals, and can flag harmless mentions.

## Roadmap

- [ ] Known-app folder guides (where each popular AI app keeps its local data, per OS)
- [ ] More signal patterns from community reports
- [ ] Optional HTML report you can share without leaking paths or secrets
- [ ] Compare mode: scan before/after an app update and diff the signals
- [ ] PyPI release for `pipx install cleartelemetry`

## FAQ

**Does ClearTelemetry send my data anywhere?**
No. It makes no network calls at all. You can verify this in the source — there is no networking code.

**Will it show my API keys or tokens?**
No. If secret-like fields exist in scanned config, the report only says they exist. Values are never printed, in text or JSON.

**A high score means the app is safe, right?**
No. It means the local files scanned show few signals. Server-side collection is invisible to any local scan. Treat the score as a starting point for questions, not a verdict.

**Which folder should I scan?**
The app's config/log/data folder — for example `~/Library/Application Support/<App>` on macOS, `%APPDATA%\<App>` on Windows, or `~/.config/<app>` on Linux.

**Can I use it on non-AI apps?**
Yes. It works on any desktop app's local files.

## Contributing

Issues and pull requests are welcome — especially new signal patterns and known-app folder guides. Please read [CONTRIBUTING.md](CONTRIBUTING.md), and never paste real secrets, tokens, or personal paths into issues. Security reports: see [SECURITY.md](SECURITY.md).

## License

MIT © 2026 Sachin — free and open source for everyone.
