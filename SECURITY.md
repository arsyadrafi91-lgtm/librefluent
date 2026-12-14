# Security Policy

## Security Architecture & Privacy Guarantees

LibreFluent is designed with strict local-first privacy and minimal privilege:

- **Zero Telemetry & Zero Network Calls:** LibreFluent never phones home, never collects usage statistics, and actively disables LibreOffice's default crash-report uploader.
- **Zero Root Required:** Default installation (`./tools/install.sh`) operates strictly inside user directories (`~/.config/libreoffice/4`, `~/.config/fontconfig`, `~/.config/gtk-3.0`, `~/.local/share`, `~/Templates`). `sudo` is only used if you explicitly pass `--install-fonts` or install the `.deb` package.
- **100% Open & Auditable:** Every `.xcu` registry layer, `.xba` macro, `.ui` patcher, Fontconfig rule, and shell script is plain text in this repository.
- **Reversible by Design:** Pristine backups are created before first install and verified by `./tests/verify.sh`.

## Supported Versions

| Version | Supported |
|---|---|
| `1.0.x` | ✅ Yes |

## Reporting a Vulnerability

If you discover a security issue (for example, unsafe shell quoting, macro injection, or unintended privilege escalation in packaging scripts):

1. **Please do not open a public GitHub issue.**
2. Use GitHub's **Private Vulnerability Reporting** ("Security" tab → "Report a vulnerability") on this repository.
3. Include reproduction steps, affected file paths, and your Linux distro / LibreOffice version.

We aim to acknowledge reports within 72 hours and ship a verified fix promptly.
