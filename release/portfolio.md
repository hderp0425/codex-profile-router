# Case study: verifying the browser that receives an agent action

## Problem definition

A founder managed personal and work accounts on the same Mac. Two Chrome windows could look correct while the agent controlled another extension connection. A second ambiguity survived correct browser targeting: the active Google account could differ between tabs in one profile.

## Product requirements

Keep both existing profiles signed in, preserve native Gmail and Workspace, name a role in a chat, and stop when identity cannot be proved. A receipt written to the wrong profile would fail acceptance. No new subscription, copied credentials or replacement browser was acceptable.

## Technical investigation

We tested profile-specific launch, extension discovery, tab ownership and service identity independently. Directory selection worked more consistently than early extension discovery. A new chat could see different runtime identifiers, so a saved browser ID made a poor configuration key. The installed tools also had different selection rules. A member name in generic type documentation was insufficient evidence that a particular workflow was allowed.

## Alternative architectures

A launcher solved the human entry point. Desktop focus introduced a race. Separate automation data directories made named MCP endpoints possible, at the cost of new sessions. Separate browsers or OS users increased separation while changing the user's routine. The founder chose native Chrome for everyday use and kept the independent automation prototype in reserve.

## Prototype development

The native workflow tied a fresh local marker to a specific profile directory, matched extension metadata, bound one window and tab and inspected the active Google account before a write. The release candidate extracts the reusable procedure into an original Skill, a private registry and two small Python entry points. A generic installation cannot know a user's profile names or email addresses; initialization makes the owner supply them.

## Testing and validation

The original Mac produced 110 unique synthetic receipts. Per-profile readback found 55 in each, with zero recorded on the opposite side. The test matrix separates direct requests from interleaved requests. One joint app restart and earlier new-chat observations provide narrower evidence than a cold-boot series. Generalized installation and negative checks use synthetic directories and fake account names. Each publication claim refers to the corresponding experiment. [Evidence and boundaries](../docs/test-results.md)

## Security review

The founder defined the privacy boundary and acceptance condition. Codex assisted with investigation, engineering, tests and packaging. Claude Code reviewed the earlier native installment and revisions. Its historical review does not certify the rewritten candidate. The candidate contains a fresh code and data inventory, independently runnable negative tests and an archive inspection procedure. Screenshots, personal configuration, raw conversations and vendor components are excluded.

## Final implementation

A new chat can discover a user-installed skill. When the governing tool exposes an appropriate selector, the agent matches the configured role, verifies the marker and checks the active account at the service. If the required evidence is unavailable it stops. A user-issued shortcut can supply the marker under stricter launch rules. The team prepared the candidate for rights-holder review and kept the running installation separate.

## Lessons learned

Count writes where they actually land. Keep the stable human configuration separate from live browser handles. Test restart orders and dropped connections independently. A release guide needs an explicit answer for someone whose runtime exposes fewer capabilities than the researcher's machine did.

## Repository metadata

**Description** — A macOS Codex skill and test fixture for verifying Chrome profile, tab and Google account before browser actions.

**Topics** — codex, agent-skills, macos, google-chrome, browser-automation, account-isolation, developer-tools, reproducible-research

## LinkedIn draft

I use two signed-in Chrome profiles. When an AI assistant opens the right window, how do I know where its next write will land?

I defined a test that answers that directly: submit a unique code to a local form, then check both profiles for the receipt. In 110 synthetic writes on one Mac, all 110 landed in the intended profile. We also found an important boundary: selecting Chrome does not identify the Google account active in a service tab.

I led the requirements, architecture trade-offs and acceptance criteria, with Codex assisting engineering and Claude Code reviewing the earlier implementation. I have prepared a configurable community preview with a synthetic fixture, a reversible installer and instructions for stopping on ambiguous identity. The version-specific results and untested reboot cases are documented. Add the repository link here after publication approval.

## Resume project

**Codex Profile Router — product lead and technical owner.** Defined role-based browser targeting and zero wrong-profile writes as an acceptance criterion. Directed an AI-assisted macOS prototype, evaluated native and independent automation architectures, and validated 110 synthetic writes with independent readback across two Chrome profiles. Prepared a configurable Skill, regression tests and reversible installation for community review.

## 45-second demo script

| Time | On screen | Narration |
|---|---|---|
| 0–8s | Two synthetic Chrome profiles, same local form URL | “Both profiles can open the same page. Which one receives this write?” |
| 8–18s | Request Work and organize its verification tab | “The workflow rediscovers the extension and checks a fresh marker opened in the configured directory.” |
| 18–29s | Submit a made-up receipt, open the two fixture audits | “The code appears once in Work and zero times in Personal. The page address is identical.” |
| 29–38s | Close the target tab, ask for the next write | “The binding is gone. The workflow stops.” |
| 38–45s | Redacted test matrix and compatibility table | “110 synthetic writes on the tested build. For Google tasks, verify the active service account too.” |

Use only synthetic data and close unrelated tabs before any recording. Record after review. No recording or public post is part of this candidate.
