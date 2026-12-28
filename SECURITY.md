# Security Policy

ClearTelemetry is a privacy tool, so its own security bar is high:

- **No network code.** The tool makes no network calls, ever.
- **No secrets in output.** Reports contain categories and counts only.
- **Read-only.** Scanned folders are never modified.
- **Zero dependencies.** Python standard library only.

## Reporting a vulnerability

If you find a way ClearTelemetry could leak data (for example, a secret value
appearing in a report), please open a GitHub issue **without** pasting the real
secret — describe the pattern with a fake example instead. Reports like this
are treated as top priority.

Please never include real tokens, API keys, usernames, or personal file paths
in issues or pull requests.
