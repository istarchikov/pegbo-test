# Test Cases and TestRail Sync

This folder stores local test case files that can be synced to TestRail.

## File format

Use `*.case.json` files. Example fields:

- `id` (optional): existing TestRail case ID. If present, script updates case.
- `section_id` (required for new cases): TestRail section ID where a new case is created.
- `title` (required): case title.
- `template_id`, `type_id`, `priority_id`, `estimate`, `refs`, `custom_preconds`, `custom_steps`, `custom_expected` (optional): passed to TestRail as-is.
- `custom_steps`: HTML ordered list, for example `<ol><li>Login spend</li><li>Go to Trade Partners</li></ol>`.
- `custom_expected`: expected result statement for the case.
- `steps` (optional fallback): list of step objects with `content` and `expected`; script can convert it to `custom_steps`.
- `custom_fields` (optional): additional custom field map, e.g. `{"custom_automation_type": 1}`.

## Setup

1. Create env vars:

```bash
export TESTRAIL_BASE_URL="https://<your-company>.testrail.io"
export TESTRAIL_USER="qa@company.com"
export TESTRAIL_API_KEY="<api_key>"
# optional fallback field for legacy steps list, defaults to custom_steps_separated
export TESTRAIL_STEPS_FIELD="custom_steps_separated"
```

2. Validate without API calls:

```bash
python3 scripts/testrail_sync.py --input docs/test-cases --dry-run
```

3. Sync to TestRail:

```bash
python3 scripts/testrail_sync.py --input docs/test-cases
```

## Common usage

- Create new cases in one section:

```bash
python3 scripts/testrail_sync.py --input docs/test-cases --section-id 123 --dry-run
python3 scripts/testrail_sync.py --input docs/test-cases --section-id 123
```

- Sync only a subset of files by pattern:

```bash
python3 scripts/testrail_sync.py --input docs/test-cases --pattern "login*.case.json"
```

## Notes

- The script uses TestRail API v2 endpoint format: `/index.php?/api/v2/...`.
- For updates, `id` must be present in the case file.
- For creates, `section_id` must be present in file or provided via `--section-id`.
