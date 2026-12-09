# 운영 보호 제한

QUIP 개발은 Validator 수익 흐름 **위에서** 돌아가는 부가 작업이다. 아래 10개는 오더 §5의 원문 제한이며, 이 저장소에서 작업하는 모든 에이전트가 지킨다.

1. Validator 운영을 최우선으로 보호한다.
2. Validator 중지·재시작·재부팅 **금지**.
3. 온체인 트랜잭션·자산 이동 **금지**.
4. 니모닉·개인키·비밀 세션키 **수신 및 저장 금지**.
5. 기존 payout·era 운영 절차 변경 **금지**.
6. 운영 서버 변경은 **별도 승인 대상** (G-9, 기본 거절).
7. OpenAgents **사용 금지** (OWNER 지시 전까지).
8. ACORN GRID·Hummingbot 운영 영역 **침범 금지**.
9. 검증 PASS를 LIVE 실행 승인으로 **해석하지 않는다**.
10. 승인되지 않은 공개·배포·외부 제출 **금지** (G-4·G-5).

## 읽기 전용 경계 (vis transport)

`vis/core/transport.py`는 SSH stdin RPC + 화이트리스트 강제(위반 시 `PermissionError`)로 보고돼 있다. 허용 범위:

| 허용 | 예 |
|---|---|
| 체인 상태 읽기 | RPC `state_get*` |
| 로그 읽기 | `docker logs`, grep |
| 상태 조회 | `docker inspect` (state) |
| 검증 읽기 | `sha256 -c`, `tar -t` (listing 전용) |

**거부 실측 대기:** `docker restart/rm`, `mkfs`, `sudo`, `tar -x`, shell 리다이렉트. P0-E에서 이 목록 밖의 우회 시도를 추가로 시도해 검증한다.

## era 사이클 충돌 방지

- 감사·테스트 실행은 era 종료 경계와 겹치지 않게 잡는다 (현재 경계 시각은 내부 원장에서 확인한다 — 공개 문서에 쓰지 않는다).
- 원격 호출 빈도를 낮춘다 — 감사 1회에 세션 1개.
- **아카이브는 listing + 체크섬만** 다룬다. 본체를 복사·해체하지 않는다.

## 사고 시 행동

화이트리스트 밖 명령이 성공했거나, 키성 문자열이 저장소에 들어간 것이 보이면 → 즉시 작업을 멈추고 사실로 기록하고 OWNER에게 보고한다. 우회 경로를 찾거나 조용히 되돌리지 않는다.

## 방어선 실측 (2026-12-09)

`git -C C:\Users\user\quip check-ignore -v` 로 8개 경로 전부가 규칙에 매칭됨을 확인했다: `test.key`(*.key:25) · `id_ed25519`(id_*:30) · `wallet.tar.gz`(*.tar.gz:18) · `backup.zip`(*.zip:20) · `.env`(.env*:36) · `secrets.json`(secrets*:37) · `audit_dump.jsonl`(*.jsonl:14) · `seed.txt`(*seed*:34).

이 검사는 **작업 트리의 첫 방어선**만 증명한다. 이미 히스토리에 들어간 것은 이 검사로 잡히지 않으므로, 공개 전 히스토리 전량 스캔(P1-D)이 별도 게이트로 남는다.
