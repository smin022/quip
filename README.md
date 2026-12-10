# QUIP Validator Intelligence Suite (VIS)

Read-only audit toolkit for **QUIP Network / Aglais testnet** validators, built by an
**independent developer team** actively operating a validator on the testnet.
We are **not** an official QUIP partner; this is an ecosystem contribution project.

## What it does
`vis` decodes and audits Aglais-specific on-chain state **without touching it**:

- **health** — active-set membership, authoring cadence, peers, finality lag, era progress
- **keys** — session-key lifecycle *metadata* checks (restart detection ⇒ re-rotation flag,
  backup archive `sha256 -c` + tar **listing only**)
- **rewards** — era reward points decode, per-era ranking, payout estimation, 84-era claim countdown
- **traffic** — real-usage KPI measured from blocks *we* produce (extrinsics histogram)
- **report / alert** — markdown audit with verdicts; machine-readable alarm output (exit codes)

All decoders encode Aglais runtime quirks verified by live audits (twox128 LE halves,
non-standard compact mode3 length, raw-u32 `CurrentEra`, u128×4 `AccountInfo`, 1 AGLS = 1e12).

## Safety contract
- **Read-only by construction.** Every remote command must match an explicit whitelist
  (`vis/core/transport.py`); `docker restart/rm`, `mkfs`, `sudo`, extraction, redirects → `PermissionError`, unit-tested.
- **No secrets.** The package never reads, stores, or transmits mnemonics, private keys, or
  keystore file contents — metadata and checksums only.
- **No transactions.** There is no signing or submission code path at all.

## Usage
```
python -m vis audit                      # full markdown audit
python -m vis health|keys|rewards|traffic
python -m vis alert                        # exit 1 on any alarm
python -m vis health --verify-archive <name>.tar.gz

set QUIP_HOST=user@your-validator-host   # ssh target (key auth, BatchMode)
set QUIP_BACKUP_DIR=/path/to/backup/dir   # for keys.verify_archive
```
RPC is reached through the node's host-local endpoint (e.g. via ssh stdin) — the suite
assumes the validator's RPC stays unexposed, as recommended by QUIP docs.

## Tests
```
python -m unittest discover -s vis/tests -t .
```
Run this from the repository root. The suite is offline and requires no network access.
GitHub Actions compiles the package and runs the unit tests on Python 3.11 and 3.12.

## Status / roadmap
Current release: **v0.3.0**. See the [v0.3.0 source tag](https://github.com/smin022/quip/tree/v0.3.0)
and [provenance record](docs/PROVENANCE.md).
Contributions are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md);
please preserve the read-only whitelist contract and all safety boundaries.

## License
AGPL-3.0-or-later. See [LICENSE](LICENSE); the upstream-compatibility review and
its open HOLD items are recorded in [docs/LICENSE_REVIEW.md](docs/LICENSE_REVIEW.md).
