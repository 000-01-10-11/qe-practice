# CI budget: quote-engine

Agreed with the platform group for Q1. Reviewed monthly.

## Spend

- Allocation for this repository: **USD 80 per month** of GitHub Actions spend,
  priced at GitHub's list rates for standard hosted runners.
- Volume: about **400 CI runs per month** (pull request pushes plus merges to `main`).
- That gives a ceiling of **USD 0.20 per CI run** on average. Anything scheduled
  (nightly, weekly) comes out of the same USD 80.
- GitHub rounds each job up to a whole minute, so every extra job costs at least
  one billed minute plus its own setup time.

## Speed

- Pull request feedback target: **6 minutes wall time** from push to a green or red
  result, at the median.
- `main` must be green before the 16:00 CT tariff deploy window.

## Coverage that must be kept

- Every supported Python version (3.10 to 3.13) must be tested at least once a day
  on `main`.
- macOS must be tested at least once a day on `main`: several engineers develop
  and run the contract suite locally on Macs.
- The production runtime (3.12 on Linux) must gate every pull request.
