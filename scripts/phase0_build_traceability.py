# -*- coding: utf-8 -*-
import csv, sys
from pathlib import Path

OUT = Path(sys.argv[1])
COLS = ["requirement_id","source_document","source_section","requirement_description",
        "requirement_type","grading_criterion","official_points","planned_implementation",
        "planned_phase","expected_artifact","verification_method","current_status",
        "unresolved_issue","limitations"]

R = [
 ("G01","정식 공지 배점","Criterion 1","연구 질문에 유의미한 정보를 얼마나 다양한 DB에서 확보했는가. DB 개수 자체가 목표가 아니며 각 DB의 역할/추출 정보/실제 레코드 수/연구 기여를 기록","MANDATORY","G01","20",
  "Track A/B/C로 DB를 역할별 배치. DB별 연구 질문과 실제 확보 레코드 수를 registry에 기록","2,3,4,5",
  "config/database_registry.csv; data/raw/**; experiment/tables/table_db_coverage.csv",
  "DB별 실제 응답과 레코드 수를 수집 로그와 대조","PLANNED","",
  "Phase 0에서는 외부 DB 미조회. 모든 access_status=NOT_TESTED"),

 ("G02","정식 공지 배점","Criterion 2","서로 다른 DB 정보를 어떤 식별자와 기준으로 연결했는지. CID/InChIKey/ChEMBL ID/NCBI Gene ID/UniProt ID/Pathway ID/rsID/PMID/DOI 연결 검증. 종·조직·조건·단위·방향성 구분","MANDATORY","G02","20",
  "식별자 표준화 후 entity_mapping.csv 작성. 매칭 성공/실패를 unmatched_records.csv로 분리","6",
  "data/integrated/entity_mapping.csv; data/integrated/unmatched_records.csv; experiment/figures/fig_identifier_mapping.png",
  "매핑 행별 출처 확인 + 통합 전후 레코드 수 대조 + 자동 테스트","PLANNED","",
  "식별자 불일치 자료는 임의 병합하지 않고 미확정으로 분리"),

 ("G03","정식 공지 배점","Criterion 3","Matplotlib으로 실제 분석 결과를 그림과 표로 표현. 글의 양을 줄이고 정보 전달력 우선. 모든 수치와 그림은 재현 가능해야 함","MANDATORY","G03","20",
  "분석 스크립트가 figures/와 tables/를 생성. 장식용 그래프 배제","7,8,9,10,11,12",
  "experiment/figures/*.png; experiment/tables/*.csv; experiment/analysis/*.py",
  "스크립트 재실행 후 산출물 체크섬·수정시각 확인, 그림 수치와 표 수치 일치 검증","PLANNED","",
  "데이터 부족으로 의미 있는 분석이 불가하면 그림을 생략하고 이유를 기록"),

 ("G04","정식 공지 배점","Criterion 4","Solar Pro4가 skill/experiment/data를 이용해 영문 보고서를 작성. 재생성 시 주요 수치/근거 방향/가설 판단/핵심 결론/필수 항목이 유지되어야 함. 문장 완전 일치는 불요","MANDATORY","G04","20",
  "SKILL.md에 근거 점검 게이트와 판단 규칙을 명문화하고 OpenCode에서 Solar Pro4로 생성","14,15",
  "skill/evidence-report/SKILL.md; report/; docs/report_generation_log.md",
  "동일 입력으로 재생성 후 핵심 결론 재현 기준 대조","PLANNED",
  "Solar Pro4 실제 접근 가능 여부 미확인","Phase 0에서 모델 접근성 검증 안 함"),

 ("G05","정식 공지 배점","Criterion 5","추가 점수: 정신질환 연관성 분석, 개인별 부작용 차이 분석, 동점 시 보고서 분량이 적으면 가산점","BONUS","G05","20",
  "Phase 11/12에서 실제 데이터 기반 분석 수행. 내부 목표 분량 14-16쪽","11,12,14",
  "experiment/analysis/psychiatric_relevance.py; experiment/analysis/interindividual_variability.py",
  "실제 확보 데이터 기반 여부 확인. 미수행 항목은 미수행으로 표기","PLANNED",
  "세부 배점 미제공","세부 배점을 임의로 만들지 않음"),

 ("R01","정식 공지","수행내용 1","교수님 제공 화학물질 목록 기준으로 여러 DB에서 Assay/유전자/단백질/Pathway 관련 정보 수집","MANDATORY","G01","",
  "Track A 수집: PubChem, ChEMBL, UniProt, NCBI Gene, Reactome, KEGG, IUPHAR","3",
  "data/raw/chemical/*; data/processed/compound_info.csv; pharmacology.csv; assay_evidence.csv",
  "행별 source_url+retrieved 존재 확인, 식별자 검증","PLANNED","",
  "실제 수록량은 Phase 2 feasibility 결과에 따름"),

 ("R02","정식 공지","수행내용 2","신경독성/신경 질환/신경계 부작용/정신 질환 기준으로 관련 유전자/단백질/Pathway 정보 수집","MANDATORY","G01","",
  "Track B 수집: Open Targets, CTD, NCBI Gene, UniProt, Reactome, STRING","4",
  "data/raw/disease/*; data/processed/disease_evidence.csv; gene_annotations.csv",
  "질환 식별자 표준화 및 근거 유형 기록","PLANNED","",
  "질환·이상반응 용어는 Phase 1에서 사전 정의 후 확정"),

 ("R03","정식 공지","수행내용 3","약물 대사 및 신경계 부작용 관련 생물학적 근거와 혼합 독성에 관한 기존 연구 분석","MANDATORY","G02","",
  "기존에 발표된 상호작용의 공식 안전성 근거와 원저 논문 대조. 새 조합 탐색은 하지 않음","9",
  "data/processed/clinical_safety_evidence.csv; experiment/analysis/safety_evidence_review.py",
  "공식 자료와 원저 논문 대조, 관찰과 기전 설명 구분, 반례 기록","PLANNED",
  "Issue 01과 연결","안전 범위에 따라 기존 보고 상호작용으로 한정"),

 ("R04","정식 공지 + 예제 SKILL","수행내용 3 / SKILL 필수 3","최종 조합과 상호작용이 높다고 본 이유를 공통 노드 수/연결 근거/반례/한계와 함께 제시","AMBIGUOUS","G02","",
  "기존 보고 상호작용의 안전성 근거 평가 및 이상반응 예방 가설로 대체 수행","9",
  "docs/requirements_analysis.md Issue 01; experiment/analysis/safety_evidence_review.py",
  "대안 수행 결과를 기록하되 충족 처리하지 않음","REQUIRES_CLARIFICATION",
  "안전 범위상 새 조합 탐색 불가. 대안이 요구사항을 충족하는지 교수님 확인 필요",
  "공통 노드 중복만으로 상승작용을 주장하지 않음. 혼합 관측 근거 없으면 상가/상승/길항 미확정"),

 ("R05","정식 공지 + 예제 SKILL","수행내용 5 / SKILL 필수 4","DB 밖의 논문 및 공신력 있는 기관 자료 추가 수집. 저자/연도/URL 필수. 블로그·출처 불명 금지","MANDATORY","G01","",
  "PubMed 기반 문헌 수집 + DailyMed/공식 가이드라인. PMID/DOI 검증","5,9",
  "data/processed/literature_screening.csv; study_metadata.csv",
  "PMID/DOI 실재 확인, 제목 대조, 원저와 리뷰 구분","PLANNED","",
  "확보하지 못한 원문의 통계 수치는 생성하지 않음"),

 ("R06","정식 공지 + 예제 SKILL","experiment 요구 / SKILL 필수 5","실제 시도/실수/배운 점/개선 결과를 표로 기록. 완료와 예정 구분","MANDATORY","G03","",
  "전 Phase에서 attempt_log.md를 지속 갱신","0-15",
  "experiment/attempt_log.md",
  "실제 수행한 시도만 기재했는지 확인","IN_PROGRESS","",
  "보고서용 오류 사례를 만들기 위해 가상의 실패를 생성하지 않음"),

 ("R07","정식 공지","최종 제출물","최종 보고서는 영문으로 작성","MANDATORY","G04","",
  "Solar Pro4가 영문으로 생성. SKILL.md에 영문 규칙 명시","14",
  "report/","보고서 언어 확인","PLANNED","",
  "SKILL.md/문서/주석은 국영문 혼용 가능"),

 ("R08","정식 공지","최종 제출물","보고서 최대 20쪽, DOCX 또는 PDF","MANDATORY","G04","",
  "20쪽 상한 준수. 내부 목표 14-16쪽","14",
  "report/","생성 보고서 페이지 수 측정","PLANNED","",
  "14-16쪽은 내부 목표이며 교수님 지정 분량이 아님. 필수 내용 삭제로 분량을 줄이지 않음"),

 ("R09","정식 공지 + 예제 SKILL","수행내용 4 / SKILL 필수 6","수집 데이터를 Matplotlib으로 시각화하고 DB 간 연관성을 분석·시각화","MANDATORY","G03","",
  "분석 스크립트가 Matplotlib 그림 생성. 관찰 관계와 추론 관계를 선 종류로 구분","7-12",
  "experiment/figures/*.png",
  "그림의 모든 수치를 분석 산출물과 대조","PLANNED","",
  "그림 개수를 늘리기 위한 중복 시각화를 만들지 않음"),

 ("R10","정식 공지","Solar Pro4 필수","최종 보고서 본문 작성 모델은 반드시 Solar Pro4","MANDATORY","G04","",
  "OpenCode에서 Solar Pro4 실행. 실행 환경/모델명/일시/입력 버전/페이지 수를 증빙으로 기록","14",
  "docs/report_generation_log.md",
  "모델명 확인 가능한 실행 기록 보존","PLANNED",
  "Solar Pro4 접근 가능 여부 미확인",
  "모델명을 확인할 수 없으면 Solar Pro4 사용으로 기록하지 않음"),

 ("R11","정식 공지 + 예제 README","보고서 품질 / README","문체·분량·결론 문제는 본문 직접 수정이 아니라 SKILL.md 또는 생성 코드 수정 후 재생성으로 해결","MANDATORY","G04","",
  "SKILL.md에 문체/분량 규칙을 두고 재생성 절차를 문서화","14,15",
  "skill/evidence-report/SKILL.md",
  "본문 직접 수정 이력이 없는지 확인","PLANNED","",""),

 ("R12","정식 공지 + 예제 README","최종 제출물 / 재현하기","GitHub 저장소 제출. 채점자가 링크를 코딩 에이전트에 전달해 보고서가 재현되는지 테스트","MANDATORY","G04","",
  "로컬 git 저장소 초기화 완료. 원격 저장소 생성/push는 사용자 승인 후","0,15",
  ".git/; README.md",
  "새 환경에서 재실행 및 재생성 확인","IN_PROGRESS",
  "원격 저장소 생성·push는 사용자 승인 필요",
  "교수님 제공 원본은 재배포 권한 미확인으로 git 추적 제외. Phase 15에서 로컬 자료 비의존 재현 전략 수립 필요"),

 ("B01","정식 공지 배점","Criterion 5","정신질환과의 연관성 분석","BONUS","G05","",
  "ADHD 및 관련 정신질환의 유전자/단백질/경로/임상 연구 근거를 실제 데이터로 분석","11",
  "experiment/analysis/psychiatric_relevance.py; experiment/tables/",
  "출처가 확인된 관계와 연구 결과 기반인지 확인","PLANNED","",
  "ADHD 치료제라는 사실만으로 완료 처리하지 않음"),

 ("B02","정식 공지 배점","Criterion 5","개인별 부작용 차이 분석","BONUS","G05","",
  "약물유전체학 연구에서 보고된 개인차 근거의 일관성·일반화 가능성·독립 재현성 평가","12",
  "experiment/analysis/interindividual_variability.py; data/processed/pgx_evidence.csv",
  "연구 집단/표본 수/평가 방식/설계 차이 확인","PLANNED","",
  "환자 단위 데이터 부재 시 개인별 예측 모델 개발을 주장하지 않음. 연구 존재만으로 완료 처리하지 않음"),

 ("B03","정식 공지 배점","Criterion 5","동일 점수인 경우 보고서 분량이 더 적으면 가산점","BONUS","G05","",
  "내부 목표 14-16쪽으로 간결하게 작성. 표·그림 우선","14",
  "report/","페이지 수 측정","PLANNED","",
  "필수 분석 내용을 삭제하여 분량만 줄이지 않음"),
]

with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(COLS)
    for row in R:
        assert len(row) == len(COLS), (row[0], len(row))
        w.writerow(row)
print(f"wrote {OUT} rows={len(R)}")
