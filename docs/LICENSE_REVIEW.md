# P1-C 라이선스 호환성 리뷰 초안 — AGPL-3.0 ↔ 상류(QUIP/Aglais·Substrate 계열)
작성일: 2026-12-11 · 작성: CODELI(워커) · 정본화: JAESUN(이관 시 U+7121/U+672C 각 자리는 한글로 대체 — CODELI가 미리 통보한 2처와 일치) · 기준 트리: fd503868698d46cb562b7cfb22606935269e78cd (origin/main, 52차)
상태: 코디네이터→OWNER 판정 대기. 본 문서는 기술·사실 정리이며 **법적 확정이 아니다.**

## 1. 요약 결론

**판정(제안): 조건부 호환** + **HOLD 항목 3건(법적 판단 필요 = OWNER/GL 축 회부)**.

- 실측 결과 상류 **코드 복사·수령 흔적((c) 분류) = 0건**. vis/ 트리는 자체 작성 코드(PROVENANCE 계보: CODELI 리포 스냅샷 인수 → 본 리포 커밋)이며, third-party 저작권 고지·파일 헤더·벤더링 흔적 0건(`copyright|parity|w3f|ported|adapted` 전수 grep).
- 공개된 것은 (a) 상호운용 사실(RPC 메서드명, 스토리지 키 파생 규칙, 해셔 이름·정수, SS58/Base58 알파벳, 프로토콜 파라미터)와 (d) 제품명 참조, (b)에 준하는 짧은 패러프레이즈 0~소수. (a)·(d)는 저작권적 표현물이 아니라 인터페이스·사실이며, AGPL-3.0은 **다른 프로그램의 프로토콜 사실 인용을 제한하지 않는다.**
- AGPL §13(원격 네트워크 서비스)·§5(수정 통지)·§14(결합 저작물) 조항이 문제 되는 시점은 vis/ 자체가 네트워크로 사용자에게 배포되거나 상류 코드와 **결합**될 때다. 현재 배포 형태(공개 Git 저장소, 소스 동봉)는 §13 의무를 스스로 충족한다.
- 단, 아래 조건·HOLD가 해소되기 전에는 "확정 호환" 표기를 금지한다.

## 2. LICENSE·CONTRIBUTING 조항 단위 요약 (fd50386)

| 문서:지점 | 조항 내용 | 라이선스 효과 |
|---|---|---|
| LICENSE:1-2 | GNU AGPL v3, 2007-11-19 표준 전문 | 변형 없음 확인(663행, 표준 구조: Preamble→§0~17→"How to Apply") |
| LICENSE:331 | §7 Additional Terms 절 존재하나 **추가 조항 미기재** | Non-permissive 추가 조건 0건 — 순수 AGPL-3.0 |
| LICENSE:461(§13 부근)~619 | 원격 상호작용 시 소스 제공 의무 | vis가 서비스로 운영되면 소스 공개 의무(현재는 저장소 자체 공개로 충족 상태) |
| LICENSE:564-578 | §14 later version / 계열 라이선스 결합 조항 | GPL-3.0 상류 코드 유입 시 Combined Work 처리 경로 존재 |
| README.md:54 | "AGPL-3.0-or-later (aligned with QUIP core repositories)" | **외부 사실 단정 미검증** — QUIP core 라이선스 실측 근거 없음 → HOLD-2 |
| CONTRIBUTING.md:4-6 | "independent… no official relationship" | 상호 비-제휴 선언 — 제품명 사용의 오인 방지 문구(유용) |
| CONTRIBUTING.md:59-65 | 기여 = AGPL-3.0-or-later 하 제공 동의(inbound=outbound), 제출 권리 보증, **제3자 코드 금지(호환·출처 기록 없이는)** | 라이선스 양도 없음, 비호환 코드 유입을 기여 단계에서 차단하는 자체 게이트 조항 |

## 3. 상류 인용 지점 전수 목록과 분류

검색 패턴 세트(git grep, HEAD=fd50386, LICENSE 제외): `polkadot|aglais|substrate|parachain`, `FRAME|SCALE|twox|blake2|ss58`, `author_|state_|chain_|system_|payment_|rpc_methods|storage_key`, `parity|w3f|github.com|copyright|copied|ported|adapted|derived`. 대표 지점(전량 아님, 클래스별 대표 + 개수):

| 지점(파일:행, 대표) | 인용 내용 | 분류 |
|---|---|---|
| vis/core/encoding.py:64-79 | twox128(pallet)+twox128(item) 스토리지 키 생성 — Substrate storage hashing 규칙과 동일한 **알고 명세** | (a) 사실·프로토콜 파라미터 |
| vis/core/encoding.py:1-10, 90 | compact 모드1/2/3 디코딩, mode3 `+4` 변칙 주석 | (a) — 인코딩 규칙 자체의 재현(코드 복사 없음, Python 자체 구현) |
| vis/core/encoding.py:146-158 | SS58 인코딩: base58 알파벳 상수, `SS58PRE` 접두, blake2b-512 체크섬 2바이트 | (a) — 공개 인코딩 표준의 상수·알고리즘 |
| vis/core/transport.py:37-43 | `chain_getHeader`·`chain_getFinalizedHead`·`system_health`·`state_getStorage`·`state_getKeysPaged` | (a) — RPC 메서드명(인터페이스 식별자) |
| vis/core/transport.py:114, MAP_KEY_BINDINGS | `("Staking","ErasRewardPoints")`·`twox64Concat`·`key_bytes` | (a) — pallet/item명·hasher명(상호운용 식별자) |
| vis/modules/health.py:52-81, rewards.py:377 | 위 메서드·키 호출부 | (a) |
| README.md:3,8,17 · CONTRIBUTING.md:4 · vis/__init__.py:1 · vis/core/encoding.py:1 | "QUIP Network / Aglais testnet" 제품명·네트워크명 | (d) 단순 제품명 참조 |
| docs/BASELINE.md:365,374 · docs/PROVENANCE.md:59 · vis/tests/test_transport.py:185-198 | 체인 실측에서 도출한 88-hex 키·해셔 특정 기록 | (a) — 자체 온체인 실측 데이터(하셔 결과·키 형식) |
| docs/QUIP_DEV_AUTOFLOW_001_PACKAGE.md:165,171,200,305 | "Substrate 업스트림은 GPL/LGPL 계열" 등 라이선스 전제 서술 | 내부 전제 기록 — **검증 안 됨** → §5 HOLD-1 |
| README.md:53-54 | "aligned with QUIP core repositories" | 외부 단정 → §5 HOLD-2 |

**클래스 집계:** (a) 사실·데이터 인용 = 전수 열거상 우세( RPC 5종·스토리지 규칙·해셔·SS58·실측 벡터). (b) 문서 문구 인용·패러프레이즈 = grep에서 상류 문서 원문과 일치하는 영어 문장 0건(문서는 한국어 자체 기록, 코드 주석은 자체 서술). (c) **코드 파생 = 0건** — 복사·수령을 시사하는 high-risk 마커가 전혀 없음. (d) 제품명 = 위 6개소.

## 4. AGPL-3.0 조항 × 분류 교차표

| AGPL-3.0 메커니즘 | (a) 사실·데이터 | (b) 문구 인용 | (c) 코드 파생 | (d) 제품명 |
|---|---|---|---|---|
| 재분배(§4)·소스 공개 | 무관의 — 사실·메서드명 비저작권 대상 | 출처 표기 없는 장문 인용은 금지(현재 0건) | 발생 시 AGPL 전체 사슬 적용 | trademark 취급만(비상업 참조+비제휴 선언 있음) |
| 수정·결합(§5,§14) | 무관의 | — | GPL-3.0 계열이면 §14로 Combined Work 허용 경로 존재, 단 LGPL/Apache-단순 혼입은 경우별 검토 | — |
| 네트워크 사용(§13) | vis가 서비스화되면 vis 전체 소스 의무 — 저장소 공개로 현행 충족 | (b) 포함 시 해당 인용문도 소스와 함께 배포 취급 | 동일 | — |
| 기여 유입(CONTRIBUTING §License) | — | — | **현행 조항이 비호환 third-party 유입 자체를 차단** | — |

## 5. 결론 형식: 조건부 호환 — 조건과 HOLD 분리

**조건부 호환으로 제안. 조건(관행 규칙):**
1. (c)=0 상태 유지 — 신규 third-party 코드 유입 금지, CONTRIBUTING의 "compatible + origin recorded" 조항을 PR 게이트로 강제(PR checklist의 "No secrets"와 동급 항목화).
2. (b) 신규 발생 시 출처 표기 원칙(짧은 인용+출처 링크)을 CONTRIBUTING에 추가.
3. vis/를 네트워크 서비스로 배포하는 날 §13 소스 제공 경로(예: 리포 URL 고지)를 유지.

**HOLD 항목 (법적 판단 필요 — 코디네이터→OWNER/GL 회부, 본 리뷰에서 단정하지 않음):**
- HOLD-1: PACKAGE.md:165의 전제 "Substrate 업스트림은 GPL/LGPL 계열"의 실측 검증. vis/ 코드가 상류 코드가 아니라면 이 전제는 현재 배포에 직접 효과가 없으나, **P2 업스트림 MR(G-5)** 방향에서는 위 전제와 무관하게 "AGPL 코드를 비-AGPL 업스트림에 기증할 수 있는가"(재라이선싱 동의권 부재)가 실질 쟁점 → P2 착수 전 판정 필요.
- HOLD-2: README.md:54 "AGPL-3.0-or-later (aligned with QUIP core repositories)" — QUIP core 리포의 실라이선스가 AGPL-3.0인지 외부 검증 0. 허위 정합 주장이면 표시 수정 필요(표현 위험).
- HOLD-3: "Aglais testnet 공개 데이터·프로토콜 명세 인용"의 관할권별(특히 EU/kr) 상호운용 예외 범위 — 법률 자문 대상. 실무상 위험도는 낮으나 본 리뷰의 확정 권한 밖.

## 6. 한계 선언
- 상류 소스 트리와의 줄 단위 대조(porting detection)는 **본 오더 범위 밖**으로 미실행. (c)=0의 근거는 (i) third-party 마커 0건 grep, (ii) 리포 자체 작성 계보(PROVENANCE 1~52차, CODELI 리포 스냅샷 인수), (iii) 구현 스타일(자체 Python, 표준해시 라이브러리 활용) 세 가지의 결합이며, 완전 소거 증명에는 상류 checkout 대비 bin_diff가 필요하다 — 필요 시 별도 오더로 지정하라.
- 본 문서는 라이선스 조건 정리이지 법률 의견서 아니다. 법적 최종 판정권은 OWNER/GL.

Written by: CODELI (P1-C)
