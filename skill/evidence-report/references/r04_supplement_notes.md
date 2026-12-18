# 보완 분석 참고 수치 (이 프로젝트 고유)

SKILL.md는 범용 절차만 담는다. 이 파일은 **현재 프로젝트의 실제 수치**를
기록한다. 수치가 필요할 때는 여기가 아니라 아래 산출물을 직접 읽는 것이 원칙이며,
이 문서는 맥락 설명용이다.

| 내용 | 값 | 산출물 |
|---|---|---|
| 허가사항 기재 상호작용 분류 | 9종 | `experiment/tables/r04_source_comparison.csv` |
| 원저 논문까지 추적 가능 | 7종 | 같은 파일 |
| 추적 불가 | 2종 (쿠마린계 항응고제, 위산도 조절제) | 같은 파일 |
| 제품별 기재 범위 | 2~7종, 9종 전부 기재한 제품 0개 | `experiment/tables/r04_label_coverage.csv` |
| 라벨 강조도 대 문헌 추적 | MAO 저해제는 12/12 제품 금기 기재, 원저 1건 | 같은 파일 |
| 매칭 규칙 정정 | 오탐 283건 제거, 등급 변화 0건 | `experiment/tables/r04_matching_correction.csv` |
| 분자 기전 확인 | 7/9종, 2종은 `mechanism_not_established` | `experiment/tables/documented_interaction_evidence.csv` |
| 대사·신경계 공통 노드 | 구조적 4개 수준 0, 약물유전체 표현형 1 (CYP2D6) | `experiment/tables/molecular_overlap.csv` |
| 요구사항 판정 | 공식 요구사항 3번 FULFILLED, 자체 목표 R04 NOT_FULFILLED | `experiment/validation/requirement_assessment.json` |

**주의**: 위 수치는 작성 시점의 값이다. 보고서에 쓸 때는 반드시
`report/evidence/report_evidence.json`에서 다시 읽는다.
