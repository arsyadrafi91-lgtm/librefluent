## Summary

<!-- Briefly describe what this PR improves for Windows-to-Linux LibreOffice users. -->

## Type of Change

- [ ] Ribbon UI / Visual Polish
- [ ] MS Office Shortcut / Compatibility
- [ ] Performance Optimization
- [ ] Power Tools (`.oxt`) / Templates
- [ ] Control Center / Packaging / CI
- [ ] Documentation / Translation

## Verification Checklist

- [ ] `./tests/verify.sh` passes all 6 stages (XML/JSON/Quilt, full install, OOXML render, `.deb`, and clean rollback)
- [ ] All artwork/code is original or MPL-2.0 compatible (no proprietary Microsoft assets)
- [ ] Rollback (`./tools/uninstall.sh`) leaves zero leftover files
- [ ] Updated `README.md` / `CHANGELOG.md` if user-facing behavior changed
