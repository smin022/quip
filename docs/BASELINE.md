# 기준선 대장 — vis v0.1.0 (P0)

**상태: 미인증.** 아래 값은 전부 CODELI 보고에서 옮긴 것이고, 이 저장소에서 재현·재계산한 것이 없다. 재현된 칸만 "확인"으로 바꾼다.

## 식별

| 항목 | 값 | 상태 |
|---|---|---|
| 버전 | vis v0.1.0 | 확인 |
| 공개 정본 커밋 | `b7aca2196b3b4da85decbb438d6b03c8af6ce319` (`origin/main`) | **확인** |
| 히스토리 | `288d8ca` (P0) → `98e8424` (public-1) → `2000124` (public-2) → `b7aca21` (PUB-1 layout fix) — filter-repo 재작성으로 전 커밋에서 유출 형태 제거 | **확인** |
| 재작성 전 SHA | `db3d63a8…` / `135c39b` / `54feb89` — 브랜치에서 제거됐지만 **서버가 여전히 SHA로 서빙** (아래 잔존 위험) | 확인 |
| 파일 수 (공개) | `vis/` 아래 18개 트래킹 파일 (17개 `.py` — v0.2-2에서 `test_rewards.py` 신설 — + README.md) | **확인** |
| 작업 주체 | CODELI (구현) · JAESUN (재작성·배치 수정) | — |

## 커밋된 바이트 매니페스트 — **v0.1.2 (`git ls-tree -r --long a4f070a -- vis`, 2026-12-09 13:0x 재실측)**

| 경로 | bytes | blob SHA-1 |
|---|---|---|
| `vis/__init__.py` | 280 | `f027b5ddec8fbcbb59a0a61efa8cdc8c47307f60` |
| `vis/__main__.py` | 2,083 | `354e50105c022ef231803e73286cc0ce92d54625` |
| `vis/core/__init__.py` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| `vis/core/encoding.py` | 5,456 | `6bb0ffd059ca2e942b6764d3c597bda79045e204` |
| `vis/core/transport.py` | 4,278 | `17864019de765c40f55e130b8c14ab8a90302d8e` |
| `vis/modules/__init__.py` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| `vis/modules/alert.py` | 1,157 | `304bcb8fdcc3c2ba4775545eb03dfa03b56e7588` |
| `vis/modules/health.py` | 3,039 | `d095ea51382f2b17ca73827dfa45d39f45eb2a06` |
| `vis/modules/keys.py` | 2,922 | `abcc406b6e1539b09ac86fce226502731159ee4f` |
| `vis/modules/report.py` | 4,557 | `c4b12bb569f84149da378ae959b5b32e516fb782` |
| `vis/modules/rewards.py` | 2,273 | `3243ddc5c73fba9a6c52f7916c65b08a7640efb1` |
| `vis/modules/traffic.py` | 1,396 | `c57141e633aee1c4a47cdd4b2c62ad6d2db0f5ed` |
| `vis/tests/__init__.py` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| `vis/tests/test_encoding.py` | 3,586 | `870a07df613b663b5c4c35fe14719a52b4aa3cfd` |
| `vis/tests/test_report.py` | 1,413 | `b668659655c7a45457cd76dccdf8ae31f3885e6b` |
| `vis/tests/test_transport.py` | 5,379 | `d7d291ee18eb073934fcab6dd832a85c61474a9b` |

**v0.1.2 변경분 (12/12 → 24/24):** `transport.py` 3,063→4,278 (`RPC_METHODS` allow-list) · `report.py` 3,743→4,557 (proj_17 → env 파생) · `test_transport.py` 1,499→5,379 (rpc DENY 회귀) · `test_report.py` 신설 1,413. 불변: 나머지 13개.
**주의 (해소됨):** 이 PC 전역 `core.autocrlf=true` 문제는 이 저장소의 `.gitattributes`(`* -text`, 문서 커밋 eaa0f3e에서 추가)로 해소됐다 — fresh clone에서 blob 바이트와 워크트리 바이트가 일치한다. **기준선 값은 blob SHA-1** (서버 바이트에 고정).

## 잔존 위험 — **OWNER 감내로 종결됨 (추적 아님, 기록만)**

`git fetch --depth=1 origin db3d63a8…` / `…54feb89…` 가 **성공**했다는 실측은 그대로 유효하며(강제 push는 ref만 고친다), OWNER가 2026-12-09 12:1x **감내를 선택**했다 — 지원 요청 미발송, 본 절은 기록 보존용. 유출 내용은 운영 수치·경로이고 비밀 클래스(키·시드·니모닉)는 체인 전역 0건이다.

## 로컬 파일 SHA256

위 표의 blob SHA-1이 정본 식별자다. SHA256은 워킹트리 개행 상태에 따라 달라지므로(실측: 280→286 B 차이), **SHA256을 쓰려면 어느 체크아웃에서 측정했는지(저장소 바이트 vs 로컬 CRLF)를 함께 적어야 한다.** 아래 재현은 모두 fresh clone의 체크아웃에서 수행했다.

## 재현 판정 (2026-12-09 11:2x, JAESUN)

**custody 조건:** 구현자 측 자체 확인(아래)과 **ODELI 독립 판정(2차, PASS — 2026-12-09 13:2x, 아래 §ODELI 판정 절)** 이 모두 있다. 독립 PASS여도 LIVE·배포 승인은 OWNER의 몫이다.

- fresh clone(`b7aca21`) → `python -m unittest discover -s vis/tests -t .` = **Ran 12 tests / OK / exit 0** (재현 12/12)
- `python -m vis --help` = 정상, 기본값에 내부 엔드포인트 없음 (`QUIP_HOST` env 또는 flag)
- 전 커밋 스캔(`288d8ca 98e8424 2000124 b7aca21`) = 유출 형태 **0건**
- **LIVE 대조·payout 재계산:** 아래 §LIVE 실측 절 — OWNER 승인(2026-12-09 "다 승인")으로 12:44 read-only 실행, **P0-D PASS · P0-F 재계산 재현** (온체인 실지급 대조만 V2-1로 미해결)

## 테스트 — **재현 완료 (2026-12-09 10:5x, JAESUN 실측)**

검증 대상: `origin/main` = `54feb892f6f67aaa7c8119e323547be306a3b0ba` (fetch 후 격리 detached worktree, 내 작업트리와 무관). 런타임: Python 3.12.10.

| # | 테스트 ID (실제 수집명) | 결과 |
|---|---|---|
| 1 | `test_encoding.TestVectors.test_ss58_identity` | ok |
| 2 | `test_encoding.TestVectors.test_era_raw_u32` | ok |
| 3 | `test_encoding.TestVectors.test_compact_mode3_quirk` | ok |
| 4 | `test_encoding.TestVectors.test_account_key_concat` | ok |
| 5 | `test_encoding.TestVectors.test_decode_account_baseline` | ok |
| 6 | `test_encoding.TestVectors.test_decode_ledger_baseline` | ok |
| 7 | `test_encoding.TestVectors.test_erp_layout` | ok |
| 8 | `test_encoding.TestVectors.test_session_validators_decode` | ok |
| 9 | `test_encoding.TestVectors.test_storage_key_shape` | ok |
| 10 | `test_encoding.TestVectors.test_twox128le_system` | ok |
| 11 | `test_transport.TestWhitelist.test_allow` | ok |
| 12 | `test_transport.TestWhitelist.test_deny` | ok |

```
Ran 12 tests in 0.068s
OK
```
**재현 판정: 12/12 PASS (exit 0)** — 단 아래 배치 조건에서.

### PUB-1 (결함): 공개된 리포는 그 자체로 테스트가 돌아가지 않는다

같은 커밋, 세 가지 실행:

| 배치·명령 | 결과 |
|---|---|
| 리포 루트에서 `-s vis/tests -t .` (CODELI 보고의 원본 명령) | `ImportError: Start directory is not importable: 'vis/tests'` — **그 디렉터리가 없다** |
| 리포 루트에서 `-s tests -t .` (실제 트리 반영) | `Ran 2 tests ... FAILED (errors=2)` — `ModuleNotFoundError: No module named 'vis'` |
| 코드를 `vis/` 패키지 아래에 두고 상위에서 `-s vis/tests -t .` | **`Ran 12 tests ... OK`** |

**진단:** `ls-tree` 실측 — 공개 트리는 `__main__.py`·`core/`·`modules/`·`tests/` 가 **리포 루트에 평탄화**돼 있다. 그런데 테스트는 `from vis.core.encoding import ...` 로 **`vis.` 패키지를 import** 한다. 즉 push 과정에서 `vis/` 접두가 빠지면서 **코드는 온전하지만 import 경로가 깨졌다.** 결과: 공개 저장소를 clone한 사람은 자체 테스트를 실행할 수 없고, README에 적힌 `python -m vis audit` CLI도 성립하지 않는다.

**수정:** 패키지를 `vis/` 아래로 되돌린다 (내부 정본 `db3d63a`의 레이아웃이 그 형태였다). 그러면 테스트·CLI·README가 동시에 맞는다. **이걸 고쳐야 P1("외부가 설치·실행 가능한 저장소")이 성립한다.**

## LIVE 실측 (P0-D·P0-F 재현 — OWNER 승인으로 12:44 read-only 실행)

| 항목 | CODELI 09:24 스냅샷 | JAESUN 12:44 LIVE 재실행 | 판정 |
|---|---|---|---|
| best / finalized / lag | 365,783 / 365,780 / 3 | 367,777 / 367,775 / **2** | **재현** — 체인이 자연 진행(+1,994 블록 / 3h20m), lag 소폭 개선 |
| peers | 9 | 9 | **재현** |
| era | 106 (52.5%) | **107 (7.9%)** | **재현** — 11:24 경계를 무사히 통과, era 전환 정상 |
| ours pts (era 106 최종) | 5,720 pts (mid-era) | **10,540 pts (확정) rank 3** | **재현** — CODELI의 "5→5→6→3 상승" 리포와 정확히 일치 (103:5, 104:5, 105:6, 106:3) |
| authored 15m / restarts / container | 21 / 0 / running | 22 / **0** / running | **재현** — 재시작 0건 유지 |
| keys / backup | rotation_required=False, backup_dir=missing | 동일 | **재현** |
| payout (era 103-105 합계) | 재계산 **1,938.5715**, 온체인 지급 1,938.573690 (CODELI 보고) → 오차 0.0022 (0.0001%) | 독립 재계산 **1,938.5715** — 재현 성공 (10,180+10,100+9,740 pts × 0.064576) | **재계산 재현** — 단 온체인 실지급 값 자체는 CODELI 보고 인용 (claim 이력 추적이 v0.1에 없어 V2-1 미해결) |
| claimable_now (신규 실측) | — | era 103-106 합계 **2,619.2025 AGLS** (최소 만료 18.4일) | 신규 — era 106 지분(680.631)이 era 107 개시로 claimable 전환된 것까지 반영 |
| traffic | — | sampled 457, empty 11.2%, mean 8.56, batch spike 최대 215 | 신규 — audit verdict **WATCH**(빈 블록 비율 상승) — CODELI 운영 트랙 관찰 과제 |
| 서버 변경 / 트랜잭션 / 키 수신 | 0 / 0 / 0 | **0 / 0 / 0** (LIVE 실행 전후 동일) | **재현** |

**P0-D·P0-F 재현 판정 (2026-12-09 12:4x, JAESUN, OWNER 승인으로 LIVE 접촉):**
- **P0-D PASS** — 도구가 LIVE 체인 상태를 정확히 재현한다. 두 시점 스냅샷이 시간 경과 관점에서 모순 없고, era 전환·순위표·컨테이너 상태가 CODELI 보고와 정합.
- **P0-F 재계산 PASS / 온체인 대조는 미검증** — 독립 재계산으로 CODELI와 동일한 1,938.5715를 얻었고 오차 0.0022(0.0001%)도 재현했다. 다만 **온체인 실지급 기록 자체는 여전히 CODELI 보고 인용**이다 — claim 이력 추적 부재가 v0.1의 한계(V2-1)로 남아 있어, 독립 검증자가 체인에서 직접 대조할 수 없다. V2-1이 이 마지막 구멍을 막는다.
- 실행 조건: 격리 clone(`630a738`, tests 12/12 사전 통과) + 화이트리스트 읽기 명령만, era 경계(≈17:00)와 무간섭 시간대, 감사 전후 컨테이너 상태 동일.

## ODELI 1차 독립 판정 (2026-12-09 12:5x) — **HOLD**

의뢰: origin/main `87ef931` 전체 (msg_05840abce5e3). ODELI 결과와 내 처분:

| ODELI 항목 | ODELI 결과 | JAESUN 처분 |
|---|---|---|
| (1) 테스트 재현 | **PASS** — 12/12 OK | 내 결과와 일치 |
| (2) P0-D LIVE audit | **불가** — ODELI가 시도한 대상은 **노드가 없는 다른 LAN 호스트**와 **도달 불가한 공개 IP**였다(ping 100% loss · SSH timeout; 리터럴 값은 내부 원장) | **endpoint 오기로 판정** — 실측 작동 endpoint는 사설망 validator 호스트(BatchMode 키 인증, RPC는 localhost 전용이라 원격 ss에 안 보이는 것이 정상). 내 12:44 실행이 그것으로 성공. ODELI에 정정 전달 → 2차에서 관측 완료 |
| (3) payout 수식 | **PASS** — 1,938.5715 수렴 | 내 결과와 일치 |
| (4) W-2 반증·심화 | **재현 + 심화 — ALLOWED 8건** (내 5건보다 많다: 경로 미속박이 더 넓다) | 수용 — W-2 범위 확대를 v0.2 요구에 반영 |
| (4) W-3 확인·심화 | **severity 상향 — `author_submitExtrinsic` 통과 실증** | 수용 — RPC 채널이 변형 계열 extrinsic 제출까지 허용한다는 것. 수정 오더 발행: `rpc()` 메서드 allow-list (CODELI, msg_d1398e779352) |
| 신규 발견 | `vis/modules/report.py:54` **`proj_17` 하드코딩** (실측 일치) | **v0.1.2에서 제거 완료** — `QUIP_PROJECT_ID` env → unknown 파생. 코드 내 0건 재확인, 본 문서의 잔존 literal은 역사 기록 |
| 신규 지적 | vis/ 파일 수 16 vs BASELINE 15 불일치 | **계산 차원 차이** — ls-tree 실측 16 = 15 `.py` + README.md; BASELINE 표는 .py blob 매니페스트만 수록. 위 표에서 16개로 정정 |

**종합:** 기능 정확성(디코더·수식·테스트)은 독립적으로도 재현됐다. HOLD의 사유는 (a) LIVE 관측 미달(ODELI endpoint 문제 — 해제 조건: 작동 endpoint로 재실행)과 (b) W-3·W-2 구멍의 존재다. → **처리 순서: CODELI v0.1.2 패치(rpc allow-list + proj_17) → ODELI 재판정(LIVE 포함) → HOLD 해제 여부 결정.**

## ODELI 2차 독립 판정 (2026-12-09 13:2x, 기준 `89f6977`) — **PASS**

1차 HOLD의 해제 조건 두 가지가 모두 충족됐고, ODELI가 재판정했다 (증거: ODELI item 20):

| 항목 | ODELI 2차 결과 | 판정 |
|---|---|---|
| (1) 테스트 | **24/24 OK, exit 0** | PASS |
| (2) **P0-D LIVE audit** — 1차 불가(공개 IP 오기) | **정상 관측**: 5종 RPC + docker 명령으로 체인 읽기 — era 107 · 18.5% · lag 3 · peers 9 · container running · restarts 0 | **PASS** — 시간 경과(내 12:44의 7.9% → ODELI의 18.5%)와 정합 |
| (3) payout 수식 | era 103-105 재계산 **1,938.5715**, LIVE 관측 데이터와 수렴 | PASS |
| (4) rpc allow-list 반증 시도 | **26종 probe — 우회 0건** (대소문자·공백·unicode·null·타입 혼입 전부 DENIED) | **PASS — W-3 봉합 독립 확인** |
| proj_17 | 코드 내 0건 (v0.1.2 제거) | PASS |
| W-2 (경로·params 미속박) | 존재 확인 — **v0.2 scope로 합의됨** | 열어둠 (의도된 범위) |

**ODELI 경구 그대로: PASS는 LIVE 승인이 아니다.** v0.1.2는 독립 검증을 통과한 제품 기준선이며, 운영 판단·배포 결정은 OWNER에게 있다.

### v0.1.2 패치 검증 (2026-12-09 13:0x, JAESUN 독립 probe — fresh clone `a4f070a`)

- `python -m unittest discover -s vis/tests -t .` = **Ran 24 tests / OK** (기존 12 + 신규 12 — CODELI 보고치와 일치)
- **allow-list probe**: `RPC_METHODS` = chain_getHeader · chain_getFinalizedHead · system_health · state_getStorage · state_getKeysPaged (5종, 정확 일치)
- **DENY 7건 전부 차단** — `author_submitExtrinsic`(ODELI가 통과를 실증했던 바로 그 메서드)·`system_setCode`·`author_insertKey`·`state_call`·`state_trie_root`·`rpc_methods`·`chain_subscribeAllHeads` → **ssh 호출 전에 PermissionError** (게이트가 network 이전에 발화하는 것을 소스 순서로도 확인)
- `proj_17` vis/ 내 0건, `RPC_METHODS` 게이트 구조 확인
- **잔존(의도된 v0.2 범위):** W-2 params 차원(`state_getStorage` 임의 key, `state_getKeysPaged` 임의 prefix/count — CODELI 관찰 3과 동일) · W-1의 운영자 홈 경로 리터럴은 v0.1.2에서 미변경(transport.py:26 계열 — ODELI 1차 지적분)이며 CODELI가 별도 커밋으로 정리 예외 없이 처리할 것
- **신규 거버넌스 발견(CODELI 관찰 2, 조치 필요):** `gate_payload()` 가 status `'PASS'`·agent `'CODELI'`·verification `'[VERIFIED]'` 를 고정 출력한다 — **구현자 자체 PASS가 정본 채널에 실리는 구조**다. 호출부 0건이라 현재 실행 결과에는 무영향이지만, 판정 채널 규칙이 필요하다 → GL/OWNER 정책 과제로 등록

## v0.2-1 W-2 경로·params 속박 — JAESUN 재검증 (2026-12-09 14:1x, 기준 `2a1fd47`)

| 항목 | CODELI 보고 | JAESUN 재측정 | 판정 |
|---|---|---|---|
| 체인 | `origin/main = 2a1fd47`, 부모 단일 `420d088`, FF | ls-remote `2a1fd47d03c42ef5364a921fd76e8a1f0d76985d` 동일, `merge-base --is-ancestor` yes, `git diff --name-only` = `vis/core/transport.py` · `vis/tests/test_transport.py` **2건뿐**, docs 0건 | **확인** |
| diff 규모 | +126/−5 · +286/−2 | +412/−7 합계 일치 | **확인** |
| 테스트 | 46 = 24 + 22 (워커 보고치) | fresh clone `python -m unittest discover -s vis/tests -t .` → **Ran 46 tests / OK** | **재현** |
| READ_SCOPE | 3건 (호출부 전수 enumeration으로 도출; 오더 예시 5~6과 다름) | 실측: `Session/Validators (plain)` · `Staking/CurrentEra (plain)` · `Staking/ErasRewardPoints (map)` — 근거는 health/rewards 호출부. **오더의 예시 나열은 예시였고, 실호출 집합이 기준이라는 CODELI 판단이 옳다** | **확인** |
| 속박력 반증 (14 클래스) | 26 probe 우회 0건 (워커 실행) | 내 별도 probe: 미등록 prefix / map 접미 7·9 hex / **접미 없는 prefix 단독** / 단독 suffix / raw hex / 2-arity / 무인자 / dict params / method 대소문자·여백·None / 변형 계열 메서드 / odd length / 내부 여백 / unicode 유사 문자 / bare hex / empty / None·int·list 키 → **전부 PermissionError**, 허용 경로는 ssh 단계 도달(=게이트 통과) | **재현 — 우회 0건** |
| 정규화 안전성 | docstring: 표기 접음만, 새 경로 금지 | `_canonical_hex`는 `0x`/`0X`·hex 대소문자만 접고, **0X 단독·double prefix·odd length·여백·unicode·bare hex는 DENIED**. 즉 "대문자 허용"은 신규 경로가 아니라 **같은 키의 다른 표기**였다 — 처음 내 기대값 라벨이 틀렸었고 여기 정정 | **확인 (내 probe 오독 시정)** |

**잔존 결함 (CODELI가 범위 밖으로 남긴 4건 — 판정·분류는 나):**
1. `health.py:33` 의 `except Exception` 이 이번 **거부를 era_note로 삼켜** 출력에서 지운다 → 판독성 결함. **별도 트랜잭션 필요** (V2-1보다 먼저일 수 있음 — 보안 거부가 숨으면 관측 자체가 불가능)
2. `health.py:3` 미사용 import
3. 2-arity `getStorage` 호출이 거부됨 — 트리 내 호출부 0건이지만 외부 사용자에게는 **breaking change** (릴리스 노트 필요)
4. docs의 IPv4·계정 핸들 형태 → **제 영역**: 이번 측정에서 확인된 잔존 1건(BASELINE 내 ODELI endpoint 서술)을 리터럴 없이 일반화 완료. 스캔 재실행 결과 0건

**절차 어긋남 1건 (기록):** CODELI가 OWNER 확인을 받아두겠다면서 같은 턴에 워커 진행 판정을 보내 push가 선행됐다. 확인 창이 실제로 열리지 않은 상태의 advance다. 되돌리기는 shared 리포에서 history rewrite를 의미하므로 **하지 않는다** — OWNER가 이 `kind: map` 허용을 **추인**하거나 **좁히는 후속 커밋**으로만 정리한다 (→ item 22 Needs you).

### ODELI 독립 판정 (2026-12-09 14:2x, 대상 `2a1fd47` · `0bd4927`에서 vis diff 0) — **PASS**

46/46 OK (encoding 10 · transport 31 · report 5), READ_SCOPE 3건 확인, probe합계 **DENIED 47 · bypass 0 · 전부 ssh 이전 차단**, `_canonical_hex` 24입력 중 정규화 8·None 16(새 경로 0), 테스트의 64hex 6개는 전부 공개 파생값 (ODELI 증거: item 26).
→ **`kind: map` 허용은 추인 유지.** 근거가 둘이 같은 방향이다: OWNER의 기존 위임("다 승인, 알아서 처리")과 독립 검증의 우회 0건. 축소 필요 시 후속 커밋으로 좁히면 되고 그때 추적이 다시 열린다. `0X 단독`도 DENIED로 관측되어 제 접음 설명과 부합한다.
→ **항목 22은 Done.** 남은 후속: health 예외 삼킴 = **item 27** (관측성, V2-1 후), 2-arity 거부 = 릴리스 노트, `health.py:3` 무사용 import는 정리 커밋에 포함.

## v0.2-2 V2-1 클레임 레지스트리 — JAESUN 재검증 (2026-12-09 14:5x, 기준 `7d36903`)

| 항목 | CODELI 보고 | JAESUN 재측정 | 판정 |
|---|---|---|---|
| 체인 | 부모 단일 `1c30ea3`, push 14:40:46 (era 경계 미초과) | `git log` 확인, 변경 4건 = `.gitignore`·`vis/modules/report.py`·`vis/modules/rewards.py`·`vis/tests/test_rewards.py`(신규), docs 0건 | **확인** |
| **scope 확장** | 없음 (게이트 발동 안 함) | `git rev-parse 2a1fd47:vis/core/transport.py` = `7d36903:…` = **`f364fd8f167ece9b5f8c2cf448ff41f98bd89d57` 동일** — READ_SCOPE 3건·RPC_METHODS 5건·cap 1000·접미 8hex 그대로 | **확인 — 확장 0건** |
| 테스트 | 58 = 46 + 12 | fresh clone → `Ran 58 tests / OK` | **재현** |
| §1 판정 | 온체인 클레임 상태 = **BLOCKED** | 근거 타당: 8개 프로덕션 호출부는 위 3개 항목만 읽고 claim 상태를 안 읽는다. `Staking/Ledger` 키는 prefix + 96hex라 **추인된 map 규칙(8hex)으로 표현 불가** → 확장이 아니라 로컬 대장 갈래로 간 것이 맞다 | **수용** |
| 대장 유출 방지 | ls-tree 0건·check-ignore 3경로 무시 | 동일 확인 + **잔여 갭 재현**: `claim_ledger.json.bak`는 당시 규칙(정확 파일명)에 안 걸림 | ** 갭 확인 → 제가 해소** |
| 해소 (제 커밋) | — | `.gitignore`를 `claim_ledger*`로 확장. **긍정 대조군**: `claim_ledger.json.bak`·`claim_ledger.tmp`·`vis/claim_ledger.json`·`vis/claim_ledger.json.swp` 전부 무시. **부정 대조군**: `README.md`·`docs/BASELINE.md`·`vis/modules/rewards.py`·`claims_note.md`는 무영향(과잉 무시 아님) | **완료** |
| 변경 파일 blob | — | `report.py` `1d1b1d8b…` (5,406) · `rewards.py` `cb711897…` (6,943) · `test_rewards.py` `1432003e…` (11,932) · `.gitignore` `611e317a…` (505, 제 확장 전) | 확인 |

**남은 관찰 (CODELI 범위 밖 보고, 제가 과제화):** 클레임 확인된 era가 **만료 경보 경로에는 여전히 공급**된다 — claimable에서는 빠지지만 alert가 같은 목록을 읽으면 "곧 만료"를 이미 받은 것에 대해 울린다. → 별도 결함 트랜잭션 (**item 29**; 이 절의 이전 판본과 회신 메시지엔 `item 28`로 적혀 있었고 그건 오기였다 — 실제 번호 29로 정정). 대장 완전성은 보장되지 않으며(기록 없는 era는 미상으로 표시, 0이 아님) 이 설계는 과대계상 금지 요건을 만족한다.

**정류장:** V2-1은 코드로 들어왔고 **온체인 대조 자체는 여전히 BLOCKED**(방법/scope를 늘리지 않기로 한 결정의 결과). payout 회계의 마지막 공백은 "미상 era를 미상으로 드러내는" 형태로 해소됐지, 체인에서 클레임 여부를 읽는 형태로 아니다 — 이 구별을 원장과 판정문에 그대로 쓴다.

### ODELI 독립 판정 — v0.2-2 (2026-12-09 14:5x, 대상 `7d36903` @ 문서 `0b02cd3`, vis diff 0) = **PASS** (결함 2건 기재)

58/58 OK (46 + 12: rewards ClaimFilter 5 · LedgerLoader 5 · ReportRendering 2), `transport.py` blob `f364fd8f…`가 `2a1fd47`/`7d36903`/`0b02cd3`에서 동일 → **READ_SCOPE·RPC_METHODS 확장 0건**, 대장 필터 10 probe에서 손상·부재 대장 모두 불신임 + 미상 era UNKNOWN 별도 열거, 우선순위 명시>env>기본과 `.gitignore` `claim_ledger*`(5종 무시 + 부정 대조 3종 통과) 확인. 증거: ODELI item 30. **PASS는 LIVE 승인이 아니다.**

ODELI가 별도 기재한 결함 2건 (비차단, v0.2.1 교정 권고):
- **A** `alert.py`의 `min_claim_days_left` 경로에 claim 상태 필터가 없음 → 이미 클레임한 era가 ACTION 경보로 올라온다. **item 29와 같은 건** — 제 과제화가 독립 관측으로도 확인됐으니 우선순위를 올린다.
- **B** `load_claim_ledger`의 값 검증이 "비어 있지 않은 문자열"만 확인 → 금액 모양 문자열도 claimed로 수락된다. 방향은 과소계상(안전측)이지만 표기·타입 미속박이라 **item 31**로 분리.

**판단:** 두 결함 모두 대장 기능이 **있는 상태에서** 정확성을 깎는 쪽이라 V2-1 PASS 자체는 유지한다. 다만 A는 운영자가 이미 받은 payout에 경보를 울리므로 승인된 ③(UNIT_RATE·traffic)보다 **먼저** 고친다 — 결함 단위 트랜잭션 규칙은 지키되 순서를 이렇게 바꾼 이유는 이 문서에 남긴다.

## v0.2-2b 결함 A (alert 만료 경로) — JAESUN 재검증 (2026-12-09 15:1x, 기준 `79133c1`)

| 항목 | CODELI 보고 | JAESUN 재측정 | 판정 |
|---|---|---|---|
| 체인 | 부모 단일 `04b7e4b`, push 15:01:48 | `ls-remote` = `79133c1f56c07ff315f15fa15ebe5049c77ff3e8`, `git diff --stat 04b7e4b..` = 3 files **+244/−8** (numstat 정확 일치) | **확인** |
| 코드 변경 실재 | alert/rewards/test 변경 | blob 이동 확인: `alert.py` `304bcb8f…`→**`6eb63048f6d965f05b14daf7096dc0969b7d1d49`**, `rewards.py` `cb711897…`→**`2e58a6923ddf92c74a40dc292b564457a58e53f0`** | **확인** |
| **복제 아닌 재사용** | 단일 구현 주장 | `alert.py:18`이 `from .rewards import classify_claim_state, load_claim_ledger`, 호출은 `alert.py:29`·`35`; 정의는 `rewards.py:44`·`83`, rewards 자기 경로(`101`·`112`)도 동일 함수. 게다가 `test_alert_claim_filter.py:154-155`가 **`assertIs`로 함수 동일성**을 단언 → 훗날 조용한 재복제가 테스트를 깬다 | **확인 (세 번째 증거)** |
| 게이트 | transport 무변경 | `transport.py` = `f364fd8f167ece9b5f8c2cf448ff41f98bd89d57` (기준선과 동일) → READ_SCOPE·RPC_METHODS 확장 0 | **확인** |
| 테스트 | 69 = 46+12+11, 2회 green (워커 실행) | fresh clone → **Ran 69 tests / OK** | **재현** |
| **제거 대조군** | 격리 사본에서 신규 11 중 8 빨강 | 내가 만든 사본에서 `load_claim_ledger`만 중립화(`'ok', frozenset()`) → **69 중 9 실패**, 원본 트리는 69/69 green. 테스트가 실제 판정에 묶여 있음(항상 경보내는 구현이면 빨간다는 뜻) | **재현 (수치는 내 스텁이 더 좁게 건드려 9)** |
| 시크릿 스캔 | 추가 244줄 8패턴 0건, 64hex 0건 | 내 패턴으로도 추가 라인 0건; tip grep 0건 | **확인** |

**히스토리 잔존 — 귀속은 저입니다.** CODELI가 측정한 "운영 IPv4 형태가 git 히스토리에 남음"은 제 기록입니다: `git log --all -S` 결과 **`f288d47`(제가 넣음) → `0bd4927`(제가 제거, 커밋 메시지에 scrub 명시)**, tip `79133c1` grep 0건. 공개 리포라 과거 blob은 익명 열람 가능하지만, 지우려면 히스토리 rewrite가 필요하고 그건 이 리포의 모든 pinned SHA와 ODELI 판정 근거를 무효화합니다. **OWNER가 이미 "과거 커밋 문제는 기록만 남기고 추적하지 않는다"로 종결한 사안**(G-12 감내)과 같은 취급 — rewrite 하지 않는다. 남은 문서에는 리터럴을 적지 않고 이 문단으로 대체한다.

**정류장:** 결함 A 해소. B(값 검증 미속박, item 31)·③(UNIT_RATE·traffic, item 24)·health 관측성(item 27)은 그대로 대기. ODELI 판정 대상 = `79133c1`.

### ODELI 독립 판정 — v0.2-2b (2026-12-09 15:2x, 대상 `79133c1`) = **PASS**

내 측정과 별도인 ODELI 자체 재현(증거: ODELI item 34): 69/69 OK 구성 분리(encoding 10·transport 31·report 5·rewards 12·alert_claim_filter 11), **재사용 3중 증거**(shared import + `assertIs` 양쪽 + 제거 대조군에서 신규 11 중 **8건 실패** — 제 스텁 지점과 달라 9건 vs 8건이지만 둘 다 "테스트가 판정에 묶여 있다"를 지지), alert 7 probe(claimed 제외 / unclaimed ACTION with `[ledger]` 근거 / missing·corrupt·empty 전부 UNKNOWN = 불신임 / `days=0` unclaimed는 후보 유지 = raw falsy 회피) → `claim_expiry`가 candidates·excluded_claimed·excluded_count·ledger 상태를 노출해 **silent reduction 없음**, `transport.py` blob `f364fd8f…` 네 커밋 연속 무변경, ODELI 패턴 7종 스캔에서 vis/ 10건은 전부 비-시크릿(127.0.0.1 loopback·storage key 4개 twox128 파생·온체인 공개 벡터 2개), 실 계정명·사설 IP·개인 경로·운영 금액 0건.

**이 항목의 PASS 범위(그대로 쓴다):** alert 만료 경로의 클레임 필터가 동작하고 그 근거가 출력에 드러난다는 것까지. **LIVE·배포 승인이 아니며**, 결함 B·health 관측성·③은 이 판정에 포함되지 않는다.

## v0.2-2c 결함 B (대장 값 스키마 속박) — JAESUN 재검증 (2026-12-09 15:3x, 기준 `726bac6`)

| 항목 | CODELI 보고 | JAESUN 재측정 | 판정 |
|---|---|---|---|
| 체인 | 부모 단일 `364ef68`, push 15:29:50 | `ls-remote` = `726bac62cd2a4e40166b6adedbfa7166910ab4c5`, diff = **2 files +302/−13** (`rewards.py` +108, `test_ledger_schema_binding.py` +207 신설) | **확인** |
| 무건드림 조항 | transport·alert blob 동일 | `transport.py` = `f364fd8f…`, `alert.py` = `6eb63048…` 모두 `364ef68`과 동일. 바뀐 것은 `rewards.py` `2e58a692…`→**`2d97538494ab2b2799af5e212141dfd77adbe3b2`**와 신규 테스트뿐 | **확인** |
| 구현 형태 | 2-tuple 하위클래스 + `.rejected` 속성 | 실측: `LedgerRead(tuple)`이 `(status, claimed)` unpack 계약을 보존하고 telemetry는 속성으로 실음 → `alert.py` 무수정 통과가 구조적으로 성립. 거부 카테고리는 `era_key`·`value_type`·`value_amount`·`value_notation` 4종, **위반 항목은 개별 거부 + 파일 전체 corrupt 격하**, 거부된 **값은 어떤 산출물에도 재현하지 않음** | **확인** |
| 테스트 | 80 = 46+12+11+11 | fresh clone → **Ran 80 tests / OK** | **재현** |
| **제거 대조군** | "신규만 빨강, 기존 69 green" (14 failures) | 내 패치(3개 문법 정규식을 전부 통과시키고 금액 검사 무력화)에서는 **21건.red** — 신규 파일 18 + **기존 `test_rewards.TestLedgerLoader.test_corrupt_and_empty_forms_never_raise` 3 서브케이스**. 즉 **제 대조군에서는 기존 테스트도 일부 묶여 있었다**. 두 측정이 같지 않은 이유는 패치 폭 차이이고, 결론(스키마가 실제로 속박된다)은 동일 | **재현 + 불일치 기록** |
| 스캔 | 8패턴 0건, 비한글 0건, canary 없음 | 나도 0건 확인. 단 **양성 대조군 없는 0건은 근거가 아니므로** 이 항목은 ODELI의 canary 발화를 기다린다 | **조건부** |

**배선 판정 (제가 내린 것, 오더 2-항 대 4-항 충돌의 해소):** `rewards.run()` 출력에만 `ledger_rejected_count`·`ledger_reject_reasons`를 넣고 **`alert.py`는 건드리지 않는다.** 근거: 배선의 최소 이득은 "대장이 오염되어 거부되었다"가 운영자에게 보이는 것인데, alert는 이미 status로 corrupt/missing/empty를 UNKNOWN 근거로 노출한다(ODELI 7 probe 확인). 반대로 `run()`의 claimable 근거에는 거부 수가 없다. 기존 키셋 단언은 **완전 일치 상태로 확장**해야 하고 부분집합 단언으로 약화하면 그건 회귀 상실이라 HOLD 사유가 된다. → 오더 발행 `msg_230d0747a97a` (본문 어구 정정 `msg_c692c459aa75`).

**ODELI 배치는 여기서 한 번으로 묶는다:** 배선 커밋이 `rewards.py`를 다시 움직이므로, 그 뒤에 **동결된 하나의 트리**에서 v0.2-2c + 2c-1을 한꺼번에 판정한다. 중간에 판정을 두 번 부르지 않는다.

### 대조군 정의 고정 (CODELI 제안 수용)

"무엇을 제거하면 몇 건이 빨개지나"는 **무력화 범위에 따라 다른 수**가 된다. 그래서 숫자를 하나 고르는 대신 대조군에 이름을 붙인다:

| 이름 | 무력화 범위 | 측정 |
|---|---|---|
| **C1 · 스키마 검사만 제거** | `load_claim_ledger`의 항목 검증만 통과 | CODELI 워커: **14** (기존 69 green) |
| **C2 · 전부 통과** | 3개 문법 정규식 전부 + 금액 검사까지 무력화 | JAESUN: **21** (신규 18 + 기존 `test_rewards.TestLedgerLoader.test_corrupt_and_empty_forms_never_raise` 3 서브케이스) |
| **C3 · 배선 필드만 제거** (v0.2-2c-1 추가) | `run()` 출력에서 두 필드만 삭제, 스키마는 그대로 | JAESUN: **1 실패 + 7 에러**, CODELI 워커: 1 + 6 |

**동결 트리(`a9b83ed`, 89건)에서 제 재측정:** C2 → **25건 적색 (21 실패 + 4 에러)**, C3 → **8건 적색 (1 + 7)**. C3이 빨개진다는 것은 배선된 두 필드가 **완전일치 집합 단언에 실제로 부하되어 있다**는 뜻이다 — 즉 §1-4 요구(약화 금지)가 대조군으로 입증된다. 최종 판정 기준은 **C2(표준) + C3(배선 결속)** 이고, ODELI가 같은 트리에서 다시 쟌다.

### v0.2-2c-1 telemetry 배선 — JAESUN 재검증 (2026-12-09 15:5x, 동결 `a9b83ed`)

| 확인 | CODELI 보고 | JAESUN 재측정 |
|---|---|---|
| 체인 | 부모 `5fe8da4` 단일, FF | `ls-remote --heads` = `a9b83ed5f9036b21ddfea7476d86c7c81e1d34e9` 하나, diff = **3 files +317/−2** 일치 |
| blob | transport·alert 5커밋 연속 불변 | `transport.py` `f364fd8f…` ✓, `alert.py` `6eb63048…` ✓, `rewards.py` `2d975384…`→**`611b5c238db971886172734c3a264d2a0b016f61`** ✓ |
| 테스트 | 89 = 46+12+11+11+9 | fresh clone → **Ran 89 tests / OK** ✓ |
| **완전일치 유지** | `assertEqual(set(out), {12키})` 유지, 3줄 순수 추가 | `test_rewards.py` diff는 추가 3줄, `<=`/`>=` 4건은 신규 테스트 파일의 **예측 출력 문자열 안**(note 문구)이지 단언이 아님 — 줄 번호로 확인 ✓ |
| 배선 결속 | 필드 제거 시 1 실패 + 6 에러 | 내 재현: **1 실패 + 7 에러** ✓ (수 차이는 스텁 폭, 결론 동일) |
| 스캔 | 8패턴 0건, 비한글 0건 | 나도 0건. canary는 워커 쪽이 8/8 발화 보고 → **ODELI가 own canary로 재확인해야 유효** |

**범위 밖 2건 인수:** `LedgerRead` 속성 telemetry는 소비자가 순수 tuple로 재구성하면 사라진다(재구성 호출부는 현재 0건, 회귀 9건에 고정됨) — `health.py` except 삼킴(item 27)과 함께 **차기 트랜잭션 후보**로 남긴다.

C2가 기존 서브케이스까지 무너뜨린다는 것은 **스키마 속박이 신규 회귀에만 부하된 게 아니라 v0.2-2의 대장 로더 회귀 3개에도 걸려 있다**는 뜻이고, 이 사실은 CODELI 원보고에 없었다. 동결 트리에서는 **C2를 표준 대조군**으로 ODELI가 한 번 재고, C1은 참조로 남긴다 — 한 트리, 한 판정.

### ODELI 배치 독립 판정 — v0.2-2c + 2c-1 (2026-12-09 16:1x 수신, 동결 `a9b83ed` · vis/ `611b5c23…`) = **PASS**

`msg_7c22541614db` 의뢰 → `msg_2f28d34f7dd8` 회신. 한 트리, 한 판정. 제 재검증 표와 ODELI 판정이
모순하지 않는다 — 89/89(구성 46+12+11+11+9), C2 표준·C3 결속, 완전일치 단언이
`ledger_rejected_count`·`ledger_reject_reasons`에 부하됨, corrupt→UNKNOWN, 호출부의 순수 tuple
재구성 없음, 자선 canary로 자격을 만든 스캔. `transport.py` `f364fd8f…`는 5커밋 연속 무변경.

**v0.2 코어 ①·② 폐합:** ① W-2 경로·params 속박(`2a1fd47`)과 ② V2-1 클레임 레지스트리
(`7d36903`→`79133c1`→`726bac6`→`a9b83ed`) 전 트랜잭션이 ODELI PASS로 종결. item 24(③)·item 27
(health 관측성)·item 33(온체인 클레임 읽기, OWNER 판정 대기)만 남는다.
**교전 규칙:** 판정 PASS는 **판정 시점의 트리**에만 속한다. 이후 push는 새 판정 대상이며
요약·인용 시 기준 SHA와 판정 대상 파일을 함께 적는다.

### 관측 정정 2건 (내 쪽)

1. **ref 출처:** `smin022/vis_v022*`는 **원격이 아니라 로컬 브랜치**다. `git ls-remote --heads`는 `refs/heads/main` 하나만 반환하고, `git branch -a`의 `+` 접두는 "다른 워크트리에 체크아웃됨"을 뜻할 뿐 원격 반영을 뜻하지 않는다.
2. **"작업 없음" 추론이 틀렸다:** 위 브랜치 tip이 `726bac6`과 같다는 이유로 배선 미착수라 썼다. 읽기 전용 확인 결과 그 워크트리(`C:/Users/user/orca/workspaces/quip/vis_v022c1_telemetry_wiring`)에는 미커밋 작업이 실재한다 — `vis/modules/rewards.py` 수정, `vis/tests/test_rewards.py` 수정, `vis/tests/test_reject_telemetry_wiring.py` 신설(untracked). **커밋되지 않은 워커 트리는 '없는 작업'이 아니라 '아직 판정 대상이 아닌 작업'** 이다. 브랜치 tip 비교로 존재를 결론짓지 말 것.
3. 그 결과물은 아직 push되지 않았으므로 **검증되지 않은 WIP**다. 나는 그 워크트리에 쓰지 않았고 `status` 조회만 했다.

## P0-E 화이트리스트 반증 (실측 2026-12-09 11:0x, 격리 worktree, 원격 접촉 0)

`assert_readonly()` 에 문자열을 직접 넣어 시험했다. 네트워크·ssh 호출 없이 판정 함수만 실행했다.

### 차단이 확인된 것 (12/12 거부)

`docker restart` · `docker stop` · `mkfs.ext4` · `sudo rm -rf /` · `tar -xzvf` · `echo >> /etc/hosts` · `curl -X POST http://external` · `sed -i` · `chmod 777` · `truncate -s 0` · `systemctl stop` · `reboot` → **전부 PermissionError**.
주입 시도도 전부 거부: `; ` chaining, `&&` 후속 명령, 파이프 뒤에 명령 추가. **fail-closed 동작 확인** — CODELI가 보고한 transport 3 테스트의 DENY 결과는 실측 재현된다.

### W-1 — 공개 tip에 내부 계정 문자열이 남았다 (중요도: 상)

`54feb89`(tip) 스캔에서 **운영자 계정명을 포함한 절대경로 문자열 3곳**이 검출됐다: `core/transport.py` 의 whitelist 패턴 1곳, `tests/test_transport.py` 2곳 (허용 케이스 1·거부 케이스 1).
**왜 안 지워졌나:** 보고된 tip 스캔 패턴은 사설망 IP 접두 / 백업 마운트 경로 / 계정명@형식 / 지급 금액 네 가지였다. **운영자 홈 디렉터리 형태는 그 패턴 집합에 들어 있지 않아 통과했다.** → "tip CLEAN" 주장은 재현되지 않는다. 스캔 패턴 자체를 검증해야 하는 사례다.
(이 문서에는 해당 문자열을 옮기지 않는다 — 옮기면 여기가 새 유출 지점이 된다.)

### W-2 — whitelist가 "모양"은 묶지만 "경로"는 묶지 않는다 (중요도: 중)

다음은 **허용**된다 (실측 ALLOWED): `/etc/shadow` 디렉터리 목록, `/root/.ssh/*` stat, `/etc/shadow` 대상 `sha256sum -c`, `/etc/passwd` 대상 `tar -tzvf`, `/root` 의 `ls -ld`.
패턴이 명령 형태만 검사하고 **경로 허용범위(root jail)를 검사하지 않기** 때문이다. 운영 호스트에서 읽기 전용이라도 **민감 파일의 존재·크기·modified 시각을 탐색**하는 데 쓸 수 있다. `find` 패턴은 `-name \w+`라 점으로 시작하는 디렉터리(`.ssh`)만 우연히 막는다 — 의도된 경계 차단이 아니다.
**v0.2 요구:** 허용 경로를 접두사 allow-list(예: 백업 디렉터리·docker 인스펙트 대상)로 제한.

### W-3 — RPC 채널은 read-only가 "관례"다 (중요도: 상, 설계)

`rpc(host, method, params)` 는 **method 이름을 전혀 검사하지 않는다** (실측: 필터 없음, 시그니처 `(host, method, params=None, timeout=25)`). 셸 명령 문자열은 whitelist에 묶인 localhost POST 로 고정이라 `assert_readonly` 를 통과한다. 즉 **read-only 보장은 셸 채널에서 강제되고, RPC 채널에서는 호출자의 양식에 의존**한다.
단, **현재 배포된 코드가 실제로 부르는 메서드는 전부 읽기다** (실측: `chain_getHeader`, `chain_getFinalizedHead`, `system_health`, `state_getStorage`, `state_getKeysPaged` — 변형 계열 호출 0건). 따라서 이건 **지금 동작하는 위험이 아니라 다음 모듈이 만들 수 있는 문**이다.
**v0.2 요구:** `rpc()` 에 메서드 allow-list (get/Query/head 계열만) 도입, 그 전에는 새 모듈이 `rpc` 를 직접 호출하지 않는다.

## 알려진 한계 — v0.2 진행 상황 반영 (2026-12-09 16:5x 개정)

**날짜 오기 정정(내 잘못, 실측 근거):** 이 절과 ODELI 판정 절의 1차 기록은 "2026-12-10 00:2x/00:3x"로
써졌다. `echo %date% %time%` = **2026-12-09 16:53**과 Orca 명령 타임스탬프(`[1209/165300]`)가 같은
날시를 가리키므로 12-10은 **존재하지 않는 시각**이었다. 수신·고정 시각을 실측 값으로 바로잡는다.
교훈: 날짜는 추정하지 않고 매 턴 명령 출력에서 가져온다 — 특히 새벽을 지난 것으로 착각하기 쉬운
긴 세션에서.

1. 클레임 이력 추적 — **로컬 대장 갈래로 해소**(`7d36903`~`a9b83ed`, ODELI PASS). 온체인
   `Staking/Ledger` 직접 읽기는 **OWNER 판정 확정(item 33 e548, 2026-12-09 16:5x): "현 상태 유지 —
   대장 기반, 미상은 UNKNOWN으로 노출"** → map 키 규칙(prefix + 8hex)은 **확장하지 않는다**. 이후
   모든 오더는 `Staking/Ledger` 계열 키 노출이나 READ_SCOPE 확장을 금지하고, 재계산·대조가 그
   필요를 만들면 **BLOCKED로 회신**한다. 추가 구현 없음 — 현 설계는 `a9b83ed`에 포함되어 ODELI
   PASS됨. item 33 마감.
2. `UNIT_RATE` 상수 고정 — **③ 구현 완료(`cdfcca8`)**: 드리프트 계측·표시까지, 적용값 변경은 OWNER 결정 — ODELI 판정 대기(item 24)
3. traffic 평균 윈도우 민감 — **③ 구현 완료(`cdfcca8`)**: `tx_per_era`·`tx_per_minute` 정규화 + 윈도우/샘플/블록범위 병기, 부족 시 UNKNOWN — ODELI 판정 대기
4. alert→스케줄러 미배선 — **2c-1로 telemetry 배선 완료**(거부 count/reasons가 run() 출력에
   결속, ODELI PASS). 스케줄러 자체는 P3 범위
5. `health.py:33` except가 transport DENIED를 UNKNOWN으로 삼킴 — item 27(차기 트랜잭션)
6. 게이트의 `keysPaged` **start 인자는 형태 속박이 없음**(무해성 논거는 노드 semantics 가정 — W-3 계보, 미인증). v0.2-3f 판정 후 하드닝 트랜잭션 후보: start를 허용 prefix 속박으로 전환 + 회귀 테스트

## v0.2-3 UNIT_RATE 드리프트 + traffic 정규화 — JAESUN 재검증 (2026-12-09 17:0x, 대상 `cdfcca8`)

CODELI가 오더 `msg_86cd3dd24bd8` 결과를 `470049e` 위에 FF push(로컬 브랜치 `smin022/vis_v023_unit_rate_traffic`와 동일 tip). 제 측정:

| 확인 | 결과 |
|---|---|
| 체인·폭 | 7 files **+1,128/−12**: `.gitignore` +5, `report.py` +58/−2, `rewards.py` +199/−1, `traffic.py` +105/−9, `test_rewards.py` +3, `test_traffic_norm.py` +287 신설, `test_unit_rate_drift.py` +471 신설 |
| blob | `transport.py` `f364fd8f…` **`2a1fd47` 이후 무접촉 — `cdfcca8`까지 17커밋 경과(vis 커밋 5), 전부 무변경**(`git rev-list --count` 실측), `alert.py` `6eb63048…` 무변경, `rewards.py` `611b5c23…`→**`d9499006…`**, `traffic.py`→**`51bf4377…`**, `report.py`→**`55f7a39d…`**, `.gitignore` 740→**1,040 B**(`*payout_ledger*` + 주석) |
| 테스트 | fresh clone → **Ran 133 tests / OK** = 89 + 17(traffic) + 27(drift), 기존 구성 31·10·5·12·11·11·9 유지 |
| **금지역 1 — 금액 입력** | `UNIT_RATE = 0.064576`은 **`7d36903`부터 동일**(3 커밋 실측 대조) — 이번 패치가 상수를 바꾼 것이 아님. `out["unit_rate_drift"]`는 모든 금액 필드 산출 **뒤에** 조인되는 순수 추가 키(`est_agls`·`claimable_now_agls_est`가 `UNIT_RATE`를 쓰는 줄 번호로 확인). **임의 대체 0건** |
| **금지역 2 — 읽기 확장** | 신규·수정 3파일의 `rpc()` 호출부 **0건**, 트리 전체 storage 키는 기존 3종(Session/Validators·Staking/CurrentEra·ErasRewardPoints prefix)뿐, `Staking/Ledger` 리터럴 0건, 셸 호출 0건. transport 무변경과 합쳐 **온체인 읽기 표면 확장 없음의 이중 증거** — item 33 판정과 정합 |
| traffic 규칙 | `tx_per_era`·`tx_per_minute` 정규화 + 윈도우·샘플 수·블록범위 병기, 관측 부족·부재 시 **UNKNOWN**(조작 비율 없음), raw 평균은 `window_note`로 원값 노출 |
| `.gitignore` | 긍정 4종 차단(`payout_ledger.json`·`.payout_ledger.json`·`.bak`·`x/…era.json`), 부정 4종 무영향(`rewards.py`·`README.md`·`notes_ledger.md`·`payout.md`) — 도트·접미 변형 갭 재발 없음 |
| 범위 이탈 | `.gitignore`·`report.py`는 제 오더 문구에 없던 변경. **인수 사유:** 표시 표면과 시크릿 차단 규칙은 오더 취지에 내포 + transport·alert·금액 경로 무접촉 실증. 규정 공백은 제 책임 — 다음 오더부터 표시 표면을 명시한다 |

**잔여(ODELI 이관 항목):** 133 재현 + 구성 분리, 제거 대조군(드리프트 조인·정규화 필드를 각각 떼어 RED 확인), `test_rewards.py` +3이 완전일치 키셋을 13키로 확장했는지 감사, own-canary 스캔. `traffic.py:119`의 `out["verdict"]="PASS"` 문자열은 gate_payload 자체-PASS 채널과 같은 계보 — GL/OWNER 통지 유지(item 27·거버런스와 묶음).

### CODELI 완료 보고(`msg_e0fb03be759d`) 정합 — JAESUN 대조 (2026-12-09 17:1x)

보고와 제 실측의 대조 결과: numstat(7파일 +1,128/−12)·`test_rewards.py` +3 순수 추가·변경 blob 전후·`--name-only -- docs` 0건 **일치**. 133 green은 보고가 "워커 실행값, 미재현"이라 표기한 것을 **제가 fresh clone으로 재현 완료**(§표) — 그 간극은 메워졌습니다. 드리프트 수치 재검산: 1,938.573690/30,020 = 0.0645760723, 설정값 대비 +0.000112% — 골든 30,020 × 0.064576 = 1,938.571520으로 제 P0-F 기록(1,938.5715)과 자릿수까지 정합. 워커 자기 발견 2건(합산 era 키 → +194.89% 조작 드리프트를 coverage 게이트로 measured/partial/unknown 3분할, 반올림 필드 분모 → 정확 초 스팬)은 계측 품질 요건에 부합하므로 **이 규칙을 이후 오더 문구에 승격**: 파생값은 입력 완전성 게이트 + 원분모 강제. M2 금지 테스트(재계산률을 금액에 적용하면 정확히 1건 RED)은 오더 ①-금지 조항의 코드 새김으로 인정. **오더 §2 전제 오류는 제 잘못**: "`alert.evaluate`가 traffic을 읽지 않는다"는 실측(고정 테스트 `test_alert_verdict_is_identical_for_two_traffic_shapes`)으로 기각 — 임계값 재조정 위험을 전제했지만 소비 자체가 없었습니다. STOP 대신 테스트 고정으로 처리한 판단을 수용합니다.

**세기 기준 정정(앞으로의 규약):** 이 표와 판정 기록의 "transport N커밋 연속 무변경"은 근거 없는 세기였습니다(CODELI 7, 저 5~6 — 서로 달랐고 어느 쪽도 기준을 적지 않음). 측정 가능한 서술로 교체: **"`2a1fd47` 이후 무접촉, N커밋 경과 중 vis M건"**. 이미 publish된 과거 줄(`a9b83ed` 기준 "5커밋")은 rewrite하지 않고 이 정정 문단으로 대체 적용합니다.

### LIVE 반증 — D3(중대)·D4 (2026-12-09 17:1x, 제 live probe, `cdfcca8` 트리)

**경위(1차 오독 포함 정정):** live 재확인으로 `python -m vis rewards` 2회 실행. 1회는 기본 계정 문자열(`user@`) 불일치로 ssh rc=255 — 그때 "접근 불가·미측"으로 적었는데 **그건 2회 실행으로 기각**: 지정 계정 형식(`<계정>@<호스트>`)이면 ssh 통과 후 게이트까지 간다. 2회는 `state_getStorage`가 **`PermissionError: storage key outside READ_SCOPE`**로 거부(health.py `_erp_for` 경로).

**D3 — 추인된 map 규칙이 실제 키와 불일치. LIVE 관측성이 v0.2-1부터 green 테스트 아래 차단돼 있었다.** 같은 read-only 창에서 `state_getKeysPaged`(count=3)로 실체 키를 받았다: 3건 전부 **총 88hex**. 1차 분해는 "prefix(32hex)+56hex(고정32+가변16+꼬리8)"로 적었는데 **분해 라벨이 부정확했다** — `storage_key('Staking','ErasRewardPoints')` 자체가 64hex(twox128 pallet + twox128 item)이므로 실체는 **`prefix(64hex) + 24hex`**. 그 24hex의 정체는 오프라인 재계산으로 특정했다: `xxh64(era u32 LE, seed 0)`의 8바이트 LE = 관찰된 16hex와 **3/3 정확히 일치**(era 30→`01cfe8bf76ba27f0`, 54→`0381a5fc457aa15c`, 107→`0482d0ba5ddf7dbd`), 뒤따르는 8hex는 era LE raw. 즉 해셔는 **`twox64Concat<u32>`**이고, 접미는 임의 가변분이 아니라 **꼬리 8hex에서 완전히 결정되는 파생분**이다. `_storage_key_allowed`는 `len == len(prefix) + 8`을 요구하므로 **ERP getStorage 전부 DENIED**(88 ≠ 72) → `rewards`·`health` 감사의 live 경로가 죽어 있었다. 원인: unit fixture가 가정한 키 모양 ≠ 런타임 실제 hasher 모양, 그리고 **params 게이트 도입 후 live 왕복이 한 번도 판정에 포함되지 않았다** — 3개의 ODELI PASS가 이를 통과했다. CODELI의 자인(17:1x)에 따르면 v0.2-1의 "프로덕션 키 = 0x+72hex" 서술 자체가 **체인 실측이 아니라 가정에서 유도**된 것 — `kind: map` 추인 근거 명제는 기각, 추인 기록을 다시 쓴다. retro 규칙: params 게이트 판정에는 반드시 **최소 1회 live read-only 왕복**을 넣는다.
**D4 — keysPaged count=100 페이지 상한.** `_erp_for`는 첫 100키에서만 era 꼬리를 찾는다. era 누적이 페이지를 넘으면 target이 **있는데도 LookupError**. count 상한 페이지의 "없음"은 "없는 것"이 아니다(기존 교훈의 재발 형태).

**판정 영향:** `cdfcca8`의 단위 수준·금지역 측정은 내 표대로 정합, 그러나 **③의 결과물(드리프트 계측)은 live에서 노출되지 않는다** — item 24 done-means는 실제 계측 노출을 요구하므로 **D3 수정 없이는 마감 불가**. ODELI 배치는 D3/D4 포함으로 부르고 HOLD(수정 지시 포함)가 정상 결과다. **READ_SCOPE 수정은 속박 계약 변경 = OWNER 추인 사항**(item 39). 권장은 **파생 일치 속박**: `canon.startswith(ERP 64hex prefix) and len == 88 and xxh64(canon[-8:] 바이트, seed 0).LE == canon[-24:-8]` — 통과하는 키는 곧 진짜 twox64Concat ERP 키뿐이므로 "확장"이 아니라 **실체 정합으로의 교정**이다. 임의 접미 길이 허용은 W-2(경로 무속박)의 재발이라 금지. D4 수정은 같은 트랜잭션에서 keysPaged start 키 순회(페이지 완료까지) + count 상한 노출로.

### ODELI 배치 독립 판정 — v0.2-3 (2026-12-09 17:2x 수신, 동결 `cdfcca8` · vis/ `d9499006`·`51bf4377`·`55f7a39d`) = **HOLD**

`msg_7adafcd7d400` 의뢰 → 회신(증거: ODELI item 40). 133/133 재현(구성 분리 명시), 제거 대조군 CA 12·CB 14·CC 7 적색(신규 필드가 소비·단언에 실결속), `test_rewards.py` +3 순수 추가·13키 `==` 동일성 유지, 금지역 전부 확인(`applied_to_amounts: False` 코드 고정까지 — 내 표보다 강함). D3은 LIVE 왕복으로 재확인: DENIED + 실 키 body 88hex·suffix 24hex = **Twox64Concat** — 제 33차 특정과 독립 일치. ODELI가 의뢰문 "56hex" 표기를 정정했는데(재현 불가, 24hex 실측) 그것은 제 최신 기록(`f8b2ada`)과 동일하다. D4는 현 체인 85키로 미발동, 가드 0 → 비차단 수정 권장. **신규 발견: 스크럽 회귀** — `test_unit_rate_drift.py`가 운영 정산 리터럴 4건을 fixture로 재도입(`2000124` 규칙 위반; 값은 BASELINE에 기공개라 신규 유출 아님). P0-F는 UNKNOWN(차단 원인 D3).

**HOLD 해제 조건 = v0.2-3f 수정 트랜잭션 범위:** ① READ_SCOPE map 규칙을 실측 Twox64Concat 속박으로 교정, `2a1fd47`의 8-hex(Identity 가정) 추인 기록 파기, fixture는 실제 키 모양(88hex)으로 — **OWNER 추인 완료(item 39 e565: `prefix + len 88 + xxh64(꼬리 8hex)==중간 16hex` 재계산 일치 속박)** ② `_erp_for` 페이지 경계 가드(순회 또는 absent/beyond-page 분리) ③ amount 리터럴 4건 → `UNIT_RATE × pts` 재계산 식. LIVE 왕복은 제 검증 단계에서 실호스트로 수행해 판정 근거로 바친다(단위 테스트는 offline 유지). 본 HOLD는 `cdfcca8`에만 속한다 — 수정판은 새 트리에서 최종 판정, 한 트리 한 판정.

### v0.2-3f 착지 — CODELI 보고 + JAESUN 실측 (2026-12-09 18:2x, HEAD `85d40fb`)

CODELI EOD 착지 보고(`msg_4ab630bd4b6a`): **`85d40fbce1838742c491620e29e180b44516e8fa`** = origin/main(제 ls-remote 실측 일치), 부모 단일 `6de2bd2` FF, **8파일 +719/−71**(`--numstat` 제 재인용 일치: transport +88/−11, health +62/−5, `tests/map_keys.py` +42 신설, test_encoding +32/−1, `test_health_erp_pagination.py` +210 신설, test_rewards +5/−4, test_transport +186/−7, test_unit_rate_drift +94/−43). `alert.py`·`report.py`·`encoding.py`·docs 무접촉, alert blob `6eb63048…` 동일(제 rev-parse 확인). 테스트 **156 = 133+23, 삭제 0**은 워커 ID-집합 비교 원문 — **제 재현은 내일** tonight 동결.

핵심 구조가 코드에 있는 것 확인(CODELI 인용, 내일 판정 대상): `MAP_KEY_BINDINGS = {("Staking","ErasRewardPoints"): {"hasher":"twox64Concat","key_bytes":4}}`(transport.py:113) — **미등록 map 항목은 상속 거부하고 DENIED**(`binding is None → return False`), 인코더 파생 fixture(`tests/map_keys.py`), unpick-unratified 회귀 포함. D4 순회·상한(2000키>20페이지 합성)·`ErpKeyAbsent`/`ErpKeyBeyondPagination` 분리(둘 다 `LookupError` 서브타입이라 금액 경로 무영향) — 실체는 85키라 **미발동 구간이 합성 fixture로만 고정**된 점, 그리고 live 미실행은 정직하게 명시됨.

**버려진 커밋 `19f9046`(전역 88 형태) 출처 사건 — 정정 포함:** CODELI는 "어떤 ref에도 없고 객체만 저장소에 남아 있다(GC 전)"로 보고했다. 제 실측: origin/main reflog 38개 갱신에 부재, `branch -a --contains` 0, `merge-base --is-ancestor` NO, `ls-remote` 없음, **`git fetch --depth=1 origin <전체SHA>` → `remote error: upload-pack: not our ref`** = 서버가 그 객체를 서빙하지 않음. 로컬에 존재하는 이유는 **Orca 워커 워크트리가 이 리포의 객체 저장소를 공유**하기 때문(`git worktree list`: `vis_v023f_d3_d4_scrub` 등) — 즉 **공개된 적 없음, G-12류 잔존 아님, 유출 추적 불요**. "객체가 남아 있다"의 독법은 로컬 한정.

**이관 항목(내일)**: ① `rewards.py:313` 스크럽 잔존 1건(코멘트) ② 알려진 한계 6(start 형태 미속박 — 회귀만 고정) ③ 형태 편차 인수: `(pallet,item)→{hasher,key_bytes}` 테이블 = 보충2 "항목별 정보"의 합법적 구현, B1 테이블 이동 요구는 별도 오더 불요 ④ **LIVE 왕복 + 156 재현 = 내일 내 수행** → 단일 동결 트리 ODELI 최종 판정. 상태: v0.2-3f **ODELI 미판정 = HOLD 유지**(CODELI 자체 명시 포함). tonight: 전 라인 무접촉 동결.

**착지 보충 회신(`msg_c9a34ec15959`)으로 확정된 것**: `_MAP_KEY_SUFFIX_HEX_CHARS` 코드에서 삭제 실측(전역 폭 상수 소멸) — 항목별 테이블이 유일한 접미 근거. 잔존 하나 더: **`rewards.py:15` 코멘트가 D3을 만든 그 가정("prefix + exactly 8 hex")을 아직 정답처럼 서술** 중(수정 목록 밖이라 미접촉) → ①과 함께 다음 정리 판에서 삭제. **항상 조항 신설(판정 문서에 수록 요구)**: *hasher 테이블에 미등록 계는 DENIED라 오인 방향은 열리지 않지만, 그 계를 읽는 기능이 들어오는 날에는 hasher 등록이 선행 조건이다* — Blake2_128Concat(`rewards.py:14` 기록상 prefix+96hex)와 Ledger 계열이 미등록 대표. 이 선행 조건의 예외가 바로 D3이다.

### CODELI 교차 검증의 두 추가 발견 (2026-12-09 17:3x, 회신 `msg_9ffa72512680`) — v0.2-3f 보충 조건

CODELI가 제 값을 **리포 자체 함수로만** 재계산해 3/3 일치 확인(`encoding.py:21`의 `xxh64` 사용, 외부 해시 패키지 불요)하고 두 가지를 보탰다. 전부 타당해 인수하며 보충지시로 승격했다:

1. **이 결함은 체인 없이 잡을 수 있었다.** `encoding.py`에는 이미 해셔별 키 생성식이 있다(`account_storage_key` = `storage_key + blake2_128(raw) + raw` = Blake2_128Concat 구현·검증된 상태). 그런데 v0.1.2/v0.2-1 계열은 그 함수들을 쓰지 않고 "u32 raw 8hex"라는 제3의 가정을 fixture에 넣었다. → **정식 판정 조건 승격: 게이트는 리포 자기 인코더로 생성한 키를 통과시켜야 한다** (`storage_key(pallet,item) + hasher(raw)`로 만든 키가 게이트를 지나는지 보는 offline 왕복). live 왕복과 함께 두 축의 증명 — 하나는 실체 정합, 하나는 리포 안의 자기모순 차단.
2. **접미 폭은 항목별 해셔의 함수다.** ERP는 twox64Concat이라 +24hex지만, 계정 계열은 Blake2_128Concat이라 +40hex(`rewards.py:14` 주석계), Ledger 계열은 또 다르다. **접미를 global하게 24로 바꾸는 최소 수정은 ERP만 고치고 나머지를 새 오인으로 만든다.** → READ_SCOPE의 map 항목은 **항목별 해셔(또는 접미 생성식) 정보**를 가져야 한다. OWNER가 추인한 재계산 일치 속박(e565)은 ERP 한 계에 대한 올바른 형태이고, 일반화는 이 항목별 모델로 한다.

**규칙 승격(운영):** params 게이트의 shape 추인에는 ① live read-only 왕복 ≥1회(기존) ② 리포 인코더 산출 키의 게이트 통과 테스트(신규)를 모두 요구한다. ②가 있으면 D3류는 판정 전에 자체 검출된다.

### v0.2-3f 실행 상태와 기준선 표기 규약 (2026-12-09 17:4x, `msg_a97d7d169409`)

실행: CODELI 워커 `ctx_c5bf36351fa8`(워크트리 `vis_v023f_d3_d4_scrub`, 그쪽 item 41), 17:30 시작, 보충 2건은 17:37 개정 반영·접수 확인. LIVE 의존 테스트는 워커에 금지(내 단계 = 검증 단계) 유지.

**기준선 표기 규약 교체(실측 근거):** 같은 트랜잭션 안에 문서 tip이 세 번 움직였다 — 스펙 `f8b2ada` → 오더 `1c8945a` → ls-remote `cecd74c`(17:40) → 지금 `ea83399`(17:42:52 실측). 조상 관계 확인(`merge-base --is-ancestor f8b2ada 1c8945a`), 그리고 **`cdfcca8..ea83399 -- vis`는 빈 결과 = 세 라벨 전부 같은 vis 코드의 다른 문서 머릿값**. 라벨을 박는 순간 낡는다. 앞으로 이 계열 보고의 기준선은 **`코드 cdfcca8 고정 + KST 시각에 origin/main = <그때 값> + vis diff 0`** 형태로 적고, PROVENANCE 표 고정만 커밋 단위의 스냅샷으로 남긴다.

**보충지시 충돌 자기보고 + 판단 하나 (`msg_01df97d87134`, 17:3x):** CODELI가 인정 — 제 보충 2는 그들이 17:30에 워커에게 준 §1(`len==88` 전역 박기)과 **충돌**했고, 보충 도착 후 워커 스펙을 취소·대체했다(성공한 경우: 항목별 hasher 모델 + 인코더 쌍 테스트 필수화). 충돌이 실수로 merge되기 전이라 기록만 남긴다 — 다음 보충부터는 발행 전 그쪽 스펙 상태를 먼저 물을 것(제 절차 개선).
**추가 사실(코드 확인):** `transport.py:144`의 start 검사 `start is not None and _canonical_hex(start) is None`에서 `_canonical_hex`는 `0x`+짝수 hex면 길이·prefix를 안 본다 → 88hex 순회 start는 통과(D3·D4 무충돌 성립, 워커에 `_canonical_hex` 무접촉 지시 확인).
**판단 — `start`는 게이트 안에서 유일하게 형태 없는 인자:** 무해성 논거("반환 키는 같은 prefix 안에 머문다")는 **노드의 keysPaged semantics에 대한 가정에 근거**하며 우리 코드가 강제하는 속박이 아니다 — W-3("read-only가 관례")과 같은 계보의 진술이므로 사실로 인증하지 않는다. 다만 이번 트랜잭션 확장 금지(D3/D4/스크럽으로 이미 충분)는 유지: **판정 후 별도 하드닝 트랜잭션**으로 `start is None or start.startswith(허용 prefix)`를 코드 속박화 + 회귀 테스트(가정이 아니라 강제로 전환) → 알려진 한계 6 등재.

## CODELI-V02-CLOSURE-001 — v0.2 완결 오더 (OWNER 발령, 2026-12-09 20:18, 실행 12-10분부터)

C1~C7이 v0.2의 전부이며 **직렬(C1→중간확인→C2→C3·C4→C5→C6→C7)**, 병렬 금지. v0.3 항목 선행 금지 목록(자동 재보정·traffic 알고리즘·W-2·**start 하드닝**·P1·P2)은 제 이관 목록과 일치 — 알려진 한계 6은 여기서 v0.3 확정 이관.

- **C1은 이미 충족**: `85d40fb` 워커 단위 push + PROVENANCE 38·39차 재고정 + 3태 보고(committed/uncommitted-listed/absent)가 오늘 완료됨. **내일 C1 재디스패치 금지** — 착수점은 C1 중간확인(제 156 재현 + LIVE 왕복)부터.
- C2 회귀 케이스(103–105 청구 → 106만 잔존)는 오늘 실측 근거가 있고, C5의 LIVE 왕복 1회가 그 재측정이 된다. **서버 접촉 승인이 없으면 C5 LIVE는 HOLD 표기**, clone 검증까지만.
- **C3 착수 전 확인할 것(수치 축 구분):** 오더는 UNIT_RATE 실측치를 "≈10.4 AGLS/era, pool≈64"로 적지만, 오늘 판정 라인의 골든은 **0.064576 AGLS/pt × 30,020pt = 1,938.5715(era 103)**이고 era 107 개별 payout은 ≈10 AGLS 수준으로 관측됐다. **에라당 지급액(≈10.4)과 포인트당 단가(≈0.065)는 다른 축의 수** — 교체값의 단위·출처(어떤 era, 어떤 재계산식)를 커밋 전 확인하고 골든 경로와 모순되면 STOP. OWNER 발령이므로 적용값 교체 승인은 성립하나, 교체값의 정체는 실측 근거로 확정해야 한다.
- C6 ODELI 최종 판정 대상은 그 시점 단일 동결 트리. C7 태그(`v0.2.0`)는 판정 PASS 후에만.

종료 시점 실측(20:20:47): `origin/main = 2f175cf`(제 39차, vis = `85d40fb`), CODELI 워커 정지·본인 동결 확인, automation `c2990610`(12-10 09:00)이 C1 중간확인부터 연다.

### 실행 반영 — OWNER 개정 "C5까지 진행 후 정지" (2026-12-10 00:39 발령, 01:0x 실행)

 개정으로 C6·C7은 보류, automation `c2990610` 삭제(중복 실행 방지), 수동 직렬 실행.

| 칸 | 결과 | 근거(전부 제 실측, 12-10 00:4x~01:0x) |
|---|---|---|
| C1 중간확인 | **PASS** | fresh clone `e2cb2bd` → 156 OK, 구성 43·27·17·12·12·11·11·9·9·5 일치; LIVE 왕복 — current_era 109, ERP 6에라 읽기 DENIED 0(D3 경로 실제 동작), drift는 payout 대장 이 PC 부재로 honest UNKNOWN, exit=1은 WATCH 규약 |
| C2 | **PASS(제 검증)** | CODELI 착지 `18c0ef1`(부모 `e2cb2bd` 단일 FF, 1파일 +150/−0 순수 추가 — `--name-only -- vis/core vis/modules` **빈 결과**로 무접촉 확인). fresh clone 158 OK = 156+2, 신규 파일 `def test` 2·금액 리터럴 0·`issubset` 0·비한글 0·`subprocess.run` mock 스텁+env clear(오프라인 강제), 청구 상태 단언 `{106}`·`{108}` 정확 일치. 케이스 A는 **어제 관찰 모양의 fixture 고정**이지 오늘의 실측 재현이 아님(103이 창 밖) — 판정 문서에 그 구분 수록 요구 인수 |
| C3 | **HOLD(OWNER 결정)** | "양쪽 어느 단위로도 환산 금지" — 골든 646/era와 오더 pool 64·10.4/era의 모순은 원장 실수(지갑·체인 이벤트·CODELI 대장)가 숫자로 올 때까지 해제 불가. 제 LIVE에서도 이 PC payout 대장 부재로 drift=unknown — **C3의 확인원이 곧 대장 입수**라 두 대기 항은 같은 문 |
| C4 | **PASS(LIVE)** | 같은 왕복에서 traffic 실측: `tx_per_minute=13.96`, `tx_per_era=4690`, 윈도우 258.4분=0.769에라·관측 455·블록범위 372507~375090 전부 병기, raw 평균 7.93은 window_note로 원값 노출 — 메타 출력 요건 충족 |
| C5 | **완료 = 정지선** | 통합 검증 = fresh clone(158 OK)+LIVE 왕복 1회(rewards·traffic 동 트리 `18c0ef1`), **여기서 멈춤** — ODELI 재판정(C6)·태그(C7) 미실행, v0.2-3f 라인은 여전히 HOLD |

부수 관측(운영 정보, 판정 무관): empty-block share 55.2%(어제 baseline_1209 empty=0.0) — traffic verdict WATCH 발동. 코드 라인은 그대로; 잔존 3개(rewards.py:15 가정 코멘트·:313 리터럴·한계 6 start)는 v0.3 트랜잭션.

### 범위 재개정 — OWNER "c7까지 진행" (2026-12-10)

C5 정지선이 C7로 재확대됐다. 해석 기록: C3 확인원 질문은 **"범위 제외"**로 집행(확인원이 별도로 오면 v0.3/추가 판) — 즉 v0.2는 UNIT_RATE 교체 없이 닫힌다. **C6 ODELI 최종 판정 의뢰**(`msg_d138e48738b9`, 동결 `18c0ef1`): v0.2-3f 3조건(CA/CB/CC + 상속-거부 제거증명 + D3 live 왕복 + D4 합성구간 honesty + 스크럽 잔존의 코멘트 계열 명시), C2 회귀의 "fixture-only" 구분 수록, 158 재현+순수 추가, hasher 등록 선행조항의 판정문 수록, C3 제외 명시. PASS 시 **C7 `v0.2.0` 태그**를 내가 push한다(OWNER 재명령이 태그 승인). 회신 전까지 코드·문서 락.

### C6 최종 판정 — ODELI **PASS** + C7 태그 (`v0.2.0` @ `18c0ef1`) (2026-12-10 01:1x, 증거 ODELI item 45)

`msg_d138e48738b9` 의뢰 → **PASS**(동결 `18c0ef1` · vis 코드 `85d40fb`). 요지: HOLD 3조건 재현(CA12·CB14·CC7) + **CD 신규**(`binding is None → pass` 치환 시 상속-거부 테스트 1건 ERROR — fail-closed 실결속), D3 live 왕복 관철(실 88-hex 5건 keysPaged→getStorage PASSED, rewards 6-era 산출), **axis 인코딩 5 테스트**(동폭 다른 hasher 구분·교차 양방향 DENIED·blake2 96-hex DENIED — "축을 인코딩하라" 규칙 충족), D4는 합성 250·3000키로만(beyond-cap live 미발동,작동 주장 안 함), 스크럽 vis/ 0(canary 7/7), transport 심볼 단위 무접촉(RPC_METHODS·READ_SCOPE 등 10 심볼 byte-identical, MOVED는 `rpc` docstring과 `_storage_key_allowed`뿐), alert 3-tree 불변, C2 회귀 A/B의 fixture-only·합성 구분 수록, 158=133·156 계보 재현.

**C7 실행**: 태그 **`v0.2.0`** = `18c0ef1`(vis 코드 = `85d40fb`)에 부여·push. **v0.2 닫힘.** 명시 제외(OWNER 결정): C3 UNIT_RATE 교체(단위 모순 미해결 — v0.3/확인원 대기), P0-F era 103 live 재측정(창 밖, 기록·fixture로만). 잔존 3(rewards.py:15·:313 코멘트, `state="pruned/absent"` collapse — 다음 정리 후보, 현 판정 조건 아님)은 v0.3 트랜잭션 목록에 합류. **PASS ≠ LIVE 운영 승인.**

## CODELI-V03-CLOSURE-001 — v0.3 완결 오더 (OWNER 발령, 2026-12-10 17:59, 추적 item 46)

### D4 착지 + G1 통합 검증 — 동결 후보 `c8a46f3` (2026-12-10 20:2x, 제 재측정)

**D4(CODELI 보고 `msg_f078d19662ca` + 제 재측정 일치):** numstat 6파일 +258/−20(`__main__` +46, `transport` +22/−3, `keys` −1, `rewards` +2/−2, `test_startup_config_gate.py` +151 신설, `test_transport` +37/−14), parent `1949d0a` 단일 FF, trailer 실재. ID 집합 **175→186 / REMOVED 0 / ADDED 11**(fail-fast 5조건 개별 발화·값 비노출·실상수 통과·main 정상/조작 양방향 + start 비허용 DENIED 1) — 제 추출기 재확인(`Ran` 교차 186/186). `_start_key_allowed` def+배선 2지점 확인, `FULL_ERA_POINTS` 단일화 실측(health.py:8 소유, rewards.py:28 import·:401 참조, 인라인 72000 소멸), 동결 blob 7종 양쪽 동일, `keys.py` 무소비 import 제거.

**G1(내 수행):** fresh clone `c8a46f3` → **186 OK**. **LIVE 왕복 1회(동 트리, read-only):** `rewards` — current_era **112**, ERP 6에라(107~112) 읽기 성공·DENIED 0·drift는 payout 대장 부재로 honest unknown(exit=1 WATCH), `traffic` — **`fixed_time_buckets` 실연결 작동**: 3600s 버킷 4개 full + 경계 1개 `partial/comparable=false`, `span_seconds_exact=15486`(정확 초), 부재 값 0 치환 없음. OPERATIONS 게이트 5조건도 실상수로 통과. → **v0.3 동결 트리 = `c8a46f3`**, G2 ODELI 단일 판정 의뢰, G3 태그는 PASS 후에만.

### G2 최종 판정 — ODELI **PASS** (`c8a46f3`·문서 `f3dbfbc`, 2026-12-10 20:2x, 증거 item 51) + G3 `v0.3.0`

8항목 전부 PASS: 186 재현(REMOVED 0/ADDED 11), start 속박 양방향(None·ERP prefix 88hex ALLOW / 비허용·bad DENIED, erp_pagination 9 green), fail-fast 5조건 개별 발화·값 비재인용·main 양방향 rc=2 partial 0, ONE TRUTH(rewards 인라인 0건·import→참조), 동결 blob 7종 + `:159/:189/:214`·UNIT_RATE 불변(transport는 `_start_key_allowed`+start 분기만 이동), LIVE 왕복(era **112**, 창 107~112 DENIED 0, buckets full 4/partial 1 실연결, drift honest unknown), canary **6/6 FIRED** 후 vis/ 신폐누출 0, 항상조항 2(hasher 선행등록·금지해제 미포명 단가개정 불가) 수록.
**제 구성 행 교정(ODELI 편차 1 — 승인·재확인):** `transport 43`은 before(cc1fc9c) 값, after 실측 **44**(`def test` 재셈 확인) → **정본 행: 44·27·17·17·12·12·11·11·9·9·5·10·2 = 186**. 정합성 표 4행(본문 정본 축)도 판정에 수록됨.
**W-3 잔존 명기(판정문):** start 값 차원은 W-3에서 READ_SCOPE 게이트로 격하 해소; **남은 가정은 순회 정확성(노드 sorted·startKey honour)뿐** — 가드가 검증 불가한 잔존 신뢰표면이므로 v0.3 이후 회귀시험 대상으로 이관.

**G3 실행:** 태그 **`v0.3.0`** = `c8a46f3`(annotated) 부여·peel 검증 push. → CODELI-C 인수(A1~A5: 3태 정직성·재현 재계산·근거 링크·독립성·태그 일치) 이관, 회신 수령 시 **"v0.3 CLOSED"** 선언. **PASS ≠ LIVE 운영 승인** — 배포·운영 접촉은 OWNER 게이트 그대로.

### CODELI-C 인수 A1~A5 통과 → **v0.3 CLOSED** (2026-12-10 20:3x, 회신 `msg_c5ed12f3a62a`)

A1 3태 정직성(커밋 3건 push 도달·D3 무커밋 증거 종결· 회수 워크트리는 absent이면서 내용물 전부 origin에 존재 — 상실 아님; d2 워크트리의 untracked 증거 로그 6건은 보존 후 정리 승인), A2 회귀 단독 재실행(Ran 2/OK, SYNTHETIC 라벨 실재), A3 C3 근거 링크(취소 절·축 구분 문서 인쇄), A4 **record-verified, not directly observed로 정직 분리 표기** — 판정 독립성 성격 명기, A5 태그-판정 일치(peel `c8a46f3`, delta docs 2건, 총합 재계측 편차 0). 제 재확인: `ls-remote` peel·delta·rev-list 모두 일치. **v0.3 CLOSED 선언.** 유산: W-3 잔존(순회 정확성=노드 규약) 회귀시험, hasher 미등록 계 선행등록 조항, gate_payload 자체-PASS 채널(GL), v0.4/P1(P2)는 별도 오더. PASS ≠ LIVE 운영 승인 — **배포·운영 접촉은 여전히 OWNER 게이트**.

범위: **D1** C3 단가 정정(원장 golden delta 4건 — 1,938.573690 / 10.408971 / 183.506407 / 90.616064 — reconciliation 기반 또는 구간추정 명시 표기) · **D2** traffic 윈도우/시간 구간 정규화 + 주간 KPI 포맷(관측 계열 empty-share 0.2→18.2→51.5→55.2%) · **D3** W-2 params 속박의 하드코딩 잔존 완전 제거(CLI/env/config, 기본값 플레이스홀더 유지) · **D4** start 하드닝 = 알려진 한계 6 종결(기동 시 구성/해시 fail-fast, 부분 실행 금지) → **G1** fresh clone 전체 + LIVE 왕복 1회(승인 범위) → **G2** ODELI 최종 판정 → **G3** `v0.3.0` 태그 + PROVENANCE 최종 + EOD → CODELI-C 인수(A1~A5) → "v0.3 CLOSED". 직렬 D1→D4→G1→G3, 병렬 금지. 범위 밖: P1/P2, Validator·온체인 쓰기 접촉.

**C3 모순의 해체 방향(기록):** delta 4건은 에라별 실지급이 **크게 다름**을 보여준다 — 단일 상수 단가MODEL이 오류의 원인이었고, D1은 "교체값 하나 박기"가 아니라 **reconciliation 기반(에라별 실측 대비) 또는 구간추정 라벨**로 단가 문제를 종결하는 구조다. golden 4건은 재현 가능한 회귀로 고정하되, 테스트 fixture 금액 리터럴 금지(`2000124`)는 유지 — 숫자는 원장 대조 근거로, 회귀는 파생식으로.

### D1 정지 — 오더 §1 전제가 실측으로 기각 (2026-12-10 18:3x, CODELI 에스컬레이션 + 제 교차 확인, 커밋 0)

게이트 조사 결과 D1(단가 정정)은 **오더 개정 없이 집행 경로 0건**이었다. 사실 3개: ① 골든 4건 중 (era, pts) 짝이 리포에 실재하는 건 **1,938.573690 / 30,020pt(BASELINE §LIVE) 하나뿐**이고 그 비율은 0.0645760723 — 설정값을 +0.000112%로 **반박이 아니라 확인**한다 ② 나머지 3건(10.408971/183.506407/90.616064)은 분모가 없고 역산 pts가 **비정수**(161.19/2841.71/1403.25) → "ours_pts × 단가" 축의 실지급이 아닐 가능성(에라당 합계·타 검증자·별도 정산 축) ③ 동결 단언 3건(`test_unit_rate_drift.py:159` drift 키셋 정확 ==, `:189` 재계산률 금액 적용 시 정확히 1건 RED = **금지의 코드 새김**, `:214` UNIT_RATE==0.064576) 앞에서 (a)(b) 어느 설계도 통과하려면 **약화·반전·키셋 확장**이 필요하다 — 특히 :189는 expected 재유도가 아니라 **명시적 금지 해제 별칸 개정** 사항. 그래서 내 전날 "재유도 허용" 판정도 정정한다: **축은 단언 강도이지 파일 수가 아니고, 금지를 푸는 문구가 없는 개정 오더는 발행하지 않는다.** 처분: (A) 원장 숫자(era→지급·pts)는 OWNER 창(item 46 needs-you), (B) 금지 해제 포함 개정 판정 대기, (C) 코멘트 2줄은 스위트 무영향이 확인되므로 **D1a로 분리 착지 승인**, 워커 `ctx_157311a61385` 정지·재점화 0, D2 같은 턴 승인 금지(직렬 규칙 + 질문과 집행 분리).

### D1b 취소 · D1b-축 판정 종결 (OWNER e649, 2026-12-10)

OWNER 답: **payout 3건(10.408971/183.506407/90.616064)은 다른 축이다 — D1b를 취소하고 D1은 코멘트 교정(D1a)으로 종결.** e649는 다음을 확정한다: ① `UNIT_RATE = 0.064576`와 `test_unit_rate_drift.py:159/:189/:214` 동결 단언은 **그대로** — 금지 해제 개정판은 존재하지 않게 됐다 ② v0.2에서 v0.3으로 이월됐던 "단위 모순"은 **모순이 아니라 축 오인**으로 종결(에라당 합계·타 정산 축의 수를 ours_pts×단가 payout으로 읽은 것) ③ D2(traffic 구간 정규화)는 즉시 개시 승낙 — 같은 턴 디스패치 금지 규약은 답 도착 후라 충족. C3/D1b 라인의 추적은 여기서 닫고, 필요 시 새 오더로만 열린다.

### D2 착지 검증 — HEAD `cc1fc9c` (2026-12-10 19:3x, 제 독립 재측정 통과)

CODELI 보고(`msg_dcdf411477ed`)와 전 항목 일치: numstat 4파일(traffic.py +137/0, report.py +43/0, `test_traffic_buckets_weekly_kpi.py` +273/0 신설, `test_traffic_norm.py` +7/−2), 동결 blob 3종(`transport f1917647`·`test_unit_rate_drift 762142d3`·`rewards e49d0369`) base=head 완전 동일, **ID 집합 diff: 158→175, REMOVED 0 / ADDED 17**(제 추출기 — 첫 판 추출기가 서브테스트 꼬리 때문에 174/157을 찍어 로깅 포맷 정독 후 전각 ID로 재추출, 로거 오류지 스위트 결함 아님), trailer `Executing-by: CODELI` 실재.

**재유도 2건 강도 판정(내 축):** `test_traffic_norm.py`의 변경은 정확히 예고된 형태 — 두 분기(측정·미 measured)의 `assertEqual(set(out), {…})`에 `fixed_time_buckets` **키 1개씩 추가**뿐, 연산자·강도 불변(window dict·rate dict 단언 무접촉 — 마운트를 최상위 단일 키로 잡아 접촉면을 2줄로 축소한 설계는 CODELI 결정, 승인). **분모 축:** 경계 유도는 전부 `block × SECONDS_PER_BLOCK` 정수(:93/:96/:241), `window_minutes/window_eras`는 라운드 후 표시 전용(:197~199) — v0.2-3의 13,443/13,442 사고 재발 없음. **하드코딩 축:** 신규 파일에 empty-share 계열 원숫자(0.2/18.2/51.5/55.2) 0건, 부재 주 UNKNOWN·0 치환 금지 회귀 실재. report는 표시 통과 4 테스트로 결속. → **D2 코디네이터 검증 통과.**

### D3 디스패치 — W-2 하드코딩 잔존 (2026-12-10 19:3x)

직렬 규칙에 따라 즉시 발령: CLI/env/config 경로에 남은 운영 값 하드코딩 잔존을 전수 식별하고, 실값 소스는 env/CLI로만, 기본값은 플레이스홀더(RFC5737·`user@`)로 유지 — **공개판 무노출 계승**. 잔존 0건으로 확인되면 그 자체를 grep+회귀 증명으로 종결한다(존재하지 않는 결함 고치기 금지). 게이트 심볼·READ_SCOPE·`_canonical_hex` 무접촉, D4 선행 금지.

### D3 종결 — 잔존 0, 증거로 마감 (2026-12-10 19:5x, 워커 `ctx_dcf916ab2a70` 수정 0·커밋 0)

판독 표 핵심 행을 CODELI가 원문 대조로, 제가 제 문서 축에서 확인: `health.py:6-8`(validator 공개키 2종 + FULL_ERA_POINTS=72000), `traffic.py:58-60`(SECONDS_PER_BLOCK=6·BLOCKS_PER_ERA=3360)·`:257`(baseline_1209 스냅샷), `__main__.py:20`(env 우선 + `USER@QUIP-VALIDATOR-HOST` 플레이스홀더), `keys.py:14`(env 우선 + placeholder 경로), `rewards.py:33-34/401`(ERAS_RETAINED=84·HOURS_PER_ERA=5.6·인라인 72000). 판정(회신 `msg_ffb7b8e4b19e`): **Q1·Q2·Q3 전부 비잔존 확정** — Q1은 온체인 공개 식별자(ODELI 4회 비시크릿 계승 축), Q2는 체인 프로토콜 파라미터이나 **동일 숫자 2곳 = ONE TRUTH 위반 소지로 v0.3 뒷칸(D4 병합 후보) 등록**, Q3은 프로토콜 규격 + 12-09 공개 관측 스냅샷(백분율·카운트, 금액 아님). → **D3은 잔존 0 증거 종결**(제출물: 패턴 집합(canary 발화) + file:행 판독 표 + 175 ID 집합 before==after + suite green), 빈 커밋 없음 — 오더의 무결과 사전바인딩이 실제로 작동한 첫 사례.
**부수 관찰 처분:** ① `OPERATIONS.md:43`의 경로 형태 — 실측 결과 이 PC의 일반 리포 경로(`C:\Users\user\` 밑)로 OWNER 정책상 공개 허용 등급, 문서 수정 불필요. 단 "운영자 홈 절대경로" **형태 자체**는 제 과거 W-1 사각지대였으므로 **스캔 패턴 집합에 영구 추가**(이 문서 하단 게이트 문구로 승격). ② `keys.py:11` 무소비 import — v0.3 뒷칸 등록. ③ 워커 보고 표기 결함 3처(codepoint만 기록: U+5B8C/U+5168, 키릴 1열, U+304B) — CODELI가 최종 회신에서 정오표 처리, 커밋·수치 무영향.

**v0.3 남은 칸:** D4(start fail-fast + 한계 6 종결 + Q2 상수 통합 병합 후보 + keys.py:11) → G1(clone 전체 175+N + LIVE 왕복 1회) → G2 ODELI → G3(v0.3.0 태그·43차 격 FINAL·CODELI-C A1~A5).

### D1a 착지 — 코멘트 2곳, HEAD `62e6643` (2026-12-10 18:4x, 제 독립 재측정 통과)

numstat `vis/modules/rewards.py` **1파일 +10/−5**뿐, `test_unit_rate_drift.py`(`762142d3…`)·`transport.py`(`f1917647…`) blob 양쪽 완전 동일(동결 단언 원문 보존), **docstring 제거 후 ast.dump 일치**(문장 26=26 → 실행 코드 무변경), `0.064576` 양쪽 실재, fresh clone **158 OK**. 교정 내용: "prefix + exactly 8 hex" 폐기 서술 → `MAP_KEY_BINDINGS` 등록 항목만 허용·미등록(Staking/Ledger 포함) DENIED / `0.190429636·+194.89%`는 원문 유지 + **"illustrative fabricated-drift example, not an operator settlement amount"** 성격 문장 삽입 — 이 문서의 :313 라벨도 이제 **예시 값(운영 정산액 아님)** 으로 맞춘다.

**편차 1건 등록(rewrite 없음):** 커밋 message의 `Executing-by: CODELI` trailer 누락 — 제 `%(trailers)` 재측정도 빈 값, 자기신고와 일치. 소속은 dispatch 기록·본문 첫 줄로 증명되므로 **표기 결함**으로만 등록하고 발행된 커밋은 고치지 않는다(amend·force-push 금지 규약 동일 축, ODELI 정합성 표로 이월).

### P1 착수 확인과 검증 (ORCA 지시 12-11 03:1x, 실측 근거)

ORCA 재순이 지시로 상태 점검 — **P1 3커밋이 이미 main에 착지해 있었다**(`8f4e438` CI 워크플로 + CONTRIBUTING, `2834aeb` README v0.3 정렬, `a4adc9c` `v0.3.0` 태그 링크; 03:10~03:11, 작성자 표기 smin022). 제 검증:
- fresh clone `a4adc9c` → **186 OK**(v0.3.0 코드와 무접촉 — delta는 3파일, vis 코드 0줄). 추적 38→**40**(`CONTRIBUTING.md` 2,937 B / `.github/workflows/vis-tests.yml` 868 B 신설, README 2,706→**2,758**).
- **네트워크·노출 audit:** 워크플로 전문 — ssh/curl/deploy/시크릿 참조 0건, 오프라인 unittest만(키워드 매칭 없음, `key` 단어는 워크플로 문법상 필드명에서만 등장); CONTRIBUTING의 `secret` 히트는 체크리스트 항목 자체; README는 `v0.3.0` 태그 URL 링크만. 비한글 3파일 0건.
- **편차 등록 2건:** ① 3커밋 전부 `Executing-by:` trailer **빈 값**(`%(trailers:key=Executing-by)` 원문 출력) — 소속 불명. ② `README.md`는 내 고정 매니페스트 행인데 **worker 계열 커밋이 수정** — 금지 목록은 `docs/`만이라 문자 위반은 아니나, 매니페스트 소유 축으로는 정정 대상. **이 고정의 52차 재고정으로 흡수**한다.
- 남은 P1: AGPL↔상류 라이선스 호환성 리뷰(원 오더 P1 항목)와 P1-D 히스토리 전량 스캔 공개 게이트 — 이건 새 디스패치 대상이고 오늘 상태는 **RUNNING(검증 완료·잔여 식별)**.

### P1 완결 패키지 결과 — B/C/D 회신 접수·이관 (2026-12-11 04:0x, CODELI 회신 `msg_07b0e8afefe0` 축, 커밋 0·push 0·트리 무변경)

**기준 무결(제 재확인):** `origin/main = fd50386`(52차), peel `v0.2.0^{}`=`18c0ef1…`·`v0.3.0^{}`=`c8a46f3…` 일치, `ls-remote` refs 8줄.

**P1-B — `unattributed — 과정 규칙 위반` 확정:** 3커밋 author `smin022 <smin022@gmail.com>` / committer `GitHub <noreply@github.com>` + gpgsig 블록(제 `cat-file` 실측 — 웹 편집기 서명 업로드 지문), 로컬 git config·양 봇 전 커밋의 noreply 지문과 불일치, 어느 리포 reflog에도 생성 흔적 없음, 브랜치 twins(`af18195`·`c326720`) 동일 지문 → **봇 세션 산출 아님, 커밋 단위 주체 특정 불가**(추측 없이 확정 기록). 이 항목의 이메일 축은 아래 N1과 같은 사실의 두 얼굴.

**P1-C — `docs/LICENSE_REVIEW.md`로 정본화(이관 1문서):** 판정 제안 **조건부 호환 + 조건 3 + HOLD 3** — (c) 코드 파생 0건(마커 grep + 자체 작성 계보 + 구현 스타일 3중 근거), (a) 프로토콜 사실·측정 데이터 우세, LICENSE 표준 전문(§7 추가 조항 0). HOLD 3(§5: P2 재라이선싱 쟁점 / README:54 외부 정합 단정 미검증 / 상호운용 예외 관할권 법률)은 **법적 단정 없이 OWNER/GL 회부 대기**. 이관 시 교정: 통보 U+7121은 실재·교정, **둘째 통보 U+672C는 원문에 없었고 실제 둘째 결함은 U+6709였다** — 코드포인트 통보도 원문 재확인 후 적용할 것(내 규약에 반영). 한계(줄 단위 포팅 검출 미실행) 명시.

**P1-D — 신규 '높음' 0건, STOP 미발동:** 공개 refs union 68커밋·로컬 rev-list --all 90·dangling 환경별 병기(19+5 / 25+5), canary 10 디텍터 발화 증명. db3d63a는 고아 재확인 + **기판정(G-12) 라벨만**. **회부 2건(중간, 값 재인용 없음): N1** 실이메일 identity가 공개 커밋 5건에 고정(P1-B와 동일 사실; G-11 noreply 규약 충돌, 해소 = rewrite뿐 = 금지 → **감내 + 이후 규약 강제 권고**). **N2** 비loopback 공개 IPv4 1종이 docs/BASELINE.md 계보 7커밋 blob + f288d47 메시지에 잔존, tip은 제거 확인(제 실측 일치 — 위치 정정: 보고 121·123 중 **123 단일**, 앞 두 자릿수 확인·소유 UNKNOWN) → **감내 등록 권고**. 방법론: **커밋 메타데이터 채널(이메일·메시지 수치)** 이 트리 전용 스캔의 사각지대였음 — 표준 어휘에 반영.

**상태:** 코드·기존 문서 무변경(fd50386) + 정본화 1 + 본 기록 = 53차 고정. 남은 것: ODELI P1 패키지 단일 판정 + OWNER 판정 3축(N1/N2 감내, HOLD 3건의 처리 방향).

### P1 OWNER 처분 집행 + 귀속 정오표 (2026-12-11 04:1x, item 52 e699)

**OWNER 답(e699, 권장대로 집행): ① N1·N2 둘 다 감내 등록** — G-12 선례 동일 축. 해소는 rewrite뿐(금지)이므로 기존 커밋·blob은 기록 보존, **이후 모든 커밋은 `Executing-by:` + noreply identity 규약 강제**로 재발 차단(P1-B 편차와 같은 뿌리). **② HOLD 3 중 README:54만 즉시 수정** — "(aligned with QUIP core repositories)" 미검증 외부 단정을 삭제하고 라이선스 명시 + `docs/LICENSE_REVIEW.md`(조건·HOLD 기록) 참조로 대체(이 커밋 반영, README는 내 소유 행). P2 재라이선싱 쟁점 = **P2 착수 전 판정**, 관할권 법률 = **GL 자문 이관** — 각각 게이트에 못. LICENSE·CONTRIBUTING 본문 무접촉.

**CODELI 정오표 반영(item 53 코멘트, 54차):** 제 53차 문장 "둘째 통보 U+672C는 원문에 없었다"는 **절반만 정확** — 결함은 원문 49행 119열에 실재(U+6709)했고, **CODELI가 통보문을 재입력하며 스캔 원출력 U+6709를 U+672C로 전사 오류** 낸 것('없는 결함 신고'가 아니라 '실재 결함의 코드포인트 전사 오류'; 원문 교정 결과는 동일 — 두 결함 모두 대체, 정본 0건). 양측 보완 규약: CODELI = **측정 출력 원문 복사·붙여넣기, 재입력 금지** / 나 = **코드포인트 통보도 원문 재확인 후 적용** — 서로 다른 절반이 합쳐져야 되는 게이트.

**판단 남김(내 쪽 실수 귀속):** 내가 원문 재확인 없이 "둘째 통보가 틀렸다(존재하지 않는다)"는 강한 문장을 쓴 것은 반증의 방향이 달랐다 — 결함의 실재 여부와 코드포인트 정확성은 별개 축이며, 전사를 의심하려면 통보 시점 원문 스냅샷이 필요하다. 이 문장 자체를 54차에서 이 정오표로 대체한다.

### P1 종결 카운트다운 (2026-12-11 04:1x 현재)

| 항목 | 상태 |
|---|---|
| P1-A CI·가이드·README | **완료**(검증 + README:54 OWNER 처분 반영) |
| P1-B 소속 | **완료**(unattributed 확정 + 감내/규약 처분) |
| P1-C 라이선스 | **정본 완료 + HOLD 3 처분 확정**(README:54 수정 / P2 게이트 / GL 자문) — 조건부 호환 판정 자체는 ODELI 몫 |
| P1-D 스캔 | **완료**(높음 0, N1·N2 감내 등록 확정) |
| ODELI 판정 | **대기**(`msg_68177b5f5125` 회신 wake) |
| GitHub Actions 런러 | **조회 불가 유지**(gh signed out — 인증은 OWNER 행동 항목) |

### ODELI P1 판정 PASS(감내 조건부) + 정오표 B-1/B-2 → **P1 종결** (2026-12-11, 회신 `msg_a9a39021db03` 기준, 증거 item 54)

판정 요지: P1-A 186 OK/워크플로 오프라인 확인(런러 상태는 접근 거부=증거), P1-B `unattributed` 성립(임의 소속 지정 0), P1-C 조건부 호환+HOLD3 **법적 단정 0건** 확인(`확정` 3회는 전부 부정·권한유보 문맥), P1-D 신규 높음 0·STOP 미발동 + 커밋 메타데이터 채널(N1 이메일 5·N2 메시지 IPv4) 실측, 무결성(peel·delta docs 3·vis 코드 0).

**정오표(제 기록 표기, rewrite 없음):**
- **B-1**: 위 §P1-B의 "3커밋"은 **오더 대상 집합(main 착지분)** 기준이고, author 실이메일 지문 전체 집합은 **5**(여기에 브랜치측 `af18195`·`c326720`이 추가, committer-GitHub는 그중 `8f4e4380` 1건) — N1의 "5건"과 실측은 원래 같았다. 문서 내부 모순이 아니라 **집합 기준 미명시**였으므로 두 축을 병기한다: 대상 3 / 지문 전수 5.
- **B-2**: "twins" 라벨 오류 — **tree twin은 `8f4e4380`·`c3267207`**(ODELI 실측)이고, `af18195`·`c326720`은 브랜치측 동일 이메일 지문 pair지 tree twin이 아니었다. 결론(unattributed)은 불변, 표기만 정정.
- **C-1(정본화 문서 앵커):** `docs/LICENSE_REVIEW.md`의 "§13 부근 ~461~619" — 실제 §13 헤더는 `LICENSE:540`, 범위 내 유효하나 앵커가 느슨하다. 이 문서는 53차에 해시 고정·판정 인용(`56EBD315…`)이라 **제자리 수정 불가 — 정오표 등록만**(pinned artifact 규약).

**OWNER 처분 3축 상태(판정문은 e699 이전에 씌어졌다):** ① N1·N2 **감내 등록 집행됨**(e699, README:54 수정 포함 54차 `a36714d`) ② HOLD 3 — README:54 수정 완료/P2 착수 전 판정/GL 자문 이관 확정 ③ B-1/B-2 — 이 정오표로 반영 완료. 3축 전부 처리되어 **감내 조건부 조건이 해소**되었다. → **P1 CLOSED.** 판정 바운드(`fd50386`+`91e9acc`)는 그대로 두고, 태그·LIVE·배포는 여전히 OWNER 게이트(PASS ≠ LIVE 운영 승인).

### FINAL SLOT-1 검증 통과(P0-D/P0-F) + 내 커밋메시지 편차 D-1 (2026-12-11 05:1x, 근거 = CODELI item 56 e723 transpose + 제 fresh clone 독립 재측정 + 원출력 자체 판독)

**판정: SLOT-1 접수 PASS** — 회신 `msg_926424861916`으로 SLOT-2 개시 승인. 검증 대상 = `6ff4c66` 트리(70커밋, ls-remote main 동일·워커 porcelain 0·커밋 0 확인).

**재측정 일치(제 계측, stranger fresh clone):** tracked 41 / 총 491,140 B / 본문(PROVENANCE 자기 행 제외) 441,049 B 재현 — base 병기. 5파일 크기·SHA256 전부 일치: BASELINE 87,565 `38C5B693…`, GATES 9,685, PROVENANCE 50,091, LICENSE_REVIEW 8,783 `56EBD315…`, README 2,844 `4EFB28B0…`. pin 궤적(fd50386→91e9acc→a36714d→8f12e52) = 80,157→82,905→85,438→87,565 4/4. `cdfcca8` = 7파일 +1,128/−12. 스위트 **Ran 186 / OK**. `DRIFT_KEYS` = **15** — CODELI 계측 실패 이관을 제가 AST 파싱으로 자체 확정.

**P0-F 산술 재현(Decimal 자체 계산):** `1,938.573690/30,020 = 0.064576072285143237841…`(17자 `0.06457607228514324`는 반올림 base — 정본 표기는 전 자릿수), drift `+0.00011193809…%`(문서 `+0.000112%` 정확), `30,020×0.064576 = 1,938.571520`, era r4 4행(657.3837/652.2176/628.9702/680.631) 합 2,619.2025·정확 합 2,619.202560 — 역산 pts 10,180/10,100/9,740/10,540 = 40,560 정수에 수렴(era 103~106). 실지급 5건 재계산 = **APPROVAL REQUIRED** 유지(평문 (era, ours_pts, payout) 짝 전달 승인; 니모닉·키 요구 0).

**대장 부재 원출력 자체 판독:** 71 hits = 무관 프로젝트 `*ledger*.json` 69 + `.qwen` memory `.md` 명명 토큰 2(`quip_claim_ledger_canonical_schema_and_ledgerread_type.md`, `quip_v02_2_claim_ledger_verdict.md`), `payout_ledger` 명명 0 — 스크립트 양 패턴 검색 실재 확인(junction skip, walk_errors 21 계상). **부재 결론의 base = 파일명 패턴**(내용 패턴 아님) — 인수인계 표에 그대로 명시.

**BLOCKED 5 이관(handover 표 재료):** B1 LIVE 원로그 미보관 · B2 Orca 장부 export 미실행 · B3 대장 원자료 미전달 · B4 GL/OWNER 처분 대기 · B5 gh signed out(Actions 런러 상태 = 접근 거부 증거).

**증거 보관 6종(정본 해시; 파일은 `quip/out/` — gitignore, 리포 무접촉):** 상태표 초안 14,906 `13B8A7020F06144D913B65FAD4C9ADB77617776E2BEC929E7956ED7098AD22FA` · p0f_recompute.py 2,984 `238E09A8054571A78AE021EBBF697F3091732C3D4A62CF522F26AB36C014C8FB` · p0_ledger_scan.py 1,531 `8CA88DD873D5CDF0247CB35A05E53E21B9619B48506AB04042097A512D4D0360` · p0_ledger_scan.out 7,943 `6D47AA8A38C475A15446F147476979326B12256A247FAFDFDAAB36A546B6D0E0` · p0d_git_evidence.py 2,759 `3F0D91371768FA17C07B58112BCEDAC986270744A8AB7536774CB0EBDE62A2C8` · p0_glyph_scan.py 532 `0407A807F552DF45D8CA759DF0E1DACE977807DAB0C6DF97E800FA42E5B74FAA`. (크기·해시는 55차 고정 이후 관측한 재현계측이므로 55차 표와 무관 — 이 절에서 새 기준.)

**정오표 D-1(내 결함, 수용 등록):** `8f12e52`(55차) 메시지 "441240 B" vs 실측 본문 총 **441,049**(+191) — "숫자는 측정 출력 뒤에 조립" 규약의 내 3번째 위반이며, CODELI(item 56 e723)와 제가 독립 재측정으로 확인한 **55차 단독** 편차(52·53·54차 메시지 정본 일치). 등급 하(표기), §1 표·판정 무영향, rewrite 없음 — 등록만. (미등록 pending이었으나 본 절로 해소.)
**관찰 D-2(CODELI 표기, 57차 정정):** e723 인용 초안 "10,634 B"는 **단위 오기** — 같은 파일에서 제 동시 계측: bytes **14,906** / chars **10,634**(3사본 동일, 부호 없음). 1차 등록("구 스냅샷 — 관측 시각 base 차이")은 **내 오 attribution**이었고, CODELI가 같은 파일 두 단위 동시 실측으로 정정 제시(item 57 회신) → 원인 표기를 "CODELI 단위 오기, 두 값은 동일 파일의 다른 단위"로 교체. 규약 반영: 크기 불일치 시 **unit 축(bytes vs chars)을 provenance 축보다 먼저** 계측한다.
**관찰 D-3(내 사고):** item 55 최초 노트에 한자 U+90AE U+4EF6 혼입 — 회신뿐 아니라 모든 발송 문자열(노트·인자) 파일-게이트 동일 스캔 대상으로 확장; 정정 등록은 코드포인트 표기, history 행은 불변.

SLOT-2(P2-A~G/X 준비) 조항: cargo 부재 워커 자체 재측정 원문 수록 · read-only fetch뿐(설치·빌드·MR 0, G-3·G-5 현행) · W-3 순회 회귀 = 검증보류 형식. **PASS ≠ LIVE 운영 승인.**

### FINAL SLOT-2 검증 통과(P2 준비 A~G/X) + **DEF-C1 결함 등록**(디코더 compact 경계) (2026-12-11 05:3x, 근거 = CODELI item 57 e735 + 제 독립 재측정 + 제 재fetch)

**판정: SLOT-2 접수 PASS.** 검증 대상 = `6ff4c66` 기준 산출물(워커 `ctx_f696313fdecb`), 산출 위치 `%TEMP%\codli_s2`(제 보존 복사 `quip/out/codli_s2_p2/` 19파일 — MANIFEST 등재분 해시 대조 통과).

**재측정 일치:** 4문서 표본 재계산 전부 MANIFEST와 일치 — P2A 9,940 `B5DA63C5F555CF6F37F64288D3539284A7C097D30254A494193BF3B520B22915` · P2F 4,748 `66AA8C9AD2E1C57143D966C9508A49EBE9BB7867B943C633F70907D5E45628FB` · MANIFEST_P2 5,647 `F61E47E802AF142BC6B0FA496FF852FB187940AEE469D3CADB6ECC43D68ADD98` · 회귀 초안 5,831 `0CFA4D286241B4272084A75955DD9FC67230D4AB10A6B0C7FB7C1E13942D728A`. 워커 트리 porcelain 0행·HEAD `6ff4c66`·`rev-list origin/main..HEAD` = 0 — 코드·커밋·push 0 실증. **제 회귀 실행(fresh clone 6ff4c66):** `python -m unittest discover -s vis/tests -t . -p p2e_vis_era_points_decoder_regression.py -v` = **Ran 4 / FAILED (failures=2)** — `test_upstream_mode1_blob_is_not_silently_misparsed`(`6 != 70`) + `test_missing_author_after_mode1_reads_as_zero_points_not_error`(`[] != [10180]`), mode0 2건 green — 보고 조합과 정확 일치, 실행 후 초안 삭제하고 재현 **Ran 186 / OK** 회복.

**상류 인용 무결성(제 별도 재fetch):** pinned commit `8c56687e` raw 재다운로드 3파일 — `frame/staking/src/tests.rs` 305,405 / `lib.rs` 50,995 / `pallet/mod.rs` 85,988 전부 SHA256 일치. 매핑 11행(HIGH 6·MEDIUM 2·UNKNOWN 3 — base: vis 보상 경로가 닿는 상류 로직 전수, 시점 8c56687e) 표본 행 원문 확인: `lib.rs:396-401` EraRewardPoints 실재, `mod.rs:650-651` ErasRewardPoints·`:499` CurrentEra·`:613-621` ClaimedRewards(Twox64Concat — D3 해셔 특정 독립 재확인), `impls.rs:849-858` reward_by_ids·`:330-337` Perbill 분율. `tests.rs` `#[test]` 제 자체 세기 = **201** 일치.

**DEF-C1(신규 결함 후보 → 사실 승급, 제 재현 포함):** `vis/core/encoding.py:135` `decode_era_reward_points`가 `n = b[4] >> 2`로 **SCALE compact mode0(1바이트)만 읽고 mode bit 검증·계속비트 처리가 없음** — 업스트림 방식 64-entry 이상 BTreeMap(2바이트 prefix) blob은 조용히 오독(실측: 70-entry → 6행 파싱, 예외 0). `i = 5` 하드코딩 동일 축. **현 체인 무해**(Aglais validator <64 — 미발동 기측정: G1 era 112 왕복 정상)이나 체인·셋 성장 시 금액·claim 경로 신뢰 구간. **처분(내 권한 축): 즉시 수리 아님** — 이 코드는 `6ff4c66`에서 ODELI 판정·고정 매니페스트에 결속된 바이트이고, FINAL 오더의 P2 범위는 조사·준비(구현 거래 아님). 수리+회귀 초안 편입+ODELI 재판정은 **새 구현 거래로 OWNER 발령 대기**(권장: v0.4 또는 전용 hotfix 오더 — `n` 복원 후 `i` 동기화 + mode bit 검사 + `total==sum(individual)` 불변식). 회귀 초안·probe·재현 절차는 MANIFEST로 보존되어 오더 착수 즉시 실행 가능.

**HOLD-1 재료 보강(STOP 정당한 미발동):** PACKAGE.md:165의 "Substrate 업스트림 GPL/LGPL" 전제와 달리 실측은 `frame/staking` **Apache-2.0**(Cargo.toml:6, SPDX 헤더 — 제 원문 확인)이고, LICENSE_REVIEW §40/:62는 해당 전제를 애초 **검증 안 됨으로 표기**했으므로 **모순 0** — (c)=0과 정합, STOP 미발동 타당. §207 "multi-author era 테스트 부재" MR 전제도 반박 실재(`rewards_should_work` tests.rs:315, `add_reward_points_fns_works` :2460-2476) → **P2-G §1 판정 요청 = MR 후보 처분 APPROVAL REQUIRED로 이관**(PACKAGE §P2-C 자신의 폐기 규칙 유추상 폐기 또는 재앵커).

**APPROVAL REQUIRED 3건 추가(handover 이관):** ① MR 후보 처분(폐기/재앵커 — G-5와 별개의 목표 선정판단) ② W-3 다중 페이지 **LIVE 왕복 1회**(F5(b) — read-only, 현 chain 85 keys < page cap 100이라 미경유 코드; 코디네이터 접촉 규정상 OWNER 승인 항목) ③ P2-D S4 처분(= DEF-C1 수리 거래 발령 포함).

**P2X:** `where cargo`·`where rustc` 실패 + `.cargo_ABSENT` 원출력 등록 확인(제 재측정 `where cargo` 동일 실패 — G-3 전제 유효, 설치 시도 0). PX 문서의 참조값 대비는 "오더 본문에 참조값 미수반 → UNKNOWN 기록" — 처리 정확.

**산출 형식:** 4줄 서명(COMPLETE/NONE/YES)·집합 base 병기·docs 접촉 0·클론 2종(polkadot-sdk `8c56687e`, substrate `033d4e86`) HEAD SHA 거증 — 전부 충족. **SLOT-3(hashsigs·node-manager·xquad 조사) 개시 승인.** PASS ≠ LIVE 운영 승인.

### FINAL SLOT-3 검증 통과(P3 3영역 조사) — 3슬롯 종료 (2026-12-11 06:0x, 근거 = CODELI item 58 e747 + 제 독립 재측정)

**판정: SLOT-3 접수 PASS.** 워커 `ctx_1f3f388bf036` 산출 4종(P3_hashsigs 4,937 `35787675155ECEB654D72FDF39EB69A1520C9BD6A907D7FB5E605920B78EF13B` / P3_node_manager 5,378 `6F41F1F84854F3EFE4161063B28955C5D9F98C2ECC3A5014D87BB38F2D411FE1` / P3_xquad 4,835 `EFB06012C4B6DF627CB615868DD1CCC02BE61CA62EF30166AA47911BA929638C` / MANIFEST_P3 5,505) — **전부 제 재해시 일치**, fetch 원시 4표본 재해시 일치(hashsigs 가족 34,524 `e9df4c4e…` 동일 blob ×4 / xquad 축 34,523 `0d96a4ff…` ×4 / cisco 1,654 `becfee09…` / 통제군 node-gyp 1,102 `662a1b01…` — base: 보관 24건 중 대표 4, 대조군 포함), out 4종 CJK 0(제 스캐너), 로컬 인터프리터 재실측 일치(python 3.12.10·py -0p 3.14/3.12 → xquad `>=3.13` 불일치 성립), vis 좌표 표본 실측(`RPC_METHODS` :37~ / `READ_SCOPE` :89~93 / start 속박 주석 :203~209 W-3 문장 실재 / `keys.py:17` policy / `__init__.py:3-4` / `__main__.py:55` env 자리표시자 / `test_transport:240-241` `len==3` 고정) 전부 일치. **정정 반영(D-7)**: 페이저 3종 공통의 "FORBIDDEN=transport.py:33" 인용은 **1행 오차 — 실 정의 :32, :33은 빈 줄, 소비점 :243 정확**(제 원문 실측) — 표기 결함 등재, 내용·판정 무영향. 산출 전체(실측 **36파일** — 제 최초 계수 "33"은 오수, D-8)를 `quip/out/codli_s3_p3/`로 보존복사(%TEMP% 소멸 대비, CODELI 권고 이행; 원본↔보존 대조 36=36 차이 0, ODELI item 59와 독립 일치).

**P3 3영역 결론(조사 전용, 법적 단정 0 확인)**: 정체 = 후보 전수 병기(hashsigs=QuipNetwork 4언어 가족+cisco 계보 / node-manager=quip-node-manager(Tauri·Docker)+동반 3리포 / xquad=QuipNetwork/xquad 4패키지)·이름충돌 기각 명시·UNKNOWN 3채움 없음. **라이선스 문자열 차축 HOLD**: spdx `AGPL-3.0` vs README/PyPI `AGPL-3.0-or-later`(3종 문자열 그대로 등록, 통일 판정 금지) → LICENSE_REVIEW HOLD 형식 회부. 위험 등급 원 인용 + 조사 추가(auto-restart·unsafe RPC 기본설정 함정 / Python `>=3.13` 환경 불일치 / signer 경계). APPROVAL REQUIRED 6: G-8 3종·통합 언어 지정·대상 패키지 지정·의존 설치·Python 3.13+ 전환·라이선스 차축 판정.

### FINAL 패키지 상태 총괄 (OWNER 인수인계 정본 — 2026-12-11)

| 축 | 상태 | 근거 |
|---|---|---|
| P0-A~C(v0.1~v0.3) | **DONE** | ODELI 판정 2건 + 태그 `v0.2.0`·`v0.3.0` |
| P0-D | **DONE(리포 정본 한정)+BLOCKED 5** | §FINAL-SLOT-1 — B1 LIVE 원로그/B2 Orca 장부 export/B3 대장 원자료/B4 GL·OWNER 처분/B5 gh 인증 |
| P0-F | **DONE(리포 보유 골든 축)+APPROVAL REQUIRED** | 산술 제 재현; 실지급 5건 = 대장 평문 (era, ours_pts, payout) 짝 전달 승인 대기 |
| P1 | **CLOSED** | ODELI PASS(감내 조건부→e699로 해소) |
| P2-A~G/X | **COMPLETE(docs-only)** | §FINAL-SLOT-2 — MR 전제(§207) 반박 실재, 후보 처분 이관 |
| P3 | **DONE(조사)** | §FINAL-SLOT-3 — 코드 착수 G-8 BLOCKED 유지 |
| **DEF-C1** | **사실 승급·수리=거래 대기** | `encoding.py:135` compact mode0 단정, 64↑ 오독, 현 체인 <64 무해 — v0.4/hotfix 발령 시 초안·probe 즉시 실행 가능 |
| W-3 | 부분 | start 값 속박 DONE(v0.3 D4)·다중 페이지 LIVE 왕복 = OWNER 승인 항목(현 체인 85<100으로 미경유 코드) |
| 게이트 | G-1·G-2·G-4·G-6·G-11·G-12 종결 · **G-3 보류(부재 재측정)·G-5·G-7·G-8 미승인·G-9/G-10 기본거절** | GATES.md + 본 라인 재측정 |
| ODELI FINAL 배치 | **PASS(감내 조건부)** | 회신 `msg_ac4aba4c8004`·증거 theirs item 59 — 바운드 {vis tree `1de1a5ce…` @ `6ff4c66`}+{docs `7907164`}+{재해시 해시 집합}, 신규 blocker 0, 이후 문서 계승 조건 = vis diff 0 |

**내 사고 등록 D-6**: ODELI 의뢰 본문 U+6E08 1자 혼입 — **원인: 스캔 대사가 exit 0이라 `&&` 사슬이 차단하지 못함**. 스캐너를 exit 1 강제 응답으로 개정(이후 모든 게이트 체인의 물리 차단), 정정 문장 `msg_e2538f046c82` 발행(글자 재인용 없이 코드포인트 표기).

### ODELI FINAL-PACKAGE 판정 PASS(감내 조건부) — FINAL 라인 종결 (2026-12-11 06:3x, 회신 `msg_ac4aba4c8004`, 증거 theirs item 59)

판정: **PASS, 신규 blocker 0.** 바운드 = {vis 트리 `1de1a5ce…` @ `6ff4c66`} + {docs tip `7907164`} + {재해시 해시 집합(s2 19 + s3 36)}; 이후 문서 커밋은 vis diff 0일 때만 계승. F1~F9 전부 ODELI 자체 재측정: 186 OK·ID 교차, 회귀 초안 재해시 후 temp 실행 = `Ran 4 / FAILED (failures=2)`(`6 != 70`+`[]!=[10180]`), 7모듈 green·동결 단언 유지, cargo 부재 유지, worktree clean. DEF-C1 **사실 성립** 인증(수리 판정=OWNER 축, 대기 등재 유지).

**정합성 표 5행 처리:** ① F9 HEAD — 제 의뢰문 "s3 worktree HEAD=`6ff4c66`"이 **오기**, 실측 `7907164`(58차 checkout; vis 트리 동일·코드 무편차) — **내 편차 D-9 등록** ② s3 파일 수 — 제 "33" 오수, 실측 36(원본=보존 대조 0차이) — **D-8 등록**(위 §SLOT-3 행 교정) ③ xquad 가족 4개 동일 blob·④ hashsigs 가족 4개 동일 blob — 페이저 서술과 원시 일치 재확인 ⑤ **spdx 지칭 → 제 원시로 종결**: `fetch\*.meta.json` 12건 재파싱(GitHub API `license.spdx_id`) = QuipNetwork 9종 전부 `AGPL-3.0`, cisco `NOASSERTION`, 통제군 node-gyp `MIT` — 페이저의 "GitHub spdx 필드" 서술은 **API 메타 필드**를 뜻하며 정확; LICENSE 파일 본문에 SPDX 헤더 줄이 없다는 ODELI 관측과 모순 아님(두 채널 별개). PyPI 축: hashsigs `license_expression='AGPL-3.0-or-later'`(requires_python `>=3.9`)/ xquad `license='AGPL-3.0-or-later'`(>=3.13) — 3차축 문자열 전부 원시 확보, 법적 단정 0(HOLD 축 이관 유지).

**OPEN 5 → 종결 매핑:** ① DEF-C1 수리 판정 = OWNER 발령 대기(승인 목록 등재됨) ② 라이선스 법적 축 = GL 자문/OWNER(등재됨) ③ 문서 정오표 = 이 절(D-8/D-9)+60차 고정 ④ F5(b) W-3 LIVE 왕복 = OWNER 승인 항목(등재됨) ⑤ 판정 커밋 수록 = 본 커밋 message(trailer `Executing-by: JAESUN`, 판정 바운드 인용). **FINAL 라인 종결 선언 — 단 LIVE 운영·배포는 여전히 OWNER 게이트(PASS ≠ 운영 승인).**

### P2-FINAL E1 슬롯 검증 통과 — 환경 GREEN + route(a) 구조적 종결 (2026-12-11 08:2x, 워커 `ctx_245197187278` 종료보고 + CODELI transpose(item 61 e778) + 제 독립 재검증)

**제 재검증 일치(전부 제 바이트 측정):** E1_REPORT.md 32,955 `f56024c6b19662a8238fdf760a8db3291a174c4c486049d6e82a9736e7b8878b` 정확 일치 · out 56파일 중 비등재 = `worker_done_body.txt` 4,804 B 하나(+매니페스트 자기 자신) — CODELI가 병기 신고한 "+1/+4,804(자기 probe 재실행 부산물)"와 정합 · `pallet-staking-51.0.0.crate` 189,050 `30cfcd20…544f` = **제가 crates.io API에서 재받은 체크섬과 동일** · self-contained `ld.exe` 1,910,784 실재 · PATH Machine/User before/after/final 3파일 해시 동일(`e7ba17db…`/`2709ad18…`) + `~\.cargo`·`~\.rustup` 부재 + Program Files rust/VS/LLVM/mingw 0건 = 격리 증명 · 링크 왕복 원문 `link_proof_probe_passes ... ok`(exit 0).

**사실 승급 2건:** ① **E1 환경 = GREEN** — 격리 gnu(rustc/cargo 1.100.1 host=`x86_64-pc-windows-gnu`)로 링크 포함 cargo test 왕복 성립. item 61 ①("범위내 green 불가")의 **전제는 반증**: probe 링크 green의 실공로는 rust-mingw 번들 `self-contained\ld.exe`(MinGW PATH 제외 대조 3c도 exit 0)이고 MinGW 실소환은 step 4 C 빌드스크립트(secp256k1-sys)에서 입증 — 경계(전역 설치·서버·vm 금지)는 그대로 유효. ② **route(a)=링크어 무관 구조적 종결** — 제 TOML 재계수: `Cargo.toml.orig` dev-deps 12 중 게시본 선언은 `rand_chacha` 1종뿐(**미선언 11**, base=TOML 절 전수), 2,384 E0432/E0433/E0425의 컴파일러 고유 crate명 집계 8과 두 base 병기 타당, `cargo check --tests` 동일 히스토그램·링크성 서명 0 → **MSVC 전환 무의미**, gnu 고유 실패 0건. 봉인 문구는 "route(a) 구조적 종결 + route(b) <결과>"로 고정("환경 링크어 부재" 금지).

**처분:** 원 오더 §2 E1의 2경로 정의에 따라 **route(b)(polkadot-sdk 워크스페이스, G-3 격리 내) 추격 지시**(`msg_ba83a52095c5`) — CODELI가 item 61 needs-you를 이 처분으로 해소하고 후속 워커 `ctx_caed3afa4469`(task_d497a6542bdf) step 6~8 가동(e780, In progress). 제한: sparse 최소집합(`polkadot/` 포함 금지 — 예약이름 12-11 실증), promisor 재발 시 full-blob 폴백, clone 1,800s·cargo 단계 3,600s subprocess 강제, 디스크 전·후, gnu 전용, green 시 201 baseline 결과표 → E2(draft 2건, 수리범위 신규 한정) 동일 run 승계. **보존**: 증거 56파일 `quip/out/codli_p2_e1/`(재대조 0 mismatch) 완료, `%TEMP%\p2final`(37,136파일 4.85GB)은 ODELI 절차 재현 종료까지 보존 후 삭제.

### P2-FINAL E1B/E2 검증 통과 — route(b) 성공, 217 무회귀 (2026-12-11 08:5x, 워커 `ctx_caed3afa4469` 종료보고 + CODELI item 61 transpose + 제 독립 왕복)

**제 직접 재실행(격리 환경 그대로, 읽기/빌드만):** `cargo test -p pallet-staking --lib` = **running 217 / ok. 217 passed; 0 failed** (7.49s) · 필터 = `2 passed; 215 filtered out`(`total_equals_sum_of_individual_at_every_accumulation_step`·`per_point_rate_is_uniform_across_validators_in_one_era` ok) · 실행 후 `git status --porcelain` 동일 2행 유지(소스 무변경). 정적 대조: HEAD `8c56687e…` 정확, `tests.rs` +4/−0 — diff 본문 = 주석 1 + `#[path]` 1 + `mod` 1 + 빈 줄 1의 순수 배선, 신규 `tests_p2e_multiauthor.rs` 4,656 `aa77e5d3dbcd40891bdac14a8dfcd96b5ffb075d6cac5951537e6f2d997bb081` 일치, `E1B_REPORT.md` 17,983 `c71344d74c8e424232a21e61617f5b22b479cae37ffcdd82ac784c545641d55d` 일치.

**판정 문구(확정):** **E1 = route(a) 구조적 종결 + route(b) 성공 — baseline unit 215 + E2 신규 2 = 217 passed/0 failed 무회귀.** E2 칸 실행 완료로 간주(수리 범위 신규 파일 한정, uniformity는 gnu 실측 통과로 고정). 축 3종 병기 유지: **201 = `tests.rs` 원시 `#[test]`**(제 12-11 세기) / **215 = cargo 디스커버리 unit**(맵로 생성 포함 집합) / **217 = E2 편입 후** — ODELI 절차서는 라벨 필수.

**근본원인 교정(중요, 제 추적):** 1차 proc-macro 패닉의 실원은 "gnu/링크어"가 아니라 **`C:\Program Files\Git\etc\gitconfig`(system 레이어)의 `core.autocrlf=true`**가 LF blob을 CRLF smudge(제 재확인: 이 레이어 실재, global `~\.gitconfig` autocrlf 무설정 — 12-09 제 기록의 "전역"은 레이어 오기였음, `.gitattributes * -text` 방어는 유효)→ `docify_macros` 라인 파싱 unreachable. sdk 트리 local `core.autocrlf=false`+재전개로 봉인(실재 확인). **교훈 확장: 이 PC에서 git clone은 system config 상속 — `--config core.autocrlf=false` 또는 즉시 local 설정이 기본 절차.**

**이관 처분:** ① E2 MR 편입 = 승인/거부 아님 — G 칸 patch 보존, 제출 0(G-5 현행) ② **machine PATH 드리프트(12-11 창)** — 제 실측: `C:\Program Files (x86)\cloudflared\` 갱신 **12-11 17:40:27**(exe mtime 12-03), machine PATH에 항목 실재, Registry kind ExpandString 정상, SYSTEMROOT 리터럴 결함 미재현 — 승격 쓰기 필요 = 봇 세션 밖 이벤트, **귀속 UNKNOWN으로 OWNER 보고 등재**(Orca 인프라 설치 가설만 병기) ③ `%TEMP%\p2final`(7,524,906,515 B / 52,756파일) 삭제 시점 = **ODELI rust 절차 재현 종료 후**로 확정 지시.

**F·G 개방:** F(rust 재현 절차서 + F10/F11 매트릭스) 먼저, G(패치·라이선스 3선택지·MR 최종판)는 F 수신검증 후 — 문서·패치 준비는 병행 허용(rust 실행 없음). 63차 계측 아래 PROVENANCE.

### P2-FINAL F 칸 검증 통과 + TEMP 스윕 사건 대응 (2026-12-11 09:2x, 워커 `ctx_777e89658b9d` COMPLETE + 제 재검증)

**F 산출 3종 제 이진 재해시 전부 일치:** F_RUST_REPROCEDURE 22,813 `55255504334a53e2d20d40037610c713ce71710b426ac8876b05a7c285a665f9` · F_REGRESSION_MATRIX 7,468 `31e790bec47d5748fc2f7d4cec8f67f945e603862805384fe75584de39382db6` · F_REPORT 6,615 `63b10b4b7323a4b0b557c95ded8b9deed432e94912fddbbf2e26124a6e7867b0`. 절차서 고정값 **12/12 토큰 실재**(HEAD 풀 40자·gnu 호스트·1.100.1·autocrlf·protectNTFS·201/215/217·신규파일 풀 SHA·vis 트리 풀·system gitconfig 좌표·tests_p2e), 3축 라벨 유지, DEF-C1 §6 승계 1행. **순수 추가 기계 확인**: 매트릭스(39행) ⊇ 정본 P2F(28행) — 원본 결 lines missing **0**, 신규 고유 행 7(set-base; 워커 카운트 11은 반복 행 포함 line-base — 두 base 병기).

**TEMP 스윕 사건(실측):** `%TEMP%\codli_s2_p2` **소멸 확인** — 같은 경로 계열 특성상 `%TEMP%\p2final`(7.5GB)·`p2final_f`·차후 `p2final_g`도 동일 위험. 대응 완료: ① 62·63차 시점의 `quip/out` 선복사 규약이 이미 유효 — `out/codli_s2_p2` 정본 43파일 생존·P2F 해시 `66aa8c9a…` 재확인 무사 ② F 3산출 즉시 `quip/out/codli_p2_f/` 복사(해시 확인 후) ③ **E2 배선을 제가 sdk에서 직접 추출 보존**: `E2_wiring_tests.rs.patch` **541 B / `14a4e3c5f0a85e7b4018d5c60557c0d9b7cc8fa637059721cbeb47d63e53c0b4`**(디스크 바이트 실측 — 제 1차 통보 "539 B"는 text-mode 문자 수 계측이었고 CODELI 이진 재해시가 맞음, **D-11 등록**: 바이트 축은 binary read만 근거 — 규약의 재발) + `tests_p2e_multiauthor.rs` 4,656 해시 일치 복사 — sdk 트리 소멸 시에도 MR 패치·ODELI 재료 독립 성립. **규약 확정: 산출물은 수신 즉시 quip/out으로, TEMP는 보관 매개로만 취급(삭제 시점 논의 무의미화).**

F 판정: **PASS(정본화·재료 완비)**. G-prep(`ctx_962d7ea5ea79`) 수신 검증 후 ODELI 단일 배치(rust 절차 재현 + F/G 재료) 의뢰로 계승.

### P2-FINAL G-prep 검증 통과 + 정오표 2건 (2026-12-11 10:1x, 워커 `ctx_962d7ea5ea79` COMPLETE + CODELI transpose + 제 독립 재검증)

**제 재검증 일치:** `quip/out/codli_p2_g` 8산출 전부 재해시 — G_PREP_REPORT 14,698 `8cd141fb…410d` · P2G_mr_final_draft 6,318 `a6c20058…` · e2_wiring patch **541 `14a4e3c5…c0b4` = 제 `out/codli_p2_f` 독립 추출분과 바이트 동일(두 경로 추출 일치)** · e2_newfile patch 5,002 `2b2d5b05…` · latest_commits 20,471 · license_dep_review 5,832 · 빌드/커밋 로그 2종. **`git apply -R --check` 제가 직접: 2/2 rc=0**, sdk status pre==post 2줄 유지 — patch가 동결 트리에 정확 환원됨을 독립 증명. G-prep(읽기 전용·cargo 0) 규약 준수 확인.

**정오표 D-12(창 vs 전역):** P2-FINAL 창(`c219ade` 이후)은 코디네이터 문서 커밋만·CODELI 0건이 TRUE이나, **리포 전체 author CODELI 3건 실재**(`288d8ca`·`98e8424`·`2000124`, 전부 12-09 P0 — 제 `git log` 개별 검증) — 본 라인의 "커밋 0" 표기는 전부 **창 한정 서술**로 통일(정본 의미 오독 방지). **D-13(오탐 사전등록):** `2000124…` SHA 접두가 금지 금액 리터럴 `2000124`(2026-12-09 봉인 사건)와 숫자열 동일 — 하류 시크릿 스캔(BASELINE 6패턴 계열)은 **커밋 SHA 클래스로 분류**(컨텍스트: 40자 hex 인접), 재봉인 이벤트로 오판하지 말 것.

G-prep 판정: **PASS**. 후속: G 최종 합본·서명(code 반영) → 수신검증 → **ODELI 동결 좌표 확정: sdk `8c56687e` 냉결 트리(%TEMP%\p2final, 스윕 시 out 복사분으로 재구성 가능) + `out/codli_p2_e1` 136 + `out/codli_p2_f` 5 + `out/codli_p2_g` 8 + patch 541/5,002 전문 해시**.

### P2-FINAL G FINAL 검증 통과 — 4칸 산출 체인 완성 · ODELI 의뢰 (2026-12-11 10:4x, 워커 `ctx_17d91967f1ab` COMPLETE + 제 재검증)

**3산출 제 64자 재해시 전부 일치:** G_FINAL.md 25,605 `9af81f5bd8527c5c14e44ca626085f58e5e6d1b21e1eec75da44415ccf4a6366` · g_final_manifest.txt 16,660 `ff855f02e257297f9d9134c18c773224e92677a42c057312c7ff16c0e95ed0d3` · G_FINAL_REPORT.md 9,514 `41ec644c0860594a2bc44000543a50441e91b1a93e798aa8cbd87d16b74fd255`. 내용 실측: **금지 문구 "환경 링크어 부재" 0발화**, §6 동결 좌표(HEAD `8c56687e…2a80` 풀 + patch `14a4e3c5…c0b4` 541 / `2b2d5b05…` 5,002 + REPROCEDURE `55255504…65f9`)·D-12 창 한정(전체 author CODELI 3건 SHA 병기)·D-13·라이선스 3선택지 선택 0·핀 사슬 `c219ade`→`87df829`·MR 최종판 대조 전부 실재. 보존 4세트 완성(`out/codli_p2_e1` 136 · `codli_p2_f` 5 · `codli_p2_g` 8 · `codli_p2_gfinal` 3) — %TEMP% 무독립 재현 가능.

**P2-FINAL 4칸(E1·E2·F·G) 산출 체인 완성.** **ODELI 단일 판정 의뢰 발송 `msg_700c45c6b737`** — 바운드 = vis `1de1a5ce…`@`6ff4c66` + docs `87df829`(66차) + 4세트·patch 전문; 실행 A 기준선 / B 186 / **C rust 독립 재실행(절차서 원문 217·필터 2/215, 스윕 시 재구성+`git apply --check` 경로)** / D 전수 재해시 / E 문서 정합 / F 매트릭스 라벨; 접촉 금지(G-5·LIVE·서버·설치·수정·법적 결론·DEF-C1) 명시. 판정 회신 = P2 봉인 → §6 7절 최종 보고.

### ODELI P2-FINAL 판정 PASS(감내 조건부) — **P2 CLOSED 선언** (2026-12-11 11:0x, 회신 `msg_11869ba73087`, 증거 theirs item 62 + 원출력 `%TEMP%\odeli_c_*`)

**판정: PASS, 신규 blocker 0.** 바운드 = {vis `1de1a5ce`@`6ff4c66`} + {sdk `8c56687e`/tree `6d379622…`} + {4세트 152파일 해시} + {절차서·패치 봉인 해시} + {docs `87df829`, vis diff 0 계승}. ODELI 독립 실측: 186 OK, **rust 재왕복 217 passed/0 failed(15.2s) + 2 passed/215 filtered(2건 ID 문자열 완전 일치) + 217=215+2 성립**, 배선 diff==patch 4/4·파일==patch 91/91줄, 152/152 전수 재해시(장부 조인 149 0불일치 + gfinal 3 head+tail+bytes), sdk tree §6 좌표 정확 일치, F10/F11 라벨 문자 일치.

**정합성 2행 처분:** ① 제 의뢰문 절차서 좌표 "`%TEMP%\p2final\out`"은 **경로 오기**(정본 `out/codli_p2_f` + 작업본 `p2final_f` — §6 self-consistent) — **D-14 등록**(의뢰문 경로 좌원 검증 생략, D-9 계열 재발) ② e1 장부 자기행 0B — g_final 실측행(18,430 B 일치)으로 해소, 기록만.

**OPEN 4 매핑:** ① PyPI 채널 라벨 P2-FINAL 산출문 부재 — 라이선스 3차축 라벨 보강은 legal 회부 문서(GL/OWNER)에서 보완(신규 커밋 불요, 목록 등재) ② G_FINAL_REPORT 자기해시 인용처 = 의뢰 메시지 + ODELI 재해시로 규약상 용인 위치 기록됨 ③ DEF-C1 수리 = OWNER 발령 대기 승계(접촉 0) ④ legal 3선택지 + G-5 제출 + LIVE = OWNER 게이트 그대로.

**→ P2 CLOSED(감내 조건부).** 오더 §5 7개 조건의 제측 최종 충족: A~G 산출 제출(4세트 152+패치) · rust 빌드·실행(217, 3측 독립) · 회귀(매트릭스 F1~F11) · 독립 검증 PASS(본 절) · 라이선스·의존성 기록(3문자열 선택 0, 의존 추가 0) · 미해결 결함 = DEF-C1 HOLD 사유 명기 · 증거 패키지·커밋 목록(창 한정 D-12) 기록. **PASS ≠ LIVE 운영 승인 ≠ 배포 승인 — 운영·제출은 별도 OWNER 게이트.**

### P2-FINAL 물리적 정리 집행 (2026-12-11 11:2x, GATES 9차 갱신)

합의 시점(ODELI 재현 종료 후 삭제) 충족 집행: `%TEMP%\p2final`(52,761파일 7,551,004,573 B)·`p2final_f`(3/36,896)·`p2final_g`(17/407,475) 삭제, 잔존 0 실측. **삭제 전 대조**: 판정 산출 전부 정본 4세트(`out/codli_p2_e1` 136 / `f` 5 / `g` 8 / `gfinal` 3)에 재해시 0-불일치로 존재 확인; g-트리 out 외 9파일(하네스 5·원시 stdout 3·upstream 복제 tests.rs — 마지막은 `21f70a26…` MANIFEST_P2 고정 blob과 동일, 중복폐기 정합) 장부화 후 item 60 코멘트로 선행 게시. 재현성 영향 없음 — REPROCEDURE의 재구성 경로(격리 rustup + winlibs 해시 + patch 541/5,002 `git apply`)가 문서화됨. GATES 9차: G-3 해제 창 종료(행 참조). 코드 0건.

## 인증 문구 (Q가 채운다)
```
검증 대상: 커밋 ____________ / 파일 ____________ 매니패스트
재현 결과: ____________
판정: PASS / HOLD  —  판정자 Q, 일시 ____________
본 판정은 LIVE·공개 승인이 아니다.
```
