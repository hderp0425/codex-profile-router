# Codex Profile Router

Use a role name to choose a Chrome profile on macOS, verify the browser tab that will receive the next action, and check which Google account is active there. This is an **unofficial community project**. OpenAI and Google do not maintain or endorse it.

**v0.1.0 Experimental Preview.** Licensed under the MIT License. [繁體中文](README.zh-TW.md) · [Compatibility and evidence](docs/test-results.md) · [License status](LICENSE)

## Why this exists

A personal Chrome window can be in front while an agent is connected to the work profile. Even in the correct profile, Gmail or Drive can be serving a different signed-in account. Opening the expected window solves only the first part of the user's intent.

Give each role an existing Chrome directory, a distinct profile display name and exactly one allowed Google address in a private local registry. For example, ask:

> Use Work in Chrome. Organize the verification tab and check the active account on Drive. Stop before opening any files.

The workflow rediscovers live Chrome extension instances, matches one name, verifies a fresh marker opened in the configured directory, then binds the destination window and tab. On Google it checks the **active address at the exact service origin** and repeats the checks before an important write. Missing evidence means stop. A connection ID, profile order or avatar cannot authorize an action.

```text
Requested role → private registry → fresh directory marker
                                    + matching live extension
                                    → bound tab/window → active service account → action
```

## Try the candidate

Prerequisites are macOS, the standard stable Chrome installation, two existing profiles, the official extension enabled in both, Python 3.9+ and a native Codex tool that currently permits explicit extension-instance selection. The traditional family-only Chrome skill cannot complete the routing procedure. A user can review the source and run all offline tests before installing anything. [Interface review](docs/support-review.md)

```sh
python3 -B -m unittest discover -s tests -v
python3 -B skills/browser-profile-selector/scripts/router.py init
python3 -B skills/browser-profile-selector/scripts/router.py doctor
python3 -B scripts/manage.py install --dry-run
```

Check both profiles with a fresh marker. Then run `python3 -B scripts/manage.py install --apply`, followed by `python3 -B scripts/manage.py health`. Start a new chat. Ask for your configured role. Use the included local form before trying a real service. The installer refuses to replace existing skills and leaves global instructions alone. Manual install and optional Dock shortcuts are documented. [Installation](docs/installation.md) · [Example requests](examples/usage.md) · [Rollback](docs/rollback.md)

## What was verified

| Scope | Result |
|---|---|
| Original native workflow on macOS 27.2.1 arm64, Chrome 158.0.8127.108, Codex desktop 26.1120.50957, extension 1.26.1130.10935 | 30 writes per role and 50 alternating writes. Independent same-origin readback: 55 receipts in each profile, zero wrong-profile receipts in that run |
| This candidate in clean fixtures | 20 automated tests passed. In the prior candidate, a fresh user-scoped installation was discovered before and after starting an actual ephemeral chat using CLI 0.172.0 in an offline Linux guest |
| Still open | Full Mac/Chrome/Codex restart matrix, extension-dropout recovery, multi-day behavior, and signed-in end-to-end testing of the generalized package on another Mac |

Linux was used only for the Codex skill-discovery probe. The browser workflow targets macOS. Other builds require fresh capability checks. A Skill is a procedure that depends on truthful observations; it cannot lock the UI against human input or enforce an operating-system sandbox. The included service keys are Gmail, Drive, Docs, Apps Script and Gemini; live historical account checks covered Gmail, Drive and Apps Script. OAuth and other sites need separate validation. [Test matrix](docs/test-results.md) · [Security model](SECURITY.md)

## Maintainer references

- [Architecture and alternatives](docs/architecture.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Contributing and compatibility updates](CONTRIBUTING.md)
- [Publication checklist](release/checklist.md), [release draft](release/release-draft.md) and [case study](release/portfolio.md)
