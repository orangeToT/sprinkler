---
description: Regression test against golden fixtures.
---

# /sprinkle-test

Arguments:
- `--fixture NAME` (default: `fixture-001`)
- `--reviewers reviewer-name,...` (default: all 6 Claude reviewers)
- `--skip-copilot` (default true; Copilot is non-deterministic by nature)

## Steps

1. **Create an isolated run directory:**
   `mkdir -p outputs/_test-fixture-001`

2. **Copy fixture files:**
   ```bash
   cp tests/fixtures/personas-golden.json outputs/_test-fixture-001/personas.json
   cp tests/fixtures/plans-golden.json outputs/_test-fixture-001/plans.json
   mkdir -p outputs/_test-fixture-001/reviews
   ```

3. **Run the selected reviewers** against this fixture batch:
   `/sprinkle-review --run-id _test-fixture-001 --skip-copilot [--only reviewer-name...]`

4. **Compare against expected:**
   ```bash
   python3 scripts/fixture_test.py outputs/_test-fixture-001/reviews tests/fixtures/reviews-expected.json
   ```

5. **Print pass/fail summary.**

6. **Clean up** unless `--keep`:
   `rm -rf outputs/_test-fixture-001`
