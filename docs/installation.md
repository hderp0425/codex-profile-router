# Install on macOS

Use a regular user account, stable Google Chrome in the standard Applications folder, two existing profiles under the standard per-user Chrome data root, Python 3.9+ and a Codex desktop session with the required native computer-use capabilities. Python 3.13.5 was used for this candidate. No package download, administrator access or background service is required by the installer. Run commands from the reviewed checkout.

1. Choose two distinct role labels, for example Personal and Work. Open each intended Chrome profile yourself. Read only **Profile Path** at `chrome://version` and the profile's display name in Chrome's profile menu. Check the directory and display name together. Use distinct Chrome display names. Other channels, redirected roots and custom data directories are outside this preview.
2. In each profile, follow the official extension installation and connection flow. Use the permissions offered by the vendor. Keep both profiles open. [Browser extension](https://learn.chatgpt.com/docs/chrome-extension)
3. In Terminal run `python3 -B skills/browser-profile-selector/scripts/router.py init`. Enter each role, the full profile directory copied locally, its exact display name and its single allowed Google email address. Do not enter any passwords. The registry is stored outside the checkout in the current user's Application Support folder. The initializer refuses to replace an existing registry. Treat `config/config.example.json` as a schema example only.
4. Run `python3 -B skills/browser-profile-selector/scripts/router.py doctor`. From a session where the native tool is permitted, request a read-only connection check and organization of the verification tabs for both roles. You can explicitly provide this checkout's Skill before installation. Run `python3 -B skills/browser-profile-selector/scripts/router.py marker Personal`, check Personal, then repeat for Work. Choose your actual local labels. A marker expires after three minutes. Verify a unique match and stop immediately on ambiguity. The local doctor alone cannot verify the extension.
5. Review and install the Skill using one method below. Start a new chat and look for the skill by name. Try a role request on the synthetic page before a live service.
6. Run the offline suite, then the synthetic two-profile acceptance procedure. Use deliberate wrong targets as well as positive writes. [Tests and evidence](test-results.md)
7. For daily use, ask “Use Work in Chrome. Organize the verification tab, verify the role and active account on Drive, then stop.” For a real task, name the destination and requested action. If your runtime permits an explicitly requested launch, add “Launch a fresh Work marker using the local helper.” Otherwise use the optional shortcut yourself.

## Managed installation

```sh
python3 -B scripts/manage.py install --dry-run
python3 -B scripts/manage.py install --apply
python3 -B scripts/manage.py health
python3 -B "$HOME/.agents/skills/browser-profile-selector/scripts/router.py" doctor
```

Install copies only the two reviewed Skill files into a content-addressed snapshot under `~/Library/Application Support/codex-profile-router/versions/` and links that snapshot at `~/.agents/skills/browser-profile-selector`. Existing foreign or edited skills cause STOP. No global or project instructions are modified. If another version of this same-named skill already serves you, test the preview using `--lab` or another user account. The tool accepts symlinked skill directories. [Official Skill discovery](https://learn.chatgpt.com/docs/build-skills)

## Manual installation

Inspect the Skill and its helper. Pick a permanent copy of the reviewed checkout outside any shared project. The commands below create a link **only when the destination is absent**, including dangling links. Keep the checkout at that location; changes there also change your manual installation.

```sh
python3 -B - <<'PY'
from pathlib import Path
target = Path("skills/browser-profile-selector").resolve(strict=True)
skills = Path.home() / ".agents/skills"
skills.mkdir(parents=True, exist_ok=True)
(skills / "browser-profile-selector").symlink_to(target, target_is_directory=True)
PY
```

For project-scoped discovery on a disposable project, use `python3 -B scripts/manage.py install --lab "$test_project" --apply` with an existing owned test directory. All managed artifacts then live under that directory. Do not commit the generated installation or place personal account settings in a shared project. An optional sentence for your own global instructions is “When I request a configured Chrome role, use browser-profile-selector; stop if role or account verification fails.” No account mapping is needed there.

## Optional Dock entries

Create a macOS Shortcut with **Run Shell Script** and a fixed role and service, then choose **File → Add to Dock** if available. For example:

```sh
python3 -B "$HOME/.agents/skills/browser-profile-selector/scripts/router.py" open Work gmail
```

Use `marker Work` for an identity-check shortcut. Name shortcuts by role and service and choose different icons. Supported service keys are `gmail`, `drive`, `docs`, `script` and `gemini`. Each opens the normal Google website; identity is checked afterwards. This preview distributes no compiled launchers. External HTTP links opened by other apps continue to follow the operating system's normal default routing.

## Updates

Review the new checkout, run its tests, then run `python3 -B scripts/manage.py update --dry-run` and repeat with `--apply`. Record the previous revision from the existing link's basename before updating. The installer preserves earlier snapshots and private config. Start a fresh chat and repeat the two-role synthetic smoke test after any extension, browser or Codex change. [Rollback instructions](rollback.md)
