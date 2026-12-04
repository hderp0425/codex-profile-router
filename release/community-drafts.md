# Community drafts for maintainer review

## Suggested reply to issue 31540

I ran into this with two signed-in Chrome profiles on macOS. Opening a URL in the intended profile worked, but that didn't tell me which extension connection would receive the next action.

On one arm64 Mac (macOS 27.2.1, Chrome 158.0.8127.108, Codex desktop 26.1120.50957, extension 1.26.1130.10935), the Unified Computer Use tool exposed explicit extension-instance selection in its session documentation. I matched the requested role to a unique live connection, checked a fresh marker launched in the intended directory, and bound a specific tab/window. For Google services I separately checked the active account in the destination.

In a local synthetic form run we submitted 30 writes per role plus 50 alternating writes. Independent readback in both profiles found 55 receipts in each and zero receipts in the opposite profile. This is one setup. The traditional family-only Chrome skill does not offer the same workflow; complete reboot persistence and extension-loss recovery remain open.

A documented per-task target with a visible role, an explicit unavailable state, and a way to prove a reconnected instance represents the same user-selected profile would make this much easier to reproduce. I can share the sanitized fixture and the failure cases once the repository is public.

Destination: [issue 31540](https://github.com/openai/codex/issues/31540). If approved and published, replace the last sentence with the actual repository link. Do not post a placeholder URL.

## Other threads

[Issue 40470](https://github.com/openai/codex/issues/40470) tracks the feature request for explicit profile/window selection. If maintainers ask for concrete acceptance criteria there, offer: “Could selecting a profile return a task-scoped handle that is invalidated on disconnect, with an explicit error if the selected profile is unavailable? A two-window, same-origin fixture would let us assert that the other profile receives zero writes.” No duplicate case report is needed.

[Discussion 24258](https://github.com/openai/codex/discussions/24258) asks how Chrome profile selection works and points readers to the tracking issues. Leave it alone unless the answer changes or a participant requests runnable evidence. All entries above are unsent drafts.
