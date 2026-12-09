"""C2 claimable-era regressions (order CODELI-QUIP-C2-20261210).

"claimable = unclaimed eras only", pinned against the two window shapes this
project records:

  A — the 2026-12-09 shape (docs/BASELINE.md): eras 103-105 claimed, era 106
      still open at current_era 107, so the claimable set is EXACTLY {106}.
      The era-103-region golden payout (the 30,020-pt sum x UNIT_RATE that
      docs/BASELINE.md quotes) is re-derived here as points x rewards.UNIT_RATE
      and is deliberately never spelled as a decimal amount literal — the
      v0.2-3f scrub rule.  No LIVE re-measure: era 103 is outside the current
      tool window and stays fixture/record-only.

  B — the window-shift shape (JAESUN C1, 2026-12-10: current_era 109, ERP
      104-109 readable).  IF claims closed through 107, survivors start at 108:
      the claimable set is EXACTLY {108}.  Claim state is registry-owned and
      the claim ledger lives OUTSIDE this repo (rewards.py header), so no
      in-repo record proves the 106/107 closure — this case runs on a SYNTHETIC
      ledger fixture.  Today's live claim state is NOT measured here, and no
      test in this file touches the network or the chain.

Offline by construction: subprocess.run is stubbed (test_transport pattern) and
the transport guard stack stays live, so these keys walk the real READ_SCOPE
bindings.  Every claimable assertion is exact set / exact quantity equality —
a subset (<=) assertion could not catch the ledger filter being REMOVED, and
that removal is precisely what this order regresses against.
"""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vis.core import transport
from vis.core.encoding import storage_key
from vis.modules import rewards
from vis.modules.health import QUIPSTACY
from vis.tests.map_keys import erp_map_key

OTHER = "ab" * 32      # derived synthetic counterparty — not a real account
OTHER_PTS = 200

# era -> our era points.  103-106 are the counts recorded in docs/BASELINE.md
# (points are counts, not amounts; AGLS figures stay derived via UNIT_RATE).
# 107-109 are synthetic — that era region has no in-repo record.
PTS_RECORDED = {103: 10180, 104: 10100, 105: 9740, 106: 10540}
PTS_SYNTHETIC = {107: 400, 108: 9000, 109: 300}
PTS = {**PTS_RECORDED, **PTS_SYNTHETIC}


def _erp_blob(pts):
    total = pts + OTHER_PTS
    rows = bytes.fromhex(QUIPSTACY) + pts.to_bytes(4, "little")
    rows += bytes.fromhex(OTHER) + OTHER_PTS.to_bytes(4, "little")
    return "0x" + (total.to_bytes(4, "little") + bytes([2 << 2]) + rows).hex()


def _make_stub(cur_era, eras):
    keys = [erp_map_key(e) for e in eras]

    def _stub_run(cmd, **kw):
        payload = json.loads(kw["input"].decode())
        method, params = payload["method"], payload["params"]
        if method == "state_getStorage" and params == [storage_key("Staking", "CurrentEra")]:
            result = "0x" + cur_era.to_bytes(4, "little").hex()
        elif method == "state_getKeysPaged":
            result = keys
        elif method == "state_getStorage":
            era = int.from_bytes(bytes.fromhex(params[0][-8:]), "little")
            result = _erp_blob(PTS[era])
        else:
            raise AssertionError(f"unexpected rpc in fixture: {method} {params!r}")
        out = json.dumps({"jsonrpc": "2.0", "id": 1, "result": result}).encode()

        class P:
            returncode = 0
            stderr = b""
            stdout = out
        return P

    return _stub_run


class TestClaimableEraRegression(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_c2_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _run(self, cur_era, lookback, ledger_map, eras):
        path = os.path.join(self.dir, "ledger.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(ledger_map))
        with mock.patch.object(transport.subprocess, "run", _make_stub(cur_era, eras)), \
                mock.patch.dict(os.environ, {}, clear=True):
            return rewards.run("test-host", lookback=lookback, ledger_path=path)

    def _claimable(self, out):
        # Row-level view of the same predicate run() folds into
        # claimable_now_agls_est; the quantity assertions below pin run()'s own
        # aggregate, so the two views must agree and neither can drop a term.
        return {e["era"] for e in out["eras"]
                if e.get("state", "ok") != "pruned/absent"
                and e.get("ours_pts", 0) > 0
                and e["era"] < out["current_era"]
                and e.get("claim_state") == "unclaimed"}

    def test_case_a_golden_20261209_window_claimable_is_only_era_106(self):
        # Claimed set 103-105 mirrors the 2026-12-09 observation shape; the
        # ledger VALUE is the repo's own claim-confirmed grammar (ISO-8601),
        # the timestamps themselves are fixture notation.
        ledger = {str(e): "2026-12-09T12:00:00+09:00" for e in (103, 104, 105)}
        out = self._run(107, 4, ledger, range(103, 108))
        self.assertEqual(out["claim_ledger"], "ok")
        self.assertEqual([(e["era"], e["claim_state"], e["claim_basis"]) for e in out["eras"]],
                         [(103, "claimed", "ledger"), (104, "claimed", "ledger"),
                          (105, "claimed", "ledger"), (106, "unclaimed", "ledger"),
                          (107, "unclaimed", "ledger")])
        # Exact-set equality, not a subset: removing the ledger filter would
        # admit the claimed eras and redden here AND on the quantity below.
        self.assertEqual(self._claimable(out), {106})
        self.assertEqual(out["claimable_now_agls_est"],
                         round(PTS[106] * rewards.UNIT_RATE, 4))
        # The docs/BASELINE.md golden payout (30020 recorded pts across
        # 103-105) stays re-derivable as pts x UNIT_RATE with no decimal amount
        # literal: those three eras are ledger-confirmed CLAIMED, so none of the
        # three contributes to the claimable total above.
        self.assertEqual(out["eras"][0]["est_agls"], round(PTS[103] * rewards.UNIT_RATE, 4))
        self.assertEqual(out["unknown_claim_eras"], [])
        self.assertEqual(out["unknown_claim_agls_est"], 0.0)

    def test_case_b_window_shift_to_era_109_leaves_only_era_108(self):
        # SYNTHETIC closure through 107 (see module docstring): the regression
        # is that a moved window must re-derive survivors from the ledger, not
        # from the previous fixture's era numbers.
        ledger = {str(e): "2026-12-10T09:00:00+09:00" for e in (103, 104, 105, 106, 107)}
        out = self._run(109, 5, ledger, range(104, 110))
        self.assertEqual(out["claim_ledger"], "ok")
        self.assertEqual([(e["era"], e["claim_state"]) for e in out["eras"]],
                         [(104, "claimed"), (105, "claimed"), (106, "claimed"),
                          (107, "claimed"), (108, "unclaimed"), (109, "unclaimed")])
        self.assertEqual(self._claimable(out), {108})
        self.assertEqual(out["claimable_now_agls_est"],
                         round(PTS[108] * rewards.UNIT_RATE, 4))
        self.assertEqual(out["unknown_claim_eras"], [])
        self.assertEqual(out["unknown_claim_agls_est"], 0.0)


if __name__ == "__main__":
    unittest.main()
