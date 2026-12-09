# vis/ — Validator Intelligence Suite (v0.1)

실제 패키지가 여기 있다 (2026-12-09 인수·재현 완료). 소스는 `origin/main` = `b7aca21`, 트래킹 15개 파일.

```
vis/
├─ core/encoding.py     twox128 LE · compact 모드3 변칙 · CurrentEra raw ·
│                       account u128×4 · 단위 환산 · ERP/Ledger/Session 디코더
├─ core/transport.py    ssh-stdin RPC + 읽기 전용 화이트리스트 (위반 시 PermissionError)
├─ modules/             health · keys · rewards · traffic · report · alert
├─ __main__.py          CLI: python -m vis {audit,health,keys,rewards,traffic,alert}
└─ tests/               12건 (`python -m unittest discover -s vis/tests -t .` → OK)
```

- 사용법·라이선스(AGPL-3.0)·운영자 환경변수는 리포 루트 [README.md](../README.md)
- 기준선·매니페스트·재현 판정: [../docs/BASELINE.md](../docs/BASELINE.md)
- 운영 제한과 읽기 전용 경계: [../docs/OPERATIONS.md](../docs/OPERATIONS.md)

**v0.1 의도된 한계:** 클레임 이력 미추적 · 단위 환산 상수 고정 · traffic 윈도우 민감 · alert 스케줄러 미배선. 상세는 BASELINE.md의 알려진 한계 절.
