# OWNER 승인 게이트 G-1 ~ G-11

**현재 (2026-12-11 11:2x, 9차 갱신 — P2-FINAL CLOSED 반영): G-1 완료 / G-4 push 실행 / G-12 = OWNER가 **감내** 최종 결정 (지원 요청 미발송, 기록 보존 후 추적 종료) / PUB-1·W-1 해결 / A7 스캔 패턴 scrub 완료 / **G-3 = 해제 창 종료(P2-FINAL 한정 승인으로 설치·실행·판정 완료, 격리 트리 삭제 — 재승인 전 미설치 상태)** / CODELI·ODELI = 둘 다 Create 결정 (Orca 카드의 버튼은 OWNER가 누른다) / 미승인 = G-5·G-7·G-8 / 기본 거절 = G-9·G-10.** 이 표의 "상태" 칸이 바뀌기 전에는 해당 행의 execution 이 없다.

| 게이트 | 내용 | 승인 시 열리는 작업 | 상태 |
|---|---|---|---|
| **G-1** | vis/ 소스 소재 인도 | P0-A~F (인수·재현·독립검증 착수) | **완료 — 코드가 `origin/main = b7aca21` 에 있고(15 파일), fresh clone에서 12/12 재현 성공.** 매니페스트는 BASELINE.md |
| **G-2** | 개발 정본 호스트 결정 | P1-E CI, P1-A 구조 확정 | **정정 2026-12-09 — 최초 "GitHub Private 정본" → OWNER가 `smin022/quip` 를 의도된 공개로 확인. 이 리포 = 정본이면서 공개** |
| **G-3** | Rust 도구체계 설치 (`cargo` 미설치 실측 2026-12-09) | P2-A~E | **P2-FINAL 창(`c219ade`~)에 한해 조건부 해제 실행 완료 → 종료. 격리 `%TEMP%\p2final`(전용 RUSTUP_HOME/CARGO_HOME, 시스템 PATH·레지스트리·Program Files·서버 무변경)에 rustup/cargo 1.100.1 host=gnu 설치, `cargo test -p pallet-staking` 217/0 green(ODELI 독립 재실행 일치). CLOSED(68차 `4f09c5a`)와 함께 격리 트리 삭제·장부 item 60 — 현재 이 PC에 cargo/rustc 없음. P3 코드(G-8) 또는 재실행 필요 시 새 OWNER 오더로 재승인. 최초 미설치 실측(`where cargo` 실패)·route(a) .crate 구조적 무능(테스트 dev-deps 11/12 게시본 미선언) 모두 BASELINE §FINAL-SLOT/E1·E2·D-11/D-14 참조. PASS ≠ LIVE 운영 승인** |
| **G-4** | 실제 공개·push | P1 실행 → 외부 가시화 | **실행됨 2026-12-09 11:2x — 재작성 히스토리를 force-push (`54feb89… → b7aca21`), 전 커밋 스캔 0건. 잔존(서버가 옛 커밋을 SHA로 서빙)은 OWNER 감내 결정으로 추적 종료 — 기록은 INCIDENT 절에 보존** |

## 실측 차단 (2026-12-09 10:1x) — 원격 리포가 공개다

OWNER가 G-1의 답으로 준 `https://github.com/smin022/quip` 를 자격증명 없이 probe했다:

| 검사 | 출력 | 뜻 |
|---|---|---|
| `git ls-remote https://github.com/smin022/quip` | exit **0**, 출력 0행 | 리포 **존재**, ref **0개** = **빈 리포** |
| `git ls-remote https://github.com/smin022/zz-nonexistent-control-9f3a` (대조군) | exit **128** `Repository not found` | 없는 리포는 128로 떨어진다 → 위의 0은 "존재"의 증거 |
| REST `api.github.com/repos/smin022/quip` (토큰 없이) | **200** · `private=False visibility=public size=0 default_branch=main created=2026-12-09T01:09:53Z` | **공개 리포** |
| REST `api.github.com/repos/octocat/Hello-World` (공개 대조군) | 200 · `private=False visibility=public` | "200 = public" 판정의 기준 |
| `git -C C:\Users\user\quip remote -v` | **0행** | 로컬에 원격 미연결 — 실수 push 불가 |

**판정:** G-2 결정("GitHub **Private** 정본")에 이 리포는 맞지 않는다. 지금 여기에 push 하면 이 문서들의 **운영 수치(블록 높이·포인트·순위·지급 추정)와 백업 세대의 키 보유 사실**이 즉시 공개되고 검색엔진에 색인될 수 있다. 수치의 실제 값은 이 리포가 아니라 비공개 운영 원장에 있으며, P1-D(비밀 스캔)를 통과하기 전에는 되돌릴 수 없는 종류의 손해다.

**그래서 하지 않은 것:** 원격 연결 0·push 0·GitHub 쓰기 0. 읽기 probe만 실행했다.

**해제 조건 (OWNER 조치 1개):** GitHub → `smin022/quip` → Settings → General → Danger Zone → **Change visibility → Private**. 끝나면 알려주세요. 그 다음에야 remote 를 붙이고 초기 push 를 한다 (push 자체는 G-4 승인으로 별도 취급). 또는 새 Private 리포 URL 을 주시면 그쪽으로 붙인다.

**P0 코드는 여전히 없다:** `size=0`·ref 0개 = vis/ 소스가 그 리포에 없다. G-1의 답은 "저장소 위치"였지 "소스 인도"가 아니었다. P0-A~F는 여전히 코드(또는 `git ls-tree` 매니페스트) 수신 전까지 대기다.

## INCIDENT (2026-12-09 10:3x) — 공개 히스토리에 내부 운영 데이터 잔존

**사실:** 원격에 fetch한 체인은 `db3d63a → 135c39b → 54feb892` (rev-list 3, `origin/main` = `54feb892`). CODELI의 sanitize는 **135c39b·54feb892 에서** 이뤄졌다. 문제는 `db3d63a` 가 **이 공개 리포의 루트 커밋**이라는 점이다. `git grep` 실측으로 `db3d63a` 트리에 아래가 남아 있음을 확인했다 (값은 인용하지 않고 종류만 적는다):

| 위치 | 남은 것 |
|---|---|
| `README.md`, `__main__.py` | 운영 호스트의 **사용자명 + 사설망 IP** 기본값, RPC 접속 방식 |
| `modules/keys.py`, `tests/test_transport.py` | 백업 디스크 **마운트 경로**(사용자명 포함) |
| `out/audit_20261209.md` | **LIVE 감사 산출물 전체** — 블록 높이·lag·동료 수·포인트·순위·15분 authoring·era 테이블·**지급 추정액**·감사 timestamp |

**왜 지워지지 않는가:** 후속 커밋에서 값을 빼면 **tip만 깨끗해진다**. 히스토리의 blob은 그대로 도달 가능하므로, clone 하거나 `db3d63a` 경로로 원 파일을 읽으면 나온다. `git rm` / 후속 scrub 은 과거를 고치지 않는다.

**확산 지표 (실측):** `forks=0 · network_count=0 · stargazers=0 · open_issues=0`. push 시각 `2026-12-09T01:23:05Z` (10:23 KST). **지금 시점까지 fork 확산은 관측되지 않았다** — 다만 접근 로그는 자격 없이 확인할 수 없으므로 "누가 봤는지"는 **UNKNOWN**이다. 없었음을 주장하지 않는다.

**내 행동:** push 하지 않았다. `remote add origin` + `fetch` 는 읽기 전용이라 부작용이 없지만, 이 상태로 내 문서를 descendant push 하면 **유출이 정본 히스토리에 굳어지는 판에 참여**하게 된다. 내 문서의 운영 수치는 A7 기준으로 일반화했고, 아래 스캔에서 0건이다.

**내 문서 A7 스캔 (절차만 공개, 패턴 리터럴은 비공개):**
이 저장소에 push 되는 모든 커밋은 push 전에 leak scan 을 돌린다 (A7). 스캔 패턴의 **범주**는 ①사설망 IP 접두 ②운영자 계정명과 홈·마운트 경로 ③지급·포인트·블록·순위 수치 ④사내 다른 리포의 이름·SHA 다. **패턴의 구체 리터럴은 이 문서에 적지 않는다** — 리터럴을 적으면 "무엇을 감추는지"가 메타로 공개된다 (CODELI 판정 A7 잔여 1건, 2026-12-09 11:5x scrub). 리터럴 목록은 비공개 운영 원장의 스캔 노트에서 관리하고, 실행은 로컬 `git grep -nE "<patterns>" -- . ":(exclude)docs/GATES.md"` 형태로 한다.
**결과 (실측):** 일반화 전 **12건** (README 1·PACKAGE 5·GATES 1·BASELINE 3·PROVENANCE 1·OPERATIONS 1) → 일반화 후 **0건**. 재작성 체인 4커밋(`288d8ca 98e8424 2000124 b7aca21`) 전수 스캔도 0건. `vis/modules/report.py` 의 `best=`·`peers=` 는 실행 시 값을 채우는 f-string 라벨이지 수치가 아니므로 유출이 아니다.

**OWNER 결정 (2026-12-09 11:1x) → 정정 (12:1x, 최종): (1) GitHub 지원 expunge 요청은 철회 — 감내로 확정.** 지원 요청은 발송하지 않고, 이 사건은 아래 기록으로 종결한다. 이후 인용·추적은 하지 않는다. (당초 검토용 초안 문안은 git 이력과 아래 기록에 보존.)
2. **filter-repo + force push** — 2026-12-09 11:2x **실행 완료** (`54feb89… → b7aca21`, 이후 문서 `eaa0f3e`). 그러나 재작성은 ref만 고치고 서버는 옛 객체를 SHA로 계속 서빙하므로(재검출 실측), **이 잔존은 OWNER 감내 결정으로 수용된다 — 더 이상 추적 과제가 아니다.**
3. **감내** — **2026-12-09 12:1x OWNER가 이 방법을 최종 선택했다.** 근거: 공개 개발팀·공개 저장소라는 정체성 유지, 개발 속도 우선, 유출 내용이 자산 접근 가능 정보(키·시드·비밀번호)가 아니라는 실측(체인 전역에 키·니모닉 0건 — CODELI 재확인).
**확정된 참고:** 재작성 이전 커밋 해시(`db3d63a8…` 등)는 공개 세계에서 **소진(burned)** 된 것으로 취급한다 — 이후 원장·문서 인용은 `288d8ca` 체인으로 한다. 내부 원본 사본은 CODELI 측에서 동결 보존 (삭제 없음).
| **G-5** | 업스트림 MR 제출 | P2-G | 미승인 |
| **G-6** | CODELI·ODELI 역할 처리 — 기존 5봇 매핑 vs 신규 등록 | §2 배정표 확정 | **승인 2026-12-09 — CODELI·ODELI 봇 신규 등록 (권장안 기각)** |
| **G-7** | alert→스케줄러 자동화 배선 | V2-4 | 미승인 (스케줄 wake의 API 소모 약관 검토 후) |
| **G-8** | P3 3영역(hashsigs·node-manager·xquad) 코드 착수 | P3 구현 | 미승인 (조사까지만 승인 범위) |
| **G-9** | 운영 서버 변경 | — | **기본 거절** |
| **G-10** | 검증 PASS → LIVE/운영 반영 | — | **기본 거절** (PASS ≠ 승인) |
| **G-11** | 첫 커밋 작성자 (git identity 미설정 실측) | 초기 커밋·이후 모든 커밋 | **승인 2026-12-09 — `smin022`. 값은 원장에서 실측: `smin022 <smin022@users.noreply.github.com>` (open_interior·open_interior_dev 양쪽 커밋 03:58 일치) → repo-local 설정, 전역 `.gitconfig` 미변경** |

## 게이트 설계 원칙

- **G-1 없이 P1~P3를 진행하지 않는다.** 근거 없는 기준선 위에 계층을 쌓게 된다.
- **준비 산출물은 게이트 없이 만든다.** 이 문서·로드맵·저장소 골격이 그 예다. 승인이 필요한 것은 실행(공개·제출·변경)이지 설계서가 아니다.
- G-4·G-5는 되돌리기 어렵다(발행 후 색인·미러). **P1-D 비밀 스캔 PASS 없이는 G-4를 요청하지 않는다.**

## 승인 요청 방식

OWNER가 게이트 번호로 승인하면 해당 행의 작업만 오더로 승격한다. 범위는 표에 적힌 것까지이며 "그 정도는 포함"으로 확장하지 않는다.
