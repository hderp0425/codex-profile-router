# Publication checklist

## Prepared for v0.1.0 Experimental Preview

- [x] Added regressions for stale evidence, expiry during input and before success, replay and concurrent submissions. Separated tab recovery from browser reconnection in the Skill.
- [x] Reviewed provenance and confirmed the MIT license for the original code and documentation. The rights holder approved the copyright name and anonymized evidence. [License review](../docs/licensing.md)
- [x] Removed the original receipt identifiers, test order and timing columns. Published random aliases and membership in the two historical readback sets. [Evidence](../docs/test-results.md)
- [x] Preserved the earlier development history locally and prepared a separate, one-commit publication bundle. The publication bundle contains the final source tree only.
- [x] Retested clean configuration, gate, installation, collision handling, preservation of existing instructions, update, rollback and removal.
- [x] Checked the publication history and archive for secrets, private terms and archive metadata. The local verification receipt records the artifact hashes.

## Publication after maintainer approval

- [ ] Review the exact publication bundle, ZIP and release draft. Use the clean bundle as the GitHub repository source.
- [ ] Approve the destination and visibility, the final tag and files, and publication. Approve community and portfolio posts separately.

## Recheck an exact revision

Use a clean checkout with no private files. Review all commit authors, commit messages, refs and remotes. If available, use upstream Gitleaks with redaction enabled. The project's scanner also accepts a newline denylist **outside** the checkout. Use your own account, private project names and internal hostnames; never ship the list.

```sh
python3 -B -m unittest discover -s tests -v
git status --short --ignored
git log --all --format=fuller
git fsck --full --strict
gitleaks dir --redact .
gitleaks git --redact --log-opts=--all .
git archive --format=zip --prefix=codex-profile-router/ -o ../codex-profile-router-preview.zip HEAD
python3 -B scripts/audit_release.py --archive ../codex-profile-router-preview.zip --private-terms "$private_terms"
```

The scanner checks UTF-8 file types, paths, credential and email patterns, Google document identifiers, private denylist terms, all stored Git blobs and commit metadata, and file equality between archive, working tree and HEAD. Gitleaks supplements these rules. Neither technique can prove the absence of all undisclosed or unrecognized private information. Keep the private review receipt local until reviewed.
