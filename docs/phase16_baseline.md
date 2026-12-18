# Phase 16 baseline

Recorded before any file of this phase was written, so that every later
claim about preservation can be checked rather than asserted.

- baseline commit: `3a22c0552b73d7ac115c66cca1c87edb2b90c0aa`
- working tree at that commit: clean (0 modified, 0 staged)

## Protected inputs

The five instructor-supplied originals are read-only. Their digests are
recorded here and re-checked at the end of the phase.

| file | md5 (first 16) |
|---|---|
| `INCB_수업안내.md` | `f032a0cf0b0539fc` |
| `INCB_PubChem_대조표.xlsx` | `930e8117fcb07b4c` |
| `INCB_Green_List_36th_EN.pdf` | `8439ecad2fa17ff0` |
| `INCB_Yellow_List_65th_EN.pdf` | `eeb3583c42b83351` |

The example package under `reference/professor_example/` is also unmodified;
it is read as the source of the five course requirements and nothing in it is
rewritten.

## Results that must not change

| artifact | md5 (first 16) |
|---|---|
| `report/report.docx` | `c9d463524d52101a` |
| `report/report.pdf` | `d9025e5a95c5053b` |
| `data/integrated/evidence_master.csv` | `93b89e1d486e97b0` |
| `experiment/tables/table_hypothesis_verdicts.csv` | `64e18a284ed751b6` |
| `experiment/validation/r04_validation.json` | `3cb8c5be194dedea` |

## Hypothesis verdicts at baseline

| id | verdict |
|---|---|
| H1 | PARTIALLY_SUPPORTED |
| H2 | SUPPORTED |
| H3 | PARTIALLY_SUPPORTED |
| H4 | SUPPORTED |
| H5 | SUPPORTED |
| H6 | NOT_EVALUABLE |

These six verdicts are carried forward unchanged. Phase 16 adds a
post-hoc exploratory analysis; it does not re-open a pre-declared test.

## Requirement status at baseline

| id | status at baseline |
|---|---|
| R01 | satisfied |
| R02 | satisfied |
| R03 | satisfied |
| R04 | ALTERNATIVE_ANALYSIS_COMPLETED - INSTRUCTOR_APPROVAL_PENDING |

R04 is the project's own extended goal, defined by the project as
individual-level adverse-reaction risk prediction. Phase 16 does not
change that definition, does not mark it satisfied, and does not delete
the record of its non-fulfilment.

## Submission state at baseline

- 13/13 submission checks PASS
- 56 tests passing
- 31/31 report checks PASS; 20 pages; body 11 pt
- 32/32 reproducibility values identical
- Phase 13 validation: 22 checks, 21 PASS, 0 FAIL, 1 INFO

---

## 종료 시점 대조 (Phase 16 완료 후)

| 항목 | 기준선 | 종료 | 판정 |
|---|---|---|---|
| 보호 원본 4종 md5 | 위 표 | 전부 동일 | 변경 없음 |
| H1~H6 판정 | 6건 | 6건 동일 | 변경 없음 |
| R04 상태 | `ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING` | 동일 | 충족 처리하지 않음 |
| 회귀 테스트 | 56 passed | **78 passed** | +22 (신규 검사) |
| 보고서 검증 | 31/31 | **33/33** | +2 (R32 자리표시자, R33 테스트 수) |
| 재현성 | 32/32 | **38/38** | +6 (분자 근거 산출물) |
| 제출 점검 | 13/13 | 13/13 | 유지 |
| 보고서 쪽수 | 20쪽 | **19쪽** | 상한 내 |
| 본문 글자 크기 | 11 pt | 11 pt | 유지 |

`report/report.docx`와 `report/report.pdf`는 본문 재생성으로 **의도적으로
변경**되었다. 변경 사유는 요구사항 3번 분석 결과의 추가이며,
수치는 모두 `report/evidence/report_evidence.json`에서 읽었다.

### 이번 단계에서 바로잡은 사실 오류

| 오류 | 영향 | 상태 |
|---|---|---|
| CES1 → 메탈로티오네인-2 오매핑 (A-054) | 대사 경로 2건이 무관한 경로였음 | 수정, 기각 후보 기록 |
| assay 표적 종·역가 유형 소실 (A-055) | 5개 종이 구분 없이 섞여 있었음 | 원본에서 복구 |
| 평가 패키지의 `20/20 regression tests` 고정값 | 본문에 틀린 수치로 전사됨 | 실제 수에서 계산하도록 변경, R33 추가 |
| `[[figure_name]]` 자리표시자 누출 | 본문에 노출될 뻔함 | 제거, R32 추가 |
| `--auto --dir` 조합의 무응답 (A-056) | 2개 절이 900초 타임아웃 | 플래그 제거로 해소 |
