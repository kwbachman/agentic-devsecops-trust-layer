#!/usr/bin/env python3
"""
Gate 1: Code Quality

Runs ruff (lint), mypy (types), and pytest (tests) and emits a structured
JSON verdict to stdout. Exit code 0 = pass, 1 = fail.

Design choice: one script per gate, self-contained, no shared framework.
Each gate can be understood, debugged, and replaced independently.
"""

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Find tools in the same bin directory as the running Python interpreter.
# This works whether running in a venv locally or with system Python in CI.
_BIN = Path(sys.executable).parent


def _tool(name: str) -> str:
    candidate = _BIN / name
    return str(candidate) if candidate.exists() else name


@dataclass
class CheckResult:
    name: str
    verdict: str  # "pass" | "fail"
    summary: str
    details: str = ""
    exit_code: int = 0


def run(cmd: list[str]) -> tuple[int, str]:
    """Run a subprocess and return (exit_code, combined_output)."""
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )
    output = (result.stdout + result.stderr).strip()
    return result.returncode, output


def check_lint() -> CheckResult:
    code, output = run([_tool("ruff"), "check", "."])
    if code == 0:
        return CheckResult(
            name="lint",
            verdict="pass",
            summary="ruff: no issues found",
            exit_code=0,
        )
    return CheckResult(
        name="lint",
        verdict="fail",
        summary="ruff: lint errors found",
        details=output,
        exit_code=code,
    )


def check_types() -> CheckResult:
    code, output = run([_tool("mypy"), "app", "gates", "--ignore-missing-imports"])
    if code == 0:
        return CheckResult(
            name="types",
            verdict="pass",
            summary="mypy: no type errors",
            exit_code=0,
        )
    return CheckResult(
        name="types",
        verdict="fail",
        summary="mypy: type errors found",
        details=output,
        exit_code=code,
    )


def check_tests() -> CheckResult:
    code, output = run([_tool("pytest"), "--tb=short", "-q"])
    if code == 0:
        # Detect empty test suite — agents often skip writing tests
        if "no tests ran" in output or "collected 0 items" in output:
            return CheckResult(
                name="tests",
                verdict="fail",
                summary="pytest: no tests collected — new code must include tests",
                details=output,
                exit_code=1,
            )
        return CheckResult(
            name="tests",
            verdict="pass",
            summary="pytest: all tests passed",
            details=output,
            exit_code=0,
        )
    return CheckResult(
        name="tests",
        verdict="fail",
        summary="pytest: test failures",
        details=output,
        exit_code=code,
    )


def build_verdict(checks: list[CheckResult]) -> dict[str, object]:
    failed = [c for c in checks if c.verdict == "fail"]
    overall = "fail" if failed else "pass"

    blocking_reason = ""
    if failed:
        parts = [f"{c.name}: {c.summary}" for c in failed]
        blocking_reason = "; ".join(parts)

    recommendation = (
        "All quality checks passed. Proceed to Gate 2."
        if overall == "pass"
        else "Fix the failing checks and push again. Gate 1 must pass before security scanning."
    )

    return {
        "gate": "code-quality",
        "verdict": overall,
        "checks": {
            c.name: {
                "verdict": c.verdict,
                "summary": c.summary,
                "details": c.details,
            }
            for c in checks
        },
        "blocking_reason": blocking_reason,
        "recommendation": recommendation,
    }


def main() -> int:
    checks = [
        check_lint(),
        check_types(),
        check_tests(),
    ]

    verdict = build_verdict(checks)

    # Structured JSON to stdout — picked up by the workflow and stored as artifact.
    # Using print (not logging) so the output is clean JSON that can be piped/parsed.
    print(json.dumps(verdict, indent=2))

    return 0 if verdict["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
