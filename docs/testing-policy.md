# Testing policy

## Flaky tests

A test that fails without a code change is treated as a defect, either in the test
or in the code it covers. Before changing anything, establish which one it is.

- **Quarantine** means marking a test `@pytest.mark.quarantine`, which removes it
  from the pull request gate and runs it in a non-blocking nightly job. Every
  quarantined test needs a linked issue and an owner, and expires after 14 days.
- **Automatic reruns** (`pytest-rerunfailures` or similar) are not allowed on the
  pull request gate.
- Tests marked `critical` guard money or quote integrity (pricing, fuel, ledger
  hand-off). They **must not be quarantined or rerun**. If one is flaky, the cause
  is fixed in the same change or the change is blocked.

## Markers

| Marker | Meaning |
|---|---|
| `contract` | Slow tariff contract tests. Required before a tariff file is promoted. |
| `critical` | Money or quote integrity. Never quarantined. |
| `quarantine` | Temporarily excluded from the PR gate; see above. |
