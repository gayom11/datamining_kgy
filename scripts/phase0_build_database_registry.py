# -*- coding: utf-8 -*-
import csv, sys
from pathlib import Path

OUT = Path(sys.argv[1])
COLS = ["db_id","database_name","official_url","research_track","research_question",
        "intended_record_type","expected_identifier","planned_collection_method",
        "planned_phase","required_or_optional","access_status","license_redistribution",
        "known_limitations","actual_collection_status"]

NT = "NOT_TESTED"
NC = "NOT_COLLECTED"

R = [
 ("DB01","INCB Green List 36th ed.","https://www.incb.org/incb/en/psychotropics/green-list.html","A",
  "RQ1: 연구 대상의 국제통제 지위와 원문 식별정보","Control listing row (IDS code, schedule, CAS, chemical name)",
  "IDS Code; CAS","교수님 제공 PDF/Excel 로컬 파싱 (pypdf, openpyxl)","0",
  "REQUIRED","VERIFIED_LOCAL","INCB 공식 간행물; 원본 재배포 대신 공식 URL 기록",
  "행 수는 고유 화합물 수가 아님; PDF 파싱 page 값이 인쇄 쪽번호와 다를 수 있음","COLLECTED"),

 ("DB02","PubChem (PUG REST / PUG View)","https://pubchem.ncbi.nlm.nih.gov/","A",
  "RQ1,RQ2: 화학 식별정보 독립 검증 및 BioAssay 메타데이터","Compound record; BioAssay summary",
  "CID; InChIKey","PUG REST /compound/cid/property, /assaysummary (범위 제한 조회)","2,3",
  "REQUIRED",NT,"NLM 공개 데이터; 이용 정책 준수",
  "Assay 품질이 균일하지 않음; 활성 수치의 종·조건 확인 필요",NC),

 ("DB03","ChEMBL","https://www.ebi.ac.uk/chembl/","A",
  "RQ2: 큐레이션된 약리학적 활성 및 표적 관계","Activity record; target record",
  "ChEMBL ID; UniProt accession","ChEMBL REST API (molecule, activity, target)","2,3",
  "REQUIRED",NT,"CC BY-SA 3.0 (확인 필요)",
  "활성값의 assay 조건 이질성; 동일 논문 기반 복수 활성 레코드 존재 가능",NC),

 ("DB04","UniProt","https://www.uniprot.org/","A,B",
  "RQ2,RQ4: 단백질 식별자 표준화 및 기능 주석","Protein entry",
  "UniProt accession","UniProt REST API (범위: 확보된 표적만)","2,3,6",
  "REQUIRED",NT,"CC BY 4.0 (확인 필요)",
  "isoform/종 구분 필요; reviewed(Swiss-Prot) 여부 확인 필요",NC),

 ("DB05","NCBI Gene","https://www.ncbi.nlm.nih.gov/gene/","A,B",
  "RQ2,RQ3,RQ4: 유전자 식별자 표준화","Gene record",
  "NCBI Gene ID; HGNC symbol","E-utilities (esearch/esummary), 범위 제한","2,3,4,6",
  "REQUIRED",NT,"NLM 공개 데이터; E-utilities rate limit 준수",
  "유전자 심볼 동의어/구명칭 혼재; 종 구분 필요",NC),

 ("DB06","Reactome","https://reactome.org/","A,B",
  "RQ2,RQ3: 생물학적 경로 주석","Pathway; pathway participant",
  "Reactome Stable ID","ContentService REST (유전자/단백질 기반 조회)","2,3,4",
  "REQUIRED",NT,"CC BY 4.0 (확인 필요)",
  "경로 소속은 기능적 근접성이며 인과관계가 아님",NC),

 ("DB07","ClinPGx (PharmGKB 계열 약물유전체 지식베이스)","https://www.clinpgx.org/","C",
  "RQ5,RQ6: 약물유전체학 변이-표현형 근거 및 근거 등급","Variant annotation; clinical annotation",
  "rsID; PMID","공식 다운로드/API (methylphenidate 범위로 한정)","2,5",
  "REQUIRED",NT,"비상업적 이용 조건 확인 필요 (재배포 제한 가능)",
  "근거 등급 체계가 연구 설계 차이를 완전히 반영하지 않음; 동일 논문 기반 복수 주석 존재",NC),

 ("DB08","PubMed","https://pubmed.ncbi.nlm.nih.gov/","B,C",
  "RQ5,RQ6,RQ7,RQ8: 원저 논문 메타데이터 및 연구 집단 정보","Citation record (PMID, title, journal, year, type)",
  "PMID; DOI","E-utilities esearch/efetch, 사전 정의 검색식","2,5",
  "REQUIRED",NT,"초록/메타데이터 공개; 전문은 출판사 권리",
  "초록만으로는 표본 수·보정 여부 확인이 불가한 경우 있음 → '수치 미확인' 태깅",NC),

 ("DB09","DailyMed","https://dailymed.nlm.nih.gov/","B,C",
  "RQ3,RQ9: 공식 허가사항의 경고·이상반응·상호작용 기재","SPL label section",
  "SetID; NDC","DailyMed REST API (methylphenidate 제품 한정)","2,5,9",
  "REQUIRED",NT,"NLM 공개 데이터",
  "미국 라벨 기준이며 타국 허가사항과 다를 수 있음; 라벨은 근거의 요약이지 원저가 아님",NC),

 ("DB10","Open Targets Platform","https://platform.opentargets.org/","B",
  "RQ3,RQ4: 질환-유전자 연관 근거 및 근거 유형별 점수","Target-disease association evidence",
  "Ensembl Gene ID; EFO/MONDO ID","GraphQL API (대상 질환 한정)","2,4",
  "REQUIRED",NT,"CC0 / CC BY (데이터소스별 상이, 확인 필요)",
  "association score는 근거 집계값이며 효과 크기가 아님; 구성 근거의 독립성 별도 확인 필요",NC),

 ("DB11","CTD (Comparative Toxicogenomics Database)","https://ctdbase.org/","B",
  "RQ3: 화학물질-유전자-질환 큐레이션 관계","Chemical-gene / chemical-disease interaction",
  "CAS; MeSH ID; NCBI Gene ID","배치 쿼리 다운로드 (대상 물질/질환 한정)","2,4",
  "OPTIONAL",NT,"학술 이용 무료; 재배포 조건 확인 필요",
  "inferred 관계와 curated 관계를 반드시 구분해야 함",NC),

 ("DB12","dbSNP","https://www.ncbi.nlm.nih.gov/snp/","C",
  "RQ5,RQ6: 유전 변이 식별자 표준화","Variant record",
  "rsID","E-utilities (확보된 rsID 한정)","2,5,6",
  "OPTIONAL",NT,"NLM 공개 데이터",
  "rsID 병합/폐기 이력 확인 필요",NC),

 ("DB13","Ensembl","https://www.ensembl.org/","B,C",
  "RQ4: Ensembl Gene ID ↔ NCBI Gene ID 교차 매핑","Gene/transcript record",
  "Ensembl Gene ID","REST API (매핑 목적 한정)","2,6",
  "OPTIONAL",NT,"공개 데이터 (Apache 2.0 계열)",
  "assembly/release 버전 명시 필요",NC),

 ("DB14","KEGG","https://www.kegg.jp/","A,B",
  "RQ2,RQ3: 대사·신호 경로 주석 (Reactome 보완)","Pathway; drug entry",
  "KEGG Pathway ID; KEGG Drug ID","KEGG REST (조회 범위 한정)","2,3",
  "OPTIONAL",NT,"학술 이용 가능하나 **재배포 제한**; 데이터 재배포 전 반드시 확인",
  "재배포 제한으로 raw 저장 범위 제한 가능 → 식별자와 요약만 저장 검토",NC),

 ("DB15","STRING","https://string-db.org/","B",
  "RQ4: 단백질-단백질 상호작용 맥락","PPI edge with confidence score",
  "UniProt accession; STRING ID","REST API (확보된 단백질 한정)","2,4",
  "OPTIONAL",NT,"CC BY 4.0 (확인 필요)",
  "예측 기반 엣지 다수 → 실험 근거 채널과 예측 채널을 반드시 분리; Priority 3",NC),

 ("DB16","openFDA FAERS","https://open.fda.gov/data/faers/","C",
  "RQ5: 이상사례 보고의 기술통계","Adverse event report (aggregated counts)",
  "Report ID; MedDRA PT","openFDA API (집계 쿼리만)","2,5",
  "OPTIONAL",NT,"공개 데이터",
  "**보고 빈도는 발생률이 아님**; 보고 편향·중복 보고 존재; 유전자 정보와 환자 단위 연결 금지",NC),

 ("DB17","IUPHAR/BPS Guide to PHARMACOLOGY","https://www.guidetopharmacology.org/","A",
  "RQ2: 전문가 큐레이션 표적-리간드 관계","Ligand-target interaction",
  "GtoPdb Ligand ID; UniProt accession","REST API / 다운로드 (대상 리간드 한정)","2,3",
  "OPTIONAL",NT,"CC BY-SA 4.0 (확인 필요)",
  "수록 범위가 선별적이며 모든 표적을 포함하지 않음",NC),

 ("DB18","gnomAD","https://gnomad.broadinstitute.org/","C",
  "RQ8: 변이의 집단별 대립유전자 빈도 맥락","Allele frequency by population",
  "rsID; variant ID","GraphQL API (확보된 변이 한정)","5,12",
  "OPTIONAL",NT,"공개 데이터 (ODbL 계열, 확인 필요)",
  "집단 빈도는 임상 효과 크기가 아님; Priority 3 선택적 확장",NC),

 ("DB19","NCBI BioProject","https://www.ncbi.nlm.nih.gov/bioproject/","C",
  "RQ6: 연구 집단 중복 가능성 확인을 위한 프로젝트 메타데이터","BioProject record",
  "BioProject accession","E-utilities (필요 시)","10,12",
  "OPTIONAL",NT,"NLM 공개 데이터",
  "모든 약물유전체 연구가 BioProject에 등록되어 있지는 않음; Priority 3",NC),
]

with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(COLS)
    for row in R:
        assert len(row) == len(COLS), (row[0], len(row), len(COLS))
        w.writerow(row)
print(f"wrote {OUT} rows={len(R)}")
