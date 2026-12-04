# Roll back or remove

For a managed install, inspect the existing link with `readlink "$HOME/.agents/skills/browser-profile-selector"` in your own Terminal. Keep its final component as the prior revision when updating. Inspect saved revision directory names under the private versions directory. The manager checks the selected snapshot's hash and refuses to touch a foreign or locally edited install.

```sh
python3 -B scripts/manage.py rollback --revision "$prior_revision" --dry-run
python3 -B scripts/manage.py rollback --revision "$prior_revision" --apply
python3 -B scripts/manage.py health
```

To remove the managed skill, run `python3 -B scripts/manage.py uninstall --dry-run`, then repeat with `--apply`. Start a new chat. The command removes only the managed discovery link. The private config, temporary marker file, proofs and rollback copies are retained for recovery. If you want to erase these, inspect the dedicated `~/Library/Application Support/codex-profile-router/` folder in Finder and move that specific folder to Trash. If it contains independent user files, separate them first.

For a manual install, confirm the discovery entry is a symlink pointing to your reviewed checkout, then remove only that link. Delete optional Dock shortcuts in Shortcuts and remove the Dock pins you created. Delete any optional guidance you added yourself. Discontinue the workflow immediately by leaving the skill unused. Browser profiles, extension approvals, Google logins and system defaults are outside the uninstall scope.
