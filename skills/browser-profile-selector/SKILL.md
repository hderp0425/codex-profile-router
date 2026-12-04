---
name: browser-profile-selector
description: Select and verify a configured Chrome role on macOS when asked to use Personal, Work, another local role, 使用 Personal, 使用 Work, or check dual-profile connections. Stop on ambiguous profile, service account or tool support.
---

# Select a Chrome role

Follow the current tool's instructions, task permissions and required confirmations. A local match is evidence for the requested step only. This skill grants no browser access. Use the role the user requested or a clearly scoped project role. Ask if ambiguous. Role names are installer-defined.

## Identify the browser

1. Use the official Unified Computer Use surface only when it is already the permitted surface for this task. Read its current tool declarations. The native workflow needs Chrome extension discovery, explicit instance selection and a way to verify the marker and window with bounded metadata. If the governing Chrome skill permits only family selection, or a required capability is absent or forbidden, report **STOP – profile targeting unavailable**. Do not probe private interfaces or try another transport.
2. Obtain a fresh role marker. The user can run the installed `scripts/router.py marker ROLE` with Python 3 in Terminal. Triggering that specific launcher on the user's behalf requires an explicit request for it and permission from the governing tool instructions. Otherwise ask the user to click their marker shortcut. The helper opens a neutral page in the registered directory. Never create, navigate to, move, copy or reconstruct the marker via the browser controller. Use `python3 -B <skill-dir>/scripts/router.py reference ROLE` for the current expected marker, salt and digests. Keep this transient local evidence out of shared records. An unavailable, replaced or expired marker stops the task.
3. On the tested surface, start with the documented Chrome family entry. Name the session as required. Use `cua.listBrowsers({emit:false})` for connection metadata. Match Chrome extension type, family and exactly one profile name using SHA-256 of the UTF-8 bytes of `salt + "|" + exactValue`. A family handle alone proves nothing about a role. Select the unique match through `cua.getBrowser({extensionInstanceId: match.metadata.extensionInstanceId})`. Require a nonempty, unique selector and a returned `browserId` equal to the discovered ID. Use identifiers only in this live task.
4. For user-requested organization of the verification tab, consult the selected browser's advertised management capability. Use its scoped URL query for the known marker base, then require exactly one full URL match including the random fragment and a window and tab ID. Never print other tab metadata or query other profiles' pages. If the capability is restricted to organization and none was requested, ask permission to organize this verification tab or stop. Do not request access to file URLs or load marker contents. Follow user tab-group rules within the verified profile. A tab moved between profiles invalidates the check.
5. Bind the task tab through the verified browser only. Where needed, create a clean task tab through that binding, following runtime group/session rules. Record its window and tab in memory and confirm ownership via scoped metadata before interaction. Never select a destination on the strength of its title, foreground position or last-used order. Keep the marker tab separate from the task tab. A role change, restart or new chat requires fresh task evidence. Never fall back to another profile or role.

- **Target tab lost.** Stop the current operation and discard the tab evidence. Keep the still-connected, verified browser binding. If continuing is appropriate, find or create the replacement through that same browser, then confirm the role marker, window, tab and active service account before acting. If the connection cannot be confirmed, stop. Do not reselect a browser to recover a missing tab.
- **Browser disconnected.** Stop and discard the binding. If the current tool permits reconnecting, rediscover and bind the same requested role through the documented interface. Use a fresh marker and reverify the profile, window, task tab and active service account before continuing. Stop if the same role cannot be verified.

Before retrying a write interrupted in either case, check the verified original target for a receipt. Stop if the outcome cannot be determined.

## Verify the Google service

At the requested service, check the exact HTTPS origin and the full address of the **active** account in a visible, first-party service account control. Use a grounded, narrowly scoped read that returns only an in-memory digest or match. If opening/binding the page would automatically expose private contents and a bounded read is unavailable, stop before opening it. An avatar, an account list, a URL index and an address on another service are insufficient. Do not use page storage, cookies, credentials, whole-page snapshots or unrelated page content for this check.

If another account is active, suspend the task. Use only the official account menu in the verified profile. Select the single already signed-in entry whose complete address hashes to the expected digest. Reinspect the destination tab, window, origin and active account after switching. If absent, expired, ambiguous or unreadable, stop and request user action. Do not add, remove or sign out any account.

For each check, run `reference ROLE` again and collect fresh observations with its salt. A successful check uses up that salt. Run `verify ROLE SERVICE` immediately before accessing service content and again before each important write. Tie the result to the immediate operation in the verified tab. If the target changes or the action is delayed, collect fresh evidence and verify again. Pass the JSON observation on stdin using local, scoped observations only. If the available tools cannot transfer this evidence safely, stop. Fields:

- `connected`, `selected` and `discovered` identify a currently live matching browser. Compare both with the original task handle (`boundBrowser`) and the freshly observed owner of the destination (`currentBrowser`). Recheck discovery metadata before writes.
- `boundTab/currentTab` and `boundWindow/currentWindow` are nonempty strings for the original binding and the freshly observed destination. Recheck both through that same browser.
- `profileMatches`, `profileDigest`, `markerMatches`, `marker` describe the actual unique matches. Recheck that the marker still exists on this browser.
- `origin`, `signedIn` and `activeAccountDigest` come from the current destination. The service argument is mandatory for Google tasks. A profile-only check is for synthetic tasks or connection diagnosis.
- Use the issued salt for both digests. Do not send the allowed email to a webpage, log other accounts, or store digests/IDs in a project. Compute digests in local working memory.

Continue only on `SERVICE_MATCH` for the expected service. For other sites this preview provides profile selection only. Stop before account-sensitive actions there. Reconfirm normal tool authorization separately. Report the role, service and outcome; omit accounts, URLs and runtime IDs. On STOP, take no business action and explain which check failed.
