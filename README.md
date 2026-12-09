# VIS — QUIP Validator Intelligence Suite v0.1

Read-only Aglais validator audit toolkit. Order CODELI-QUIP-DEV-001 (P0).
Aglish-specific decoders are NOT generic-substrate: twox128 LE halves, compact mode3
length=(f>>2)+4, CurrentEra raw u32, AccountInfo u128x4, 1 AGLS = 1e12 — all vectors
from 12-08/12-09 on-chain audits (vis/tests/test_encoding.py).

## Usage
```
python -m vis audit  [--out FILE]          # full markdown audit + 4-line signature
python -m vis health|keys|rewards|traffic  # single module, JSON
python -m vis alert                          # machine status (exit 1 on alarms)
python -m vis health --verify-archive quipstacy-session-keys-YYYYMMDD_HHMMSS.tar.gz
```
Host default `<operator>@<internal-host>`; RPC reaches 127.0.0.1:9944 through ssh stdin (the
node RPC is host-local by design).

## Safety contract
- All remote commands pass a read-only WHITELIST (vis/core/transport.py); anything else
  raises PermissionError. Unit-tested: docker stop/rm, mkfs, sudo, rm, tar -x all DENIED.
- Secrets: key files are never read or extracted — archives get sha256 -c and tar LISTING
  only. Mnemonics/private keys never enter VIS by design.
- On-chain: strictly read-only (state_getStorage/keysPaged/system_health/chain_getHeader).
  Bond/payout/transfer code paths do not exist in the package.

## Known v0.1 limitations (honest list)
- rewards.claimable_now = sum of eras with pts>0; no payout-history tracking yet
  (103-105 already claimed 12-09 08:39-08:54 will re-count as claimable until era points
  age out) — claimed-era registry is a v0.2 item.
- UNIT_RATE constant assumes pool ~72,000 pts + rate 0.064576 (both measured once) [ESTIMATE].
- traffic tail window makes mean_extrinsics window-sensitive (3.9 @8000-lines sample vs
  8.49 incl. batch blocks) — report alongside the sample size.
- alert.py emits JSON; scheduling hookup intentionally NOT wired to any automation
  (external change = out of P0 scope).
```
STATUS: v0.1 COMPLETE (P0)
APPLIED: SOURCE (local package only; nothing deployed on server)
SIGNED: CODELI
```
