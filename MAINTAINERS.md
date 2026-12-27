# Maintainers and Governance

## Maintainer

| GitHub | Role |
| :--- | :--- |
| [@coderTanisha22](https://github.com/coderTanisha22) (Tanisha Ray) | Maintainer and only reviewer |

The maintainer is the code owner for the whole repository
([.github/CODEOWNERS](.github/CODEOWNERS)), so every pull request asks them for a
review automatically. They triage and assign issues, review and merge pull
requests, apply program labels such as `SWoC`, and handle security reports and
the [roadmap](docs/ROADMAP.md).

## How decisions are made

- Day-to-day changes are decided in the pull request review.
- Larger changes need an issue or discussion, and the maintainer's agreement,
  before work starts. Examples: a new dependency, a database schema change, a
  change to login or permissions, or sending new data to Gemini.

## Review and merge policy

- Every change goes through a pull request with **CI passing**. Nobody pushes
  directly to `main`.
- Contributor pull requests need an **approving review from the maintainer**.
- The maintainer's own changes also go through pull requests and CI. There is no
  second reviewer, so they may merge them once CI passes.
- Changes to login and permissions, anomaly thresholds, the Gemini prompt or
  `.github/workflows/` get a closer review. Explain their effect in the pull request.
- The target for a first review is **3–5 days** during SWoC and a week otherwise.
  Small, focused pull requests are reviewed fastest.
