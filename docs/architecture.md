# How the role check works

A Chrome directory persists locally. The extension advertises a display name and a live instance selector. Two Google accounts can still be signed into one profile. These three identities have different lifetimes.

```mermaid
flowchart TD
    R[Requested role] --> C[Private registry]
    C --> L[Chrome launch to configured directory]
    L --> M[Fresh neutral marker tab]
    R --> D[Discover Chrome extension instances]
    D --> U{Unique display match and explicit selector?}
    U -->|yes| B[Select instance and check returned browser ID]
    B --> T{Exact marker in selected browser?}
    M --> T
    T -->|yes| W[Bind destination window and tab]
    W --> A{Exact service origin and active account?}
    A -->|yes| V[Repeat checks immediately before write]
    U -->|no| S[Stop]
    T -->|no| S
    A -->|no| S
```

The owner records directory basenames from Chrome's Profile Path field and verifies the corresponding display names. The launcher checks that each configured directory is an existing direct child of the current user's stable-Chrome data directory. It checks for the existence of Preferences without opening it. At runtime a randomly generated fragment in a local tab links this launch request to a browser observed through the extension. Pre-existing tabs and launch process success cannot supply the proof. The marker contains no account data.

The agent keeps a binding to one browser, window and tab in the current task. The verifier compares bounded observations supplied by the agent to the current local marker and configuration. It has no privileged source of browser truth, does not intercept browser commands and cannot lock a tab against human changes between check and click. A malicious same-user process or fabricated observation is outside the trust model. A private 180-second marker expires or is superseded by the next issue for that role. The CLI reads its input before acquiring the per-role lock. The lock serializes marker issuance and the final check. Each successful check rotates the comparison salt and keeps the marker’s original expiry. Use a fresh observation for each operation. Reissue on expiry and rediscover on disconnect. No runtime connection identifiers are stored in config.

The public preview adds an explicit user-issued marker path and fresh configuration. Inspect it independently of the original implementation. A manual marker shortcut makes it usable on tool surfaces where programmatic launches are restricted. A family-only surface cannot complete the native binding regardless of launch success. An arbitrary external link still follows macOS and Chrome's ordinary routing. No default browser change is part of the product.

## Alternatives considered

| Approach | What it establishes | Trade-off |
|---|---|---|
| Profile launch or Dock shortcut alone | Chrome receives the directory and URL | No proof of the extension connection or active account |
| Foreground window or desktop accessibility | A visible window can be selected | Focus can move, shared app identity does not establish a directory |
| Second browser or macOS user | Separate application or login boundary | Changes the daily environment; another Google service account check is still needed |
| Named MCP with separate data directories | Explicit automation endpoints | Requires new sessions, manual sign-in and a separate trust decision; excluded from this package |
| Native role verification | Evidence across directory, connection, tab and service | Requires suitable runtime capabilities and a short-lived marker |
