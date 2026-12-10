# Contributing to QUIP Validator Intelligence Suite

Thank you for considering a contribution. VIS is an independent, read-only
audit toolkit for QUIP Network / Aglais testnet validators. Contributions do
not imply an official relationship with QUIP Network.

## Project boundaries

- Keep VIS read-only. Do not add signing, transaction submission, staking,
  validator control, remote writes, or automatic remediation.
- Preserve the explicit command whitelist in `vis/core/transport.py`.
  New remote commands require a narrowly scoped allow-list entry and tests
  proving destructive or write-capable commands are denied.
- Never read, store, print, or transmit mnemonics, private keys, seed phrases,
  keystore contents, access tokens, or credential files.
- Do not add real hostnames, IP addresses, usernames, filesystem paths, wallet
  addresses, live balances, validator performance snapshots, or operational
  backup details to fixtures, tests, logs, or documentation unless explicitly
  approved for public release.
- Do not contact or modify a live validator, node, wallet, or chain as part
  of tests. Tests must use fixed fixtures and remain offline.

## Development setup

VIS currently uses the Python standard library; no dependency installation is
required for the test suite.

```sh
python --version
python -m compileall -q vis
python -m unittest discover -s vis/tests -t .
```

Run commands from the repository root. GitHub Actions runs the compile and
unit-test commands for Python 3.11 and 3.12.

## Change process

1. Open an issue or describe the problem and intended scope in the pull request.
2. Keep each pull request focused; avoid bundling unrelated refactors.
3. Add or update offline regression tests for every behavior change.
4. Include the exact commands run and their results in the pull request.
5. Explain protocol/runtime assumptions and identify supporting evidence.
   Mark unverified assumptions explicitly.
6. Do not claim independent verification, live validation, or operational
   approval based only on unit-test success.

## Pull request checklist

- [ ] Scope is narrow and the behavior change is explained.
- [ ] Tests are offline and use sanitized fixtures.
- [ ] `python -m compileall -q vis` passes.
- [ ] `python -m unittest discover -s vis/tests -t .` passes.
- [ ] No secrets or private operational data were added.
- [ ] Read-only transport restrictions remain enforced.
- [ ] Documentation and limitations are updated.
- [ ] CI checks pass.

## License

By submitting a contribution, you agree that the contribution is provided
under the repository's **GNU Affero General Public License v3.0 or later
(AGPL-3.0-or-later)**, consistent with the repository license. You must have
the right to submit the contribution. Do not submit third-party code or
content unless its license is compatible and its origin is clearly recorded.

See [LICENSE](LICENSE) for the complete license text.
