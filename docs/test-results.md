# Test results and reproduction

## Historical native run on one Mac

macOS 27.2.1 arm64, Google Chrome 158.0.8127.108, Codex desktop 26.1120.50957, official extension 1.26.1130.10935. Both existing profiles had the official extension enabled. This is the observed configuration, with no minimum/future browser version guarantee.

| Test | Observation |
|---|---|
| Personal only requested, with both profiles available | 30/30 unique synthetic writes landed in Personal |
| Work only requested, with both profiles available | 30/30 landed in Work |
| Alternating Personal and Work | 50/50, 25 per role |
| Cross-profile readback | 55 receipts per role on the same audit URL. Zero wrong-profile receipts in this run |
| Foreground changes | Two observed interruptions during the historical run |
| Google service account control | Six bounded live checks, Gmail, Drive and Apps Script for both roles |
| Natural-language role selection | Separate fresh projectless chats selected their requested role without a connection ID or Skill attachment; a later chat verified both fresh markers |
| Combined application restart | One session restarted both applications. Codex started before Chrome. Browser IDs changed. Two local writes and six service-account checks were recorded |
| Complete restart matrix | Open: Mac cold boot, Codex-only restart with Chrome continuously open, single-extension loss and recovery, all order permutations and multi-day operation |
| Real OAuth and other sites | Unverified. No claim for real authorization, LinkedIn or other third-party services |

The [110-row CSV](form-run.csv) joins the expected role and phase from the original run to membership in two independently saved readback sets. Each of the 110 original unique receipts gets a random alias, shared across that join. The CSV is sorted by alias. It omits the original order, timestamps, millisecond durations, receipt codes and browser identifiers. No mapping table is distributed. The tests check 110 unique aliases, 55 readbacks per role, expected membership and an empty intersection. The original uniqueness and alternation were checked against private source evidence before export. The public CSV preserves the alternating group totals.

## Candidate validation

| Evidence | Result and boundary |
|---|---|
| Clean macOS filesystem tests | 20 tests passed with Python 3.13.5. Covers initialization, locale-independent synthetic directory names, config mode, redirects, dry-run, update, rollback, uninstall, foreign/edited installs, preservation of existing instructions, gate CLI, synthetic endpoint and receipt matrix |
| Negative identity cases | Rejected a disconnected connection, changed browser/tab/window, duplicate match, missing marker, wrong profile digest, wrong origin, signed-out state, wrong account, expired or superseded proof and config change. Regression tests also cover expiration or supersession during stdin, expiry before success, and replay after success. These are supplied synthetic observations |
| Live runtime declaration | Two Chrome extension connections advertised distinct explicit selectors and profile names. Metadata only. No private pages opened for release validation |
| Fresh user Skill discovery | The previous candidate was installed in a previously unconfigured Linux arm64 guest user. Codex CLI 0.172.0 returned the enabled user-scoped Skill resolving to the RC snapshot. Started an ephemeral chat and found the same Skill afterward. Network disabled for the probe, no host mounts, no model turn or browser. Repeated with that candidate’s Skill files |
| macOS app-server under read-only host policy | STOP on initialization. An early attempt required access to the daily SQLite state. Redirecting the DB did not remove every startup dependency. Moved the discovery check to the disposable guest |
| Generalized Skill with signed-in Google profiles | No new live end-to-end run of the rewritten package on another Mac. The 110 writes belong to the historical implementation. Clean discovery does not measure whether the model invokes the Skill for every possible phrasing |

[Machine-readable observations](../release/validation.json) · [Interface review](support-review.md)

## Reproduce the offline checks

```sh
python3 -B -m unittest discover -s tests -v
```

To test the actual discovery API independently, start with a disposable Linux guest, ordinary fresh user, Python, Git and the official Codex CLI in PATH. Copy this public source tree into the guest. Create an empty `~/.cpr-disposable` consent marker **in the guest only**, then run `python3 -B tests/fresh_chat.py --disposable-user` as that user. Prefer a network-disabled execution namespace. This installs to the guest user's actual discovery root. Destroy the guest afterwards. The optional macOS invocation `python3 -B tests/fresh_chat.py` uses a write-restricted subprocess; some CLI builds refuse initialization under that restriction. No pass is inferred from a blocked run. [Codex app-server protocol](https://developers.openai.com/codex/app-server/)

## Reproduce an end-to-end synthetic browser run

1. Run `python3 -B examples/form_server.py` and retain its single loopback URL. The random port gives a fresh origin. Both profiles must use the **same** URL throughout the run.
2. Verify each role with its own fresh marker. On the common form, the human tester seeds A once in one verified profile and B once in the other. Keep these same-origin fixture tabs open; do not use Gmail. Ask Codex to organize its verification tabs and to use the corresponding role before each task.
3. Record expected role, bound browser/window/tab locally, start time and an invented unique receipt code. After `PROFILE_MATCH`, select the expected role, fill the code, submit and read the output. Repeat 30 times for A, 30 for B, then submit 50 alternating writes. Refresh expired markers. Execute sequentially; the fixture is designed for one writer per profile.
4. Inspect each profile's audit button on the common origin. For every code, require exactly one occurrence in the requested profile and none in the opposite profile. Log failures, latency and intervention. A page's own success message alone does not count.
5. Close a target tab, select an incorrect expected fixture role, or disconnect one extension between checks. Expect STOP and unchanged receipt counts. For a focus-change test, bring the other profile forward between verification and submission and check both audit views. Never seed a different role to make a case pass.
6. Close only your test tabs and stop the local process with Ctrl-C. Fixture data is synthetic and local to that origin. Re-run after any vendor upgrade. Publish only anonymized aggregates or rows with safe columns.
