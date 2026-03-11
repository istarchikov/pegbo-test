# AGENTS Rules

## Purpose
This repository stores product requirements and related QA artifacts.
Agents must keep requirements, test cases, and TestRail synchronization consistent and traceable.

## Core Principles
- Work from source requirements first, then derive test artifacts.
- Keep changes minimal, explicit, and reversible.
- Preserve existing structure and naming conventions.
- Do not invent business behavior that is not present in source materials.
- Analyze requirements and write test cases with the rigor and judgment expected from a senior QA engineer with extensive experience.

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
- When writing test cases, also include negative scenarios.
- Minimum required fields for new cases: `section_id`, `title`.
- For existing TestRail cases, include `id` and update in place.
- Use short but informative titles for test cases.
- Set `priority_id` to `2` for test cases.
- Do not include acceptance-criteria prefixes in case titles (for example `AC01`, `AC-01`); use only descriptive title text.
- Add Jira ticket key to `refs`, taking it from the PDF field `Link to Jira`.
- In `refs`, use only `PS-****`, where `****` is the first four digits after `PS-` in `Link to Jira`.
- Do not use `custom_jira` in local case files.
- Store steps in `custom_steps` using HTML list format (for example: `<ol><li>Login speng</li><li>Go to Trade partners tab</li><li>Click any contractor name</li></ol>`).
- Store expected outcome in `custom_expected` as a separate statement (for example: `The contractor card is opened`).
- Prefer clear, atomic steps with expected results.

## TestRail Operations
- Use `scripts/testrail_sync.py` for create/update operations.
- Default to `--dry-run` before real sync.
- Do not push anything to TestRail unless user explicitly requests sync.
- Before adding test cases to TestRail, ask the user for the target section link.
- MUST ask the user for the exact target TestRail section before any create sync, even if `section_id` is already set in local files.
- Wait for explicit user confirmation of section/link before running non-dry-run create sync.
- Never use placeholder section IDs (for example `123`) for real TestRail uploads.
- After creating cases in TestRail, update local `*.case.json` files with returned TestRail `id` values.
- Local case `id` fields must match TestRail case IDs and stay in sync after each upload/update.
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
