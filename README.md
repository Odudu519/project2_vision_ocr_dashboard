# Project 2: 멀티모달 OCR 분석 대시보드 프로젝트

본 프로젝트는 영수증(Receipts) 및 수기 설문지(Surveys) 이미지 데이터를 기반으로, OpenCV 전처리, 멀티모달 OCR 추출, 원본 정답 대비 품질 평가, 결측치 자동 보간, 그리고 임원 보고용 Streamlit 대시보드를 제공하는 엔드투엔드 데이터 파이프라인 실습 프로젝트입니다.

---

## 📁 디렉토리 구조

```
project2_vision_ocr_dashboard/
├── data/
│   ├── source_structured/          # 원본 정답 데이터 (CSV, XLSX, JSONL, Schema)
│   ├── input_images/               # 원본 입력 이미지 (receipts 3장, surveys 120장)
│   ├── ocr/                        # OCR 추출 결과 및 OpenCV 전처리 이미지
│   │   ├── preprocessed_images/    # 전처리 완료 이미지 123장
│   │   └── ocr_extracted_raw.csv   # 원시 OCR 추출 결과 (240건)
│   └── processed/                  # 비즈니스 룰 보간 완료 정제 데이터셋
│       ├── ocr_cleaned_dataset.xlsx
│       └── ocr_cleaned_dataset.csv
├── reports/                        # 단계별 무결성 및 품질 평가 보고서
│   ├── data_image_validation_report.txt  # 이미지 매칭 검증 결과
│   ├── ocr_quality_report.xlsx           # OCR 품질 비교 평가 엑셀
│   └── ocr_quality_summary.txt           # OCR 품질 요약 텍스트
├── scripts/                        # 독립 실행 가능한 파이프라인 모듈
│   ├── validate_images.py          # [Step 1] 데이터-이미지 매칭 검증
│   ├── ocr_processor.py            # [Step 2] OpenCV 전처리 및 OCR 추출
│   ├── evaluate_quality.py         # [Step 3] OCR vs 정답 품질 평가
│   └── clean_and_impute.py         # [Step 4] 결측치 탐지 및 보간
├── app/
│   └── vision_dashboard.py         # [Streamlit] 임원 보고용 멀티모달 대시보드
├── run_pipeline.py                 # 전체 파이프라인 일괄 실행기 (One-Click)
└── requirements.txt                # 필수 라이브러리 목록
```

---

## 🚀 실행 가이드

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 전체 데이터 파이프라인 일괄 실행
```bash
python run_pipeline.py
```
> 검증(`validate_images.py`) → 전처리/OCR(`ocr_processor.py`) → 품질평가(`evaluate_quality.py`) → 결측치보간(`clean_and_impute.py`) 순으로 20초 이내에 자동 실행됩니다.

### 3. Streamlit 대시보드 실행
```bash
streamlit run app/vision_dashboard.py
```
브라우저에서 `http://localhost:8501`로 접속하여 임원 보고용 멀티모달 대시보드를 확인할 수 있습니다.
