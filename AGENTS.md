# AGENTS Rules

## Purpose
This repository stores product requirements and related QA artifacts.
Agents must keep requirements, test cases, and TestRail synchronization consistent and traceable.

## Core Principles
- Work from source requirements first, then derive test artifacts.
- Keep changes minimal, explicit, and reversible.
- Preserve existing structure and naming conventions.
- Do not invent business behavior that is not present in source materials.

## Security and Secrets
- Never print secrets in responses unless user explicitly provides and requests it.
- Never commit credentials or tokens to tracked files.
- Use local env files (for example `.env.testrail`) for sensitive values.
- Prefer `.env.testrail.example` for documented placeholders only.

## Requirements Handling
- Source of truth lives under `docs/requirements/`.
- Update `docs/requirements/_index.md` and `docs/requirements/_registry.csv` when adding new requirement entries.
- Keep per-feature docs in their feature folder with `README.md`, `history.md`, and `links.md` up to date.
- Always reference requirement IDs (for example `PEG-US-32.4.36-v1`) in related test artifacts.

## Test Case Authoring
- Store local test cases in `docs/test-cases/*.case.json`.
- Use one logical test scenario per file.
- Create only functional, end-to-end, and integration test cases.
- Do not create backend test cases.
- Minimum required fields for new cases: `section_id`, `title`.
- For existing TestRail cases, include `id` and update in place.
- Use short but informative titles for test cases.
- Include Jira field with ticket key in `PS-####` format; extract it from the PDF field "Link to Jira" and keep only `PS-` plus the first four digits after it.
- Always provide explicit `Steps`.
- Always provide explicit `Expected result`.
- Prefer clear, atomic steps with expected results.

## TestRail Operations
- Use `scripts/testrail_sync.py` for create/update operations.
- Default to `--dry-run` before real sync.
- Do not push anything to TestRail unless user explicitly requests sync.
- Before adding test cases to TestRail, ask the user for the target section link.
- Do not create TestRail sections automatically.
- Never delete sections, test cases, or files in TestRail.
- If duplicates are detected, stop and ask the user how to proceed before making changes.
- In duplicate reports, list conflicting options: by `id` for test cases, and by title for both sections and test cases.
- For bulk uploads, confirm target `section_id` and case scope first.

## Change Quality
- Validate JSON files before finishing.
- Keep documentation aligned with implementation changes.
- If assumptions are required, state them clearly in the final response.
- If blocked (missing source, unclear mapping, access error), stop and ask a focused question.

## Out of Scope by Default
- No destructive git actions.
- No unrequested refactoring.
- No automatic changes to unrelated files.
