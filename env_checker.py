#!/usr/bin/env python3
"""
Python Environment Checker — Validate .env files and environment variables.

Features:
- Check required env vars exist
- Validate .env file format
- Compare .env.example vs .env (find missing vars)
- Detect common mistakes (spaces, quotes, empty values)
- Generate .env.example from .env (strip secrets)
- Check for sensitive values in .env (passwords, tokens)
- Multiple .env file support

Usage:
    python env_checker.py check .env
    python env_checker.py compare .env.example .env
    python env_checker.py generate .env
    python env_checker.py validate .env
    python env_checker.py required .env DB_HOST DB_PORT API_KEY
    python env_checker.py secrets .env
"""

import os
import re
import sys
import argparse
import json
from pathlib import Path


SENSITIVE_PATTERNS = [
    r"(?i)password", r"(?i)secret", r"(?i)token", r"(?i)api.?key",
    r"(?i)private.?key", r"(?i)access.?key", r"(?i)auth", r"(?i)credential",
]

COMMON_ISSUES = {
    "space_around_equals": re.compile(r"^\w+\s+=|=\s+\S"),
    "unquoted_space": re.compile(r"^[^#]\w+=.*\s.*[^\"']$"),
    "trailing_whitespace": re.compile(r"\s+$"),
    "empty_value": re.compile(r"^\w+=$"),
}


def parse_env(filepath: str) -> tuple[dict, list]:
    """Parse .env file and return variables + warnings."""
    variables = {}
    warnings = []

    if not os.path.exists(filepath):
        return {}, [f"File not found: {filepath}"]

    with open(filepath) as f:
        for i, line in enumerate(f, 1):
            raw = line.rstrip("\n")

            if not raw.strip() or raw.strip().startswith("#"):
                continue

            # Check common issues
            for issue_name, pattern in COMMON_ISSUES.items():
                if pattern.search(raw):
                    warnings.append(f"Line {i}: {issue_name} — {raw[:60]}")

            # Parse KEY=VALUE
            if "=" not in raw:
                warnings.append(f"Line {i}: no '=' found — {raw[:60]}")
                continue

            key, _, value = raw.partition("=")
            key = key.strip()

            # Remove surrounding quotes
            value = value.strip()
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]

            if not key:
                warnings.append(f"Line {i}: empty key")
                continue

            if key in variables:
                warnings.append(f"Line {i}: duplicate key '{key}'")

            variables[key] = value

    return variables, warnings


def check_env(filepath: str):
    """Check .env file for issues."""
    variables, warnings = parse_env(filepath)

    print(f"\n📋 Environment Check: {filepath}")
    print(f"   Variables found: {len(variables)}")

    if warnings:
        print(f"\n⚠️  Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"   {w}")

    empty = [k for k, v in variables.items() if not v]
    if empty:
        print(f"\n⚠️  Empty values ({len(empty)}):")
        for k in empty:
            print(f"   {k}=")

    print(f"\n✅ Variables:")
    for k, v in sorted(variables.items()):
        display = v[:30] + "..." if len(v) > 30 else v
        is_sensitive = any(re.search(p, k) for p in SENSITIVE_PATTERNS)
        if is_sensitive and v:
            display = v[:3] + "***" + v[-2:] if len(v) > 5 else "***"
        print(f"   {k}={display}")

    return variables, warnings


def compare_env(example_path: str, env_path: str):
    """Compare .env.example with .env — find missing vars."""
    example_vars, _ = parse_env(example_path)
    env_vars, _ = parse_env(env_path)

    missing = set(example_vars.keys()) - set(env_vars.keys())
    extra = set(env_vars.keys()) - set(example_vars.keys())

    print(f"\n🔍 Comparing {example_path} ↔ {env_path}")
    print(f"   Example defines: {len(example_vars)} vars")
    print(f"   Env defines: {len(env_vars)} vars")

    if missing:
        print(f"\n❌ Missing in {env_path} ({len(missing)}):")
        for k in sorted(missing):
            print(f"   {k}={example_vars[k]}")
    else:
        print(f"\n✅ No missing variables!")

    if extra:
        print(f"\n➕ Extra in {env_path} (not in example):")
        for k in sorted(extra):
            print(f"   {k}")

    return {"missing": list(missing), "extra": list(extra)}


def generate_example(filepath: str):
    """Generate .env.example from .env (strip secret values)."""
    variables, _ = parse_env(filepath)
    lines = []

    for key in sorted(variables.keys()):
        value = variables[key]
        is_sensitive = any(re.search(p, key) for p in SENSITIVE_PATTERNS)

        if is_sensitive:
            lines.append(f"{key}=your_{key.lower()}_here")
        elif value.isdigit():
            lines.append(f"{key}={value}")
        elif value.lower() in ("true", "false"):
            lines.append(f"{key}={value}")
        elif not value:
            lines.append(f"{key}=")
        else:
            lines.append(f"{key}=your_{key.lower()}_here")

    output = "\n".join(lines) + "\n"
    print(output)
    return output


def check_required(filepath: str, required: list[str]):
    """Verify required environment variables are set."""
    variables, _ = parse_env(filepath)
    results = []

    print(f"\n🔑 Required Variables Check: {filepath}\n")
    all_ok = True
    for key in required:
        exists = key in variables
        has_value = exists and bool(variables.get(key))
        status = "✅" if has_value else ("⚠️  empty" if exists else "❌ missing")
        print(f"   {status} {key}")
        results.append({"key": key, "exists": exists, "has_value": has_value})
        if not has_value:
            all_ok = False

    if all_ok:
        print(f"\n✅ All {len(required)} required variables are set!")
    else:
        missing = sum(1 for r in results if not r["has_value"])
        print(f"\n❌ {missing}/{len(required)} variables are missing or empty")

    return results


def check_secrets(filepath: str):
    """Detect potentially sensitive values in .env."""
    variables, _ = parse_env(filepath)

    print(f"\n🔒 Secrets Audit: {filepath}\n")
    findings = []

    for key, value in sorted(variables.items()):
        is_sensitive = any(re.search(p, key) for p in SENSITIVE_PATTERNS)
        if is_sensitive and value:
            findings.append({"key": key, "length": len(value)})
            print(f"   🔐 {key} = {value[:3]}{'*' * min(len(value)-3, 20)} ({len(value)} chars)")

    if findings:
        print(f"\n⚠️  {len(findings)} sensitive values found. Ensure .env is in .gitignore!")
    else:
        print("   No sensitive values detected.")

    # Check .gitignore
    gitignore = os.path.join(os.path.dirname(filepath) or ".", ".gitignore")
    if os.path.exists(gitignore):
        with open(gitignore) as f:
            content = f.read()
        if ".env" in content:
            print("   ✅ .env is in .gitignore")
        else:
            print("   ❌ .env is NOT in .gitignore — secrets may be committed!")
    else:
        print("   ⚠️  No .gitignore found")

    return findings


def main():
    parser = argparse.ArgumentParser(description="Python Environment Checker")
    sub = parser.add_subparsers(dest="command")

    cp = sub.add_parser("check", help="Check .env file for issues")
    cp.add_argument("file", help=".env file path")

    vp = sub.add_parser("validate", help="Validate .env format (alias for check)")
    vp.add_argument("file", help=".env file path")

    cmp = sub.add_parser("compare", help="Compare .env.example with .env")
    cmp.add_argument("example", help=".env.example path")
    cmp.add_argument("env", help=".env path")

    gp = sub.add_parser("generate", help="Generate .env.example from .env")
    gp.add_argument("file", help=".env file path")

    rp = sub.add_parser("required", help="Check required variables")
    rp.add_argument("file", help=".env file path")
    rp.add_argument("vars", nargs="+", help="Required variable names")

    sp = sub.add_parser("secrets", help="Audit for sensitive values")
    sp.add_argument("file", help=".env file path")

    parser.add_argument("--json", "-j", action="store_true", help="JSON output")

    args = parser.parse_args()

    if args.command in ("check", "validate"):
        check_env(args.file)
    elif args.command == "compare":
        compare_env(args.example, args.env)
    elif args.command == "generate":
        generate_example(args.file)
    elif args.command == "required":
        check_required(args.file, args.vars)
    elif args.command == "secrets":
        check_secrets(args.file)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
