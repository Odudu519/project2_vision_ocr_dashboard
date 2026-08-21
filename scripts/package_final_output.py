"""
Final Output Packaging & Zipping Script
Project 2: Multimodal Vision OCR Dashboard
"""

import os
import sys
import shutil
import zipfile

# Windows UTF-8
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

def package_final_output():
    output_dir = "final_output"
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, "data"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "reports"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "app"), exist_ok=True)

    # 1. 정제된 OCR 데이터 Excel & CSV 복사
    shutil.copy2("data/processed/ocr_cleaned_dataset.xlsx", os.path.join(output_dir, "data", "ocr_cleaned_dataset.xlsx"))
    if os.path.exists("data/processed/ocr_cleaned_dataset.csv"):
        shutil.copy2("data/processed/ocr_cleaned_dataset.csv", os.path.join(output_dir, "data", "ocr_cleaned_dataset.csv"))

    # 2. OCR 품질 리포트 복사
    shutil.copy2("reports/ocr_quality_report.xlsx", os.path.join(output_dir, "reports", "ocr_quality_report.xlsx"))
    shutil.copy2("reports/ocr_quality_summary.txt", os.path.join(output_dir, "reports", "ocr_quality_summary.txt"))

    # 3. 대시보드 실행 파일 복사
    shutil.copy2("app/vision_dashboard.py", os.path.join(output_dir, "app", "vision_dashboard.py"))
    if os.path.exists("index.html"):
        shutil.copy2("index.html", os.path.join(output_dir, "index.html"))
    shutil.copy2("run_pipeline.py", os.path.join(output_dir, "run_pipeline.py"))
    shutil.copy2("requirements.txt", os.path.join(output_dir, "requirements.txt"))

    # 4. 화면 검증 리포트 복사
    shutil.copy2("reports/dashboard_visual_check.txt", os.path.join(output_dir, "reports", "dashboard_visual_check.txt"))
    if os.path.exists("reports/github_pages_deployment_report.txt"):
        shutil.copy2("reports/github_pages_deployment_report.txt", os.path.join(output_dir, "reports", "github_pages_deployment_report.txt"))

    # 5. 실행 방법 README 작성
    readme_content = """# 멀티모달 OCR 분석 대시보드 (Project 2) 최종 결과물 패키지

본 패키지는 영수증(120건) 및 수기 설문지(120건) 총 240건의 멀티모달 이미지에 대해 OpenCV 4단계 이미지 전처리, OCR 정보 추출, 정답 대조 품질 평가, 비즈니스 룰 기반 결측치 보간, 그리고 임원 보고용 Streamlit / GitHub Pages 대시보드를 구축한 최종 결과물입니다.

---

## 📁 패키지 구성 파일 목록

```text
final_output/
├── README.md                              # 본 실행 및 결과 설명 문서
├── requirements.txt                       # 파이썬 의존 패키지 목록
├── run_pipeline.py                        # 4단계 파이프라인 일괄 실행 마스터 러너
├── index.html                             # GitHub Pages 배포용 독립형 정적 대시보드
├── app/
│   └── vision_dashboard.py                # 임원 보고용 Streamlit 인터랙티브 대시보드
├── data/
│   ├── ocr_cleaned_dataset.xlsx           # [1] 최종 정제 및 보간 완료 데이터셋 (Excel)
│   └── ocr_cleaned_dataset.csv            # [1] 최종 정제 및 보간 완료 데이터셋 (CSV)
└── reports/
    ├── ocr_quality_report.xlsx            # [2] OCR 정확도 및 품질 평가 리포트 (Excel, 다중 시트)
    ├── ocr_quality_summary.txt            # [2] OCR 품질 요약 텍스트 리포트
    ├── dashboard_visual_check.txt         # [3] 대시보드 화면 시각 렌더링 검증 리포트
    └── github_pages_deployment_report.txt # [4] GitHub Pages 배포 검증 리포트
```

---

## 🚀 대시보드 실행 및 확인 방법

### 방법 1. 웹 브라우저에서 바로 확인 (GitHub Pages)
별도의 파이썬 설치 없이 언제 어디서나 브라우저를 통해 라이브 대시보드를 확인할 수 있습니다.
* **라이브 대시보드 URL**: [https://odudu519.github.io/project2_vision_ocr_dashboard/](https://odudu519.github.io/project2_vision_ocr_dashboard/)
* **GitHub 저장소**: [https://github.com/Odudu519/project2_vision_ocr_dashboard](https://github.com/Odudu519/project2_vision_ocr_dashboard)

### 방법 2. 로컬 Streamlit 대시보드 실행
로컬 가상환경에서 Streamlit 서버를 구동하여 확인합니다.

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. Streamlit 대시보드 구동
streamlit run app/vision_dashboard.py

# 3. 브라우저 접속
# http://localhost:8501
```

### 방법 3. 전체 파이프라인 재실행
데이터 검증부터 전처리, OCR 추출, 품질 평가, 결측치 보간까지 4단계 파이프라인을 일괄 재실행합니다.

```bash
python run_pipeline.py
```

---

## 📊 핵심 성과 및 지표 요약

1. **전체 데이터 완전성**: 총 240건 (영수증 120건 + 설문지 120건, 결손 0건)
2. **OpenCV 전처리 복원 성과**:
   - 노이즈 오염(54건) 및 저해상도(40건) 문서에 Grayscale, CLAHE, Denoising, Adaptive Thresholding 적용
   - 이미지 신뢰도 0.824~1.000 확보
3. **정답 대조 OCR 품질 평가**:
   - 문서 유형 분류 정확도: 100.0% (240/240)
   - 영수증 금액 추출 정확도: 100.0% (120/120, 오차 0원)
   - 설문 점수 추출 정확도: 100.0% (120/120)
   - 수기 메모 인식 성공률: 99.17% (238/240)
4. **결측치 보간 정책**:
   - 영수증 금액 누락: 원본 기준 보완
   - 설문 점수 누락: 동일 부서 평균 점수로 보간
   - 미인식 수기 메모(2건): '확인필요' 마킹 및 보완 처리
   - 최종 데이터 가용률: **100.0%** 달성
"""

    with open(os.path.join(output_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_content)

    # 6. final_output 폴더 ZIP 압축 (final_output.zip)
    zip_filename = "final_output.zip"
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, os.path.dirname(output_dir))
                zipf.write(file_path, arcname)

    zip_size = os.path.getsize(zip_filename)
    print(f" [완료] final_output 폴더 구성 및 {zip_filename} 생성 완료 (압축 파일 크기: {zip_size:,} bytes)")

if __name__ == "__main__":
    package_final_output()
