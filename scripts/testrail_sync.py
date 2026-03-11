#!/usr/bin/env python3
"""Sync local test case JSON files to TestRail (API v2)."""

from __future__ import annotations

import argparse
import base64
import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Config:
    base_url: str
    user: str
    api_key: str
    steps_field: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create/update TestRail cases from *.case.json files"
    )
    parser.add_argument(
        "--input",
        default="docs/test-cases",
        help="Directory containing *.case.json files (default: docs/test-cases)",
    )
    parser.add_argument(
        "--pattern",
        default="*.case.json",
        help="File glob inside --input (default: *.case.json)",
    )
    parser.add_argument(
        "--section-id",
        type=int,
        help="Fallback TestRail section id if not set in case file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print API actions without sending requests",
    )
    return parser.parse_args()


def require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Environment variable {name} is required")
    return value


def load_config() -> Config:
    return Config(
        base_url=require_env("TESTRAIL_BASE_URL").rstrip("/"),
        user=require_env("TESTRAIL_USER"),
        api_key=require_env("TESTRAIL_API_KEY"),
        steps_field=os.getenv("TESTRAIL_STEPS_FIELD", "custom_steps_separated").strip()
        or "custom_steps_separated",
    )


def testrail_request(cfg: Config, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    url = f"{cfg.base_url}/index.php?/api/v2/{endpoint}"
    auth_raw = f"{cfg.user}:{cfg.api_key}".encode("utf-8")
    auth_header = base64.b64encode(auth_raw).decode("ascii")

    request = urllib.request.Request(
        url=url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Basic {auth_header}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"TestRail API error {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach TestRail API: {exc.reason}") from exc


def load_case_file(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def build_payload(case_data: dict[str, Any], steps_field: str) -> dict[str, Any]:
    title = str(case_data.get("title", "")).strip()
    if not title:
        raise ValueError("Field 'title' is required")

    payload: dict[str, Any] = {"title": title}

    passthrough_fields = [
        "template_id",
        "type_id",
        "priority_id",
        "estimate",
        "milestone_id",
        "refs",
        "custom_preconds",
        "custom_steps",
        "custom_expected",
    ]
    for field in passthrough_fields:
        value = case_data.get(field)
        if value is not None:
            payload[field] = value

    if "custom_steps" in payload and not isinstance(payload["custom_steps"], str):
        raise ValueError("Field 'custom_steps' must be a string")
    if "custom_expected" in payload and not isinstance(payload["custom_expected"], str):
        raise ValueError("Field 'custom_expected' must be a string")

    steps = case_data.get("steps")
    if steps is not None and "custom_steps" not in payload:
        if not isinstance(steps, list):
            raise ValueError("Field 'steps' must be a list")
        normalized_steps: list[dict[str, str]] = []
        for index, step in enumerate(steps, start=1):
            if not isinstance(step, dict):
                raise ValueError(f"Step #{index} must be an object")
            content = str(step.get("content", "")).strip()
            expected = str(step.get("expected", "")).strip()
            if not content:
                raise ValueError(f"Step #{index} is missing 'content'")
            normalized_steps.append({"content": content, "expected": expected})
        payload["custom_steps"] = (
            "<ol>"
            + "".join(f"<li>{html.escape(step['content'])}</li>" for step in normalized_steps)
            + "</ol>"
        )
        if "custom_expected" not in payload:
            for step in reversed(normalized_steps):
                if step["expected"]:
                    payload["custom_expected"] = step["expected"]
                    break
        payload[steps_field] = normalized_steps

    custom_fields = case_data.get("custom_fields")
    if custom_fields is not None:
        if not isinstance(custom_fields, dict):
            raise ValueError("Field 'custom_fields' must be an object")
        for key, value in custom_fields.items():
            payload[str(key)] = value

    return payload


def resolve_target(
    case_data: dict[str, Any],
    fallback_section_id: int | None,
) -> tuple[str, int | None]:
    case_id = case_data.get("id")
    if case_id is not None:
        try:
            return ("update", int(case_id))
        except (TypeError, ValueError) as exc:
            raise ValueError("Field 'id' must be integer when provided") from exc

    section_id = case_data.get("section_id", fallback_section_id)
    if section_id is None:
        raise ValueError("section_id is required for new cases (or pass --section-id)")
    try:
        return ("create", int(section_id))
    except (TypeError, ValueError) as exc:
        raise ValueError("Field 'section_id' must be integer") from exc


def iter_case_files(input_dir: Path, pattern: str) -> list[Path]:
    if not input_dir.exists():
        raise ValueError(f"Input directory does not exist: {input_dir}")
    files = sorted(input_dir.glob(pattern))
    if not files:
        raise ValueError(f"No files matched pattern '{pattern}' in {input_dir}")
    return files


def process_case_file(
    cfg: Config,
    path: Path,
    fallback_section_id: int | None,
    dry_run: bool,
) -> tuple[str, int | None]:
    case_data = load_case_file(path)
    action, target_id = resolve_target(case_data, fallback_section_id)
    payload = build_payload(case_data, cfg.steps_field)

    if action == "update":
        endpoint = f"update_case/{target_id}"
        dry_desc = f"update case {target_id}"
    else:
        endpoint = f"add_case/{target_id}"
        dry_desc = f"create case in section {target_id}"

    if dry_run:
        print(f"[DRY-RUN] {path}: {dry_desc}")
        return (action, target_id)

    response = testrail_request(cfg, endpoint, payload)
    resulting_id = response.get("id")
    print(f"[OK] {path}: {dry_desc}; TestRail id={resulting_id}")
    return (action, resulting_id if isinstance(resulting_id, int) else target_id)


def main() -> int:
    args = parse_args()

    try:
        cfg = load_config()
        files = iter_case_files(Path(args.input), args.pattern)
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    created = 0
    updated = 0
    failed = 0

    for path in files:
        try:
            action, _ = process_case_file(
                cfg=cfg,
                path=path,
                fallback_section_id=args.section_id,
                dry_run=args.dry_run,
            )
            if action == "create":
                created += 1
            else:
                updated += 1
        except (ValueError, RuntimeError) as exc:
            failed += 1
            print(f"[ERROR] {path}: {exc}", file=sys.stderr)

    print(
        f"Done. created={created} updated={updated} failed={failed} dry_run={args.dry_run}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
