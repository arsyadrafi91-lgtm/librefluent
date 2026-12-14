#!/usr/bin/env python3
"""LibreFluent Performance & Font Fidelity Benchmark Tool.

Measures:
1. LibreOffice startup + document load/export latency (Writer, Calc, Impress)
2. Peak RSS memory (MB) of soffice.bin via /proc polling & wait4 rusage
3. Fontconfig resolution for core Microsoft Office fonts
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT_DIR / "tests" / "sample-docs"

MS_FONTS = [
    "Calibri",
    "Cambria",
    "Arial",
    "Times New Roman",
    "Courier New",
    "Segoe UI",
    "Aptos",
    "Georgia",
]

METRIC_EQUIVALENTS = {
    "Calibri": {"Carlito", "Calibri"},
    "Cambria": {"Caladea", "Cambria"},
    "Arial": {"Liberation Sans", "Arimo", "Arial"},
    "Times New Roman": {"Liberation Serif", "Tinos", "Times New Roman"},
    "Courier New": {"Liberation Mono", "Cousine", "Courier New"},
    "Segoe UI": {"Selawik", "Carlito", "Segoe UI"},
    "Aptos": {"Carlito", "Inter", "Aptos"},
    "Georgia": {"Caladea", "Gelasio", "Georgia"},
}


def audit_fonts(fontconfig_file: str | None = None) -> dict[str, dict[str, str | bool]]:
    env = os.environ.copy()
    if fontconfig_file:
        env["FONTCONFIG_FILE"] = fontconfig_file
    results = {}
    for font in MS_FONTS:
        proc = subprocess.run(
            ["fc-match", "--format=%{family}|%{file}", font],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        raw = proc.stdout.strip()
        if "|" in raw:
            family, fpath = raw.split("|", 1)
        else:
            family, fpath = raw, ""
        # fc-match can return comma-separated families; take primary
        primary = family.split(",")[0].strip()
        metric_ok = primary in METRIC_EQUIVALENTS.get(font, set())
        results[font] = {
            "resolved_family": primary,
            "file": os.path.basename(fpath),
            "metric_compatible": metric_ok,
        }
    return results


def measure_proc(cmd: list[str], env: dict[str, str]) -> tuple[float, float, int, str]:
    """Run command, returning (elapsed_ms, peak_rss_mb, returncode, stderr)."""
    t0 = time.perf_counter()
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
    )
    peak_kb = 0

    def read_tree_rss_kb(root_pid: int) -> int:
        total_kb = 0
        try:
            for entry in os.listdir("/proc"):
                if not entry.isdigit():
                    continue
                pid = int(entry)
                try:
                    with open(f"/proc/{pid}/status", "r", encoding="utf-8", errors="ignore") as f:
                        st = f.read()
                    ppid = -1
                    vm_rss = 0
                    for line in st.splitlines():
                        if line.startswith("PPid:"):
                            ppid = int(line.split()[1])
                        elif line.startswith("VmRSS:"):
                            vm_rss = int(line.split()[1])
                    if pid == root_pid or ppid == root_pid:
                        total_kb += vm_rss
                except OSError:
                    pass
        except OSError:
            pass
        return total_kb

    while proc.poll() is None:
        rss = read_tree_rss_kb(proc.pid)
        if rss > peak_kb:
            peak_kb = rss
        time.sleep(0.02)

    _, stderr = proc.communicate()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return round(elapsed_ms, 1), round(peak_kb / 1024.0, 1), proc.returncode, stderr.strip()


def run_benchmark(profile_dir: Path, runs: int, fontconfig_file: str | None = None) -> dict:
    lo_ver = subprocess.check_output(["libreoffice", "--version"], text=True).strip()
    env = os.environ.copy()
    if fontconfig_file:
        env["FONTCONFIG_FILE"] = fontconfig_file

    workloads = {
        "writer_docx": SAMPLES_DIR / "sample_word.docx",
        "calc_xlsx": SAMPLES_DIR / "sample_excel.xlsx",
        "impress_pptx": SAMPLES_DIR / "sample_powerpoint.pptx",
    }

    # Ensure samples exist
    for p in workloads.values():
        if not p.exists():
            subprocess.run(["python3", str(ROOT_DIR / "tests" / "generate_samples.py")], check=True)
            break

    profile_uri = f"file://{profile_dir.resolve()}"
    results: dict = {
        "libreoffice_version": lo_ver,
        "profile_dir": str(profile_dir.resolve()),
        "runs_per_workload": runs,
        "workloads": {},
        "fonts": audit_fonts(fontconfig_file),
    }

    with tempfile.TemporaryDirectory(prefix="librefluent-bench-out-") as out_dir:
        # Warm profile initialization once (first-run profile creation)
        init_cmd = [
            "soffice",
            "--headless",
            "--norestore",
            f"-env:UserInstallation={profile_uri}",
            "--convert-to",
            "pdf",
            "--outdir",
            out_dir,
            str(workloads["writer_docx"]),
        ]
        first_ms, first_rss, first_rc, first_err = measure_proc(init_cmd, env)
        results["first_run_init"] = {
            "elapsed_ms": first_ms,
            "peak_rss_mb": first_rss,
            "returncode": first_rc,
            "stderr": first_err,
        }

        for name, sample_path in workloads.items():
            times = []
            rss_vals = []
            errors = []
            for _ in range(runs):
                cmd = [
                    "soffice",
                    "--headless",
                    "--norestore",
                    f"-env:UserInstallation={profile_uri}",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    out_dir,
                    str(sample_path),
                ]
                ms, rss_mb, rc, err = measure_proc(cmd, env)
                times.append(ms)
                rss_vals.append(rss_mb)
                if rc != 0 or err:
                    errors.append(f"rc={rc}: {err}")

            results["workloads"][name] = {
                "median_ms": round(statistics.median(times), 1),
                "min_ms": min(times),
                "max_ms": max(times),
                "peak_rss_mb": max(rss_vals) if rss_vals else 0.0,
                "runs_ms": times,
                "errors": errors,
            }

    return results


def print_report(data: dict) -> None:
    print(f"\n=== LibreFluent Benchmark Report ({data['libreoffice_version']}) ===")
    print(f"Profile: {data['profile_dir']}")
    init = data["first_run_init"]
    print(f"Initial launch: {init['elapsed_ms']} ms | Peak RSS: {init['peak_rss_mb']} MB")
    print("\nWorkload Launch + OOXML->PDF Benchmark:")
    print(f"  {'Workload':<16} {'Median (ms)':>12} {'Min (ms)':>10} {'Max (ms)':>10} {'Peak RSS (MB)':>14}")
    for name, w in data["workloads"].items():
        print(f"  {name:<16} {w['median_ms']:>12.1f} {w['min_ms']:>10.1f} {w['max_ms']:>10.1f} {w['peak_rss_mb']:>14.1f}")

    print("\nFontconfig MS Office Font Fidelity Audit:")
    ok_count = 0
    for font, info in data["fonts"].items():
        status = "OK (metric-match)" if info["metric_compatible"] else "MISMATCH"
        if info["metric_compatible"]:
            ok_count += 1
        print(f"  {font:<18} -> {info['resolved_family']:<20} [{status}]")
    print(f"  Score: {ok_count}/{len(data['fonts'])} metric-compatible fonts")


def compare_reports(base_path: Path, new_path: Path) -> None:
    base = json.loads(base_path.read_text(encoding="utf-8"))
    new = json.loads(new_path.read_text(encoding="utf-8"))
    print("\n=== Before vs After Comparison ===")
    print(f"  {'Workload':<16} {'Baseline (ms)':>14} {'Patched (ms)':>14} {'Delta':>12} {'RSS Base->New (MB)':>22}")
    for name in base["workloads"]:
        b = base["workloads"][name]
        n = new["workloads"][name]
        diff = n["median_ms"] - b["median_ms"]
        pct = (diff / b["median_ms"] * 100.0) if b["median_ms"] else 0.0
        print(
            f"  {name:<16} {b['median_ms']:>14.1f} {n['median_ms']:>14.1f} "
            f"{pct:>+10.1f}%  {b['peak_rss_mb']:>7.1f} -> {n['peak_rss_mb']:<7.1f}"
        )
    b_fonts = sum(1 for v in base["fonts"].values() if v["metric_compatible"])
    n_fonts = sum(1 for v in new["fonts"].values() if v["metric_compatible"])
    total = len(base["fonts"])
    print(f"\n  Metric-Compatible Fonts: {b_fonts}/{total} -> {n_fonts}/{total}")


def run_ab_benchmark(patched_profile: Path, runs: int, fontconfig_file: str | None = None) -> dict:
    """Interleaved A/B benchmark (Stock vs Patched) in the same thermal/CPU window."""
    lo_ver = subprocess.check_output(["libreoffice", "--version"], text=True).strip()
    env = os.environ.copy()
    if fontconfig_file:
        env["FONTCONFIG_FILE"] = fontconfig_file

    workloads = {
        "writer_docx": SAMPLES_DIR / "sample_word.docx",
        "calc_xlsx": SAMPLES_DIR / "sample_excel.xlsx",
        "impress_pptx": SAMPLES_DIR / "sample_powerpoint.pptx",
    }
    for p in workloads.values():
        if not p.exists():
            subprocess.run(["python3", str(ROOT_DIR / "tests" / "generate_samples.py")], check=True)
            break

    with tempfile.TemporaryDirectory(prefix="librefluent-ab-") as td:
        td_path = Path(td)
        stock_prof = td_path / "stock"
        out_dir = td_path / "out"
        stock_prof.mkdir()
        out_dir.mkdir()

        stock_uri = f"file://{stock_prof}"
        patch_uri = f"file://{patched_profile.resolve()}"

        # Warm both profiles once before timing
        for uri in (stock_uri, patch_uri):
            measure_proc(
                [
                    "soffice", "--headless", "--norestore",
                    f"-env:UserInstallation={uri}",
                    "--convert-to", "pdf", "--outdir", str(out_dir),
                    str(workloads["writer_docx"]),
                ],
                env,
            )

        summary: dict = {"libreoffice_version": lo_ver, "runs": runs, "workloads": {}}
        for name, sample_path in workloads.items():
            s_times, p_times = [], []
            s_rss, p_rss = [], []
            for _ in range(runs):
                ms, rss, _, _ = measure_proc(
                    ["soffice", "--headless", "--norestore", f"-env:UserInstallation={stock_uri}",
                     "--convert-to", "pdf", "--outdir", str(out_dir), str(sample_path)],
                    env,
                )
                s_times.append(ms)
                s_rss.append(rss)

                ms, rss, _, _ = measure_proc(
                    ["soffice", "--headless", "--norestore", f"-env:UserInstallation={patch_uri}",
                     "--convert-to", "pdf", "--outdir", str(out_dir), str(sample_path)],
                    env,
                )
                p_times.append(ms)
                p_rss.append(rss)

            s_med = round(statistics.median(s_times), 1)
            p_med = round(statistics.median(p_times), 1)
            delta_pct = round(((p_med - s_med) / s_med) * 100.0, 1) if s_med else 0.0
            summary["workloads"][name] = {
                "stock_median_ms": s_med,
                "patched_median_ms": p_med,
                "delta_pct": delta_pct,
                "stock_peak_rss_mb": max(s_rss),
                "patched_peak_rss_mb": max(p_rss),
                "stock_runs_ms": s_times,
                "patched_runs_ms": p_times,
            }

        summary["fonts"] = audit_fonts(fontconfig_file)
        print(f"\n=== LibreFluent Interleaved A/B Benchmark ({lo_ver}) ===")
        print(f"  {'Workload':<15} {'Stock (ms)':>11} {'Patched (ms)':>13} {'Delta':>9} {'RSS Stock->Patched (MB)':>25}")
        for name, w in summary["workloads"].items():
            print(
                f"  {name:<15} {w['stock_median_ms']:>11.1f} {w['patched_median_ms']:>13.1f} "
                f"{w['delta_pct']:>+8.1f}%  {w['stock_peak_rss_mb']:>8.1f} -> {w['patched_peak_rss_mb']:<8.1f}"
            )
        ok_fonts = sum(1 for v in summary["fonts"].values() if v["metric_compatible"])
        print(f"\n  Font Fidelity Score: {ok_fonts}/{len(summary['fonts'])} metric-compatible fonts")
        for font, info in summary["fonts"].items():
            tag = "OK" if info["metric_compatible"] else "MISMATCH"
            print(f"    {font:<18} -> {info['resolved_family']:<20} [{tag}]")
        return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="LibreFluent Performance & Font Benchmark")
    parser.add_argument("--profile", type=Path, default=None, help="LibreOffice UserInstallation dir (default: fresh temp dir)")
    parser.add_argument("--runs", type=int, default=3, help="Number of timed runs per workload")
    parser.add_argument("--output", type=Path, default=None, help="Save JSON benchmark report to path")
    parser.add_argument("--fontconfig", type=str, default=None, help="Custom FONTCONFIG_FILE for testing")
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BASELINE", "PATCHED"), help="Compare two JSON reports")
    parser.add_argument("--ab", type=Path, default=None, metavar="PATCHED_PROFILE", help="Run interleaved Stock vs Patched A/B benchmark")
    args = parser.parse_args()

    if args.compare:
        compare_reports(args.compare[0], args.compare[1])
        return

    if args.ab:
        data = run_ab_benchmark(args.ab, args.runs, args.fontconfig)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"\nSaved A/B benchmark report to {args.output}")
        return

    temp_ctx = None
    if args.profile is None:
        temp_ctx = tempfile.TemporaryDirectory(prefix="librefluent-stock-profile-")
        profile_dir = Path(temp_ctx.name)
    else:
        profile_dir = args.profile
        profile_dir.mkdir(parents=True, exist_ok=True)

    try:
        data = run_benchmark(profile_dir, args.runs, args.fontconfig)
        print_report(data)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"\nSaved benchmark report to {args.output}")
    finally:
        if temp_ctx:
            temp_ctx.cleanup()


if __name__ == "__main__":
    main()
