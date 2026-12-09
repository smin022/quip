# P0-A / P0-B — vis v0.1.0 인수 및 기준선 고정 절차

**목적:** CODELI가 보고한 P0 산출물을 **재개발 없이** 이 저장소의 기준선으로 만든다. 지금은 소스가 이 저장소에 없으므로 아래 1~5가 전부 미실행이다.

**선행:** 게이트 G-1 (OWNER가 vis/ 소스 소재를 인도) — [GATES.md](GATES.md)

## 절차

### 1. 소재 확보 (G-1)
CODELI 작업 트리의 `vis/` 절대경로 또는 저장된 아카이브를 받는다. **니모닉·키·아카이브 본체는 요구하지 않는다** — 소스 코드·테스트만 필요하고, 실측 벡터는 수치(해시·포인트·era)로 받아 재현한다.

**가장 싼 첫 수취물:** CODELI 측 vis 리포에서 `git ls-tree -r --long db3d63a8…` 출력을 텍스트로 받는다. 파일 경로·크기·**blob SHA**가 나오므로, 파일을 옮기지 않아도 기준선 대조표가 완성된다 (경위: [PROVENANCE.md](PROVENANCE.md) §4).

### 2. 인도
`vis/`를 이 저장소의 `vis/`로 복사한다. 아카이브 listing에서 나온 경로·파일명은 커밋하지 않는다.

### 3. 커밋 실재 확인
```
git -C <CODELI vis repo> cat-file -t db3d63a8d1ab269ee63f7004202a1f255e852df9   # commit 이어야 함
git -C <CODELI vis repo> log -1 --format=%H%n%ad%n%s db3d63a8
```
히스토리를 통째로 옮길지, 파일 스냅샷 + 기준선 문서로 시작할지는 GL 결정. 스냅샷 방식이 비밀 유출면이 좁다 (권장).

### 4. 해시 고정 — 편집이 멈춘 상태에서
파일별 SHA256을 계산해 [BASELINE.md](BASELINE.md)에 등록한다. **살아있는 트리에서 계산한 해시는 잠정**이며, 그 상태로는 인증하지 않는다.

### 5. 재현 (Q, 읽기 전용)
```
python -m unittest discover -s vis/tests -t .        # exit 0 + 12건 ID 매칭 확인
python -m vis audit                                    # §5.2 LIVE 수치와 대조
```
그 다음 화이트리스트 우회를 신규 명령으로 직접 시도해 DENY를 검증한다.

## 인수 완료 판정
`vis/` 파일 존재 + `db3d63a8` 확인 + BASELINE.md 해시 채움 + Q 재현 로그 + 12건 테스트 ID 집합 일치. 다섯이 모두 채워지기 전 P0는 **미인증**이다.
