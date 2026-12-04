# Security model and private reporting

The user controls two trusted, existing Chrome profiles, their role registry and their Mac. The user-issued marker and independently observed scoped metadata establish a role for a task. The active service account is verified separately inside that task tab. The comparison helper validates evidence reported by the agent. It cannot stop arbitrary tools, guarantee the integrity of a compromised browser, or make the gap between a check and a click atomic.

| Failure | Required outcome |
|---|---|
| Missing or ambiguous instance, duplicate names or missing marker | Stop before target content is read |
| Changed tab/window, reconnect or stale proof | Discard the binding; reissue and repeat |
| Wrong service, expired login or different active address | Suspend business actions; use only the permitted account-picker procedure |
| Tool cannot safely scope a read to the current account | Stop; no full snapshot of a mailbox or files |
| Tool requires user approval or takeover | Follow the vendor's per-action requirements |
| User has concurrent tasks for the same role | A newer marker invalidates the previous proof. A successful check also retires its comparison salt. Collect fresh evidence before any write. |

Helpers use Python's standard library. There is no browser-control listener, external network client, privileged installation, cookie reader, token store, Chrome database modification or remote debugging step. The optional demo HTTP server listens only on IPv4 loopback and serves one synthetic page. Its browser storage contains only the synthetic role and receipt codes. Local reference output includes a private file URL and salted digests. Keep it local, treat it as personal metadata, and never post it. Hashes serve equality comparison, not encryption.

The preview is intended for low-risk experiments. Normal authorization is still required for real sends, changes and submissions. Use a separate OS account when protection against other processes running as your own user is required. If you suspect a wrong target, stop, preserve only redacted counts and versions and review the last safe receipt. Never attach account menus, browser history, file paths, profile exports, live IDs or credentials to public reports. Once a maintainer enables private vulnerability reporting, use the repository's Security tab. Until then, arrange a private channel before sharing a report.
