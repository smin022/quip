"""health._erp_for page-boundary regressions (order VIS-V0.2-3f-D3-D4-SCRUB section 2).

The live chain answers 85 keys under the (Staking, ErasRewardPoints) prefix, which a
single page of 100 already covers, so the walk this order adds cannot be exercised
against an existing-shaped fixture — that would be un-fired code reported as working.
Every case here injects SYNTHETIC key lists long enough to need 100-key pages, which is
the only shape where the page boundary sits on the executed path.

The transport guard is NOT mocked away: only subprocess.run is stubbed, so every key the
walk hands back to state_getStorage really passes READ_SCOPE.  That is the LIVE-shape
regression order section 1 asked for — encoder-derived key, allowed by the guard, carried
to the node verbatim.
"""
import json
import unittest
from unittest import mock

from vis.core import transport
from vis.core.encoding import storage_key
from vis.modules import health
from vis.tests.map_keys import erp_map_key

ERP_PREFIX = storage_key("Staking", "ErasRewardPoints")
QUIPSTACY = health.QUIPSTACY
PAGE = 100


def _erp_blob(pts):
    """One-validator ErasRewardPoints value: u32 total + mode0 compact count + rows."""
    total = (72000).to_bytes(4, "little")
    rows = bytes.fromhex(QUIPSTACY) + pts.to_bytes(4, "little")
    return "0x" + (total + bytes([1 << 2]) + rows).hex()


def _era_of(key):
    """Read the era back out of a key's own payload half (last 8 hex, little-endian)."""
    return int.from_bytes(bytes.fromhex(key[-8:]), "little")


class FakeNode:
    """A state_getKeysPaged node serving 100-key pages over DERIVED keys.

    `inclusive_start` reproduces the other startKey convention (the node re-shows the key
    it was asked to start from), so the walk's correctness is not an assumption about
    which one this node implements.
    """

    def __init__(self, eras, inclusive_start=False):
        self.keys = sorted(erp_map_key(era) for era in eras)
        self.inclusive_start = inclusive_start
        self.values = {k: _erp_blob(100 + i) for i, k in enumerate(self.keys)}
        self.calls = []

    def index_of(self, key):
        return self.keys.index(key)

    def keys_calls(self):
        return [c[1] for c in self.calls if c[0] == "state_getKeysPaged"]

    def storage_keys(self):
        return [c[1][0] for c in self.calls if c[0] == "state_getStorage"]

    def __call__(self, cmd, **kw):
        payload = json.loads(kw["input"].decode())
        method, params = payload["method"], payload["params"]
        self.calls.append((method, list(params)))
        if method == "state_getKeysPaged":
            prefix, count, start = params
            if prefix != ERP_PREFIX or count != health.ERP_PAGE_SIZE or len(params) != 3:
                raise AssertionError(f"unexpected keysPaged params: {params!r}")
            if start is None:
                idx = 0
            else:
                idx = self.keys.index(start) + (0 if self.inclusive_start else 1)
            result = self.keys[idx:idx + count]
        elif method == "state_getStorage":
            result = self.values.get(params[0])
        else:
            raise AssertionError(f"unexpected rpc in fixture: {method} {params!r}")

        class P:
            returncode = 0
            stderr = b""
            stdout = json.dumps({"jsonrpc": "2.0", "id": 1, "result": result}).encode()
        return P


class PageWalkCase(unittest.TestCase):
    def _erp_for(self, node, era):
        with mock.patch.object(transport.subprocess, "run", node):
            return health._erp_for("test-host", era)

    def _node_with_target_on_page(self, n_keys, page):
        """Return (node, era, key) for the key whose SORTED index lands on `page`."""
        node = FakeNode(range(1, n_keys + 1))
        idx = (page - 1) * PAGE + PAGE // 2
        key = node.keys[idx]
        self.assertEqual(node.index_of(key), idx)
        return node, _era_of(key), key


class TestPageWalk(PageWalkCase):
    def test_key_beyond_the_first_page_is_found(self):
        # 320 synthetic keys, target on page 3 — the shape v0.2-1 could never reach: it
        # read one page, so a real era past key 100 was reported "absent".
        node, era, key = self._node_with_target_on_page(320, 3)
        self.assertGreaterEqual(node.index_of(key), 2 * PAGE)
        total, rows = self._erp_for(node, era)
        self.assertEqual(total, 72000)
        self.assertEqual(rows, [(QUIPSTACY, 100 + node.index_of(key))])
        calls = node.keys_calls()
        self.assertEqual(len(calls), 3)
        self.assertIsNone(calls[0][2])
        for c in calls[1:]:   # every continuation really sent an 88-hex start
            self.assertEqual(len(c[2]), 2 + 88)

    def test_found_key_is_guard_allowed_and_carried_verbatim(self):
        # Section 1's LIVE-shape regression, offline: the encoder-derived 88-hex key that
        # keysPaged returned must clear READ_SCOPE and reach the node byte-identical — the
        # guard normalizes for comparison only, it never rewrites what goes on the wire.
        node, era, key = self._node_with_target_on_page(200, 2)
        self.assertEqual(len(key), 2 + 88)
        self._erp_for(node, era)
        self.assertEqual(node.storage_keys(), [key])
        self.assertIn(json.dumps(key), json.dumps([p for _m, p in node.calls]))

    def test_inclusive_startkey_node_still_finds_and_terminates(self):
        # The other startKey convention: the boundary key is re-shown.  The walk must
        # neither loop nor lose the hit, and must still stop as soon as it finds it.
        node, era, key = self._node_with_target_on_page(320, 3)
        node.inclusive_start = True
        total, _ = self._erp_for(node, era)
        self.assertEqual(total, 72000)
        self.assertEqual(node.storage_keys(), [key])
        self.assertLessEqual(len(node.keys_calls()), 4)

    def test_first_page_hit_needs_no_extra_round(self):
        # Production-shaped prefix (85 keys, well under one page): the walk must not add
        # a round trip now that it exists — v0.2-1's single call stays a single call.
        node = FakeNode(range(1, 86))
        total, _ = self._erp_for(node, 30)
        self.assertEqual(total, 72000)
        self.assertEqual(len(node.keys_calls()), 1)
        self.assertEqual(node.storage_keys(), [erp_map_key(30)])


class TestFailureMessagesAreSeparated(PageWalkCase):
    def test_absent_after_exhausting_the_prefix_says_absent(self):
        # 180 keys, era 999 not among them: page 1 is full, page 2 is short, so the walk
        # PROVED the prefix is exhausted.  That is a genuine absence verdict.
        node = FakeNode(range(1, 181))
        with self.assertRaises(health.ErpKeyAbsent) as cm:
            self._erp_for(node, 999)
        msg = str(cm.exception)
        self.assertIn("ERP key absent", msg)
        self.assertNotIn("beyond pagination", msg)
        self.assertEqual(len(node.keys_calls()), 2)
        self.assertEqual(node.storage_keys(), [])

    def test_page_cap_reports_beyond_pagination_not_absent(self):
        # 2,100 keys (105 pages) without the target: the ceiling fires.  Reporting this as
        # "absent" would tell the operator the era is pruned when the walk simply stopped
        # short, so the two words must never share a message.
        node = FakeNode(range(1, 2101))
        with self.assertRaises(health.ErpKeyBeyondPagination) as cm:
            self._erp_for(node, 5000)
        msg = str(cm.exception)
        self.assertIn("beyond pagination", msg)
        self.assertNotIn("absent", msg)
        self.assertIn(str(health.ERP_PAGE_WALK_MAX), msg)

    def test_page_walk_is_bounded_at_the_ceiling(self):
        # No unbounded loop: exactly ERP_PAGE_WALK_MAX keysPaged calls, then it stops.
        node = FakeNode(range(1, 2101))
        try:
            self._erp_for(node, 5000)
        except health.ErpKeyBeyondPagination:
            pass
        else:
            self.fail("page cap did not fire")
        self.assertEqual(len(node.keys_calls()), health.ERP_PAGE_WALK_MAX)
        self.assertEqual(node.storage_keys(), [])

    def test_ceiling_failure_is_still_a_lookuperror_for_callers(self):
        # rewards.run catches LookupError only, so both new outcomes must stay inside that
        # contract — otherwise a deep prefix would crash the whole rewards run instead of
        # degrading one era.
        for case, era in (("beyond_cap", 5000), ("absent", 999)):
            with self.subTest(case=case):
                node = FakeNode(range(1, 2101) if case == "beyond_cap" else range(1, 181))
                with mock.patch.object(transport.subprocess, "run", node):
                    with self.assertRaises(LookupError):
                        health._erp_for("test-host", era)

    def test_walk_adds_no_method_and_no_wider_page(self):
        # Section 6 stop condition held: the walk reuses state_getKeysPaged with the same
        # count (100) it always asked.  No new RPC, no new parameter shape.
        self.assertEqual(health.ERP_PAGE_SIZE, 100)
        self.assertEqual(list(transport.RPC_METHODS),
                         ["chain_getHeader", "chain_getFinalizedHead", "system_health",
                          "state_getStorage", "state_getKeysPaged"])
        node, era, _key = self._node_with_target_on_page(320, 3)
        self._erp_for(node, era)
        for params in node.keys_calls():
            self.assertEqual(params[1], 100)
            self.assertEqual(len(params), 3)


if __name__ == "__main__":
    unittest.main()
