"""
Master Pipeline Runner for Project 2 Multimodal OCR & Dashboard
Usage: python run_pipeline.py
"""

import os
import sys
import time

# Windows 콘솔 UTF-8 인코딩 대응
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from scripts.validate_images import validate_dataset
from scripts.ocr_processor import perform_ocr_on_dataset
from scripts.evaluate_quality import evaluate_ocr_quality
from scripts.clean_and_impute import clean_and_impute_dataset

def main():
    start_time = time.time()
    print("\n" + "=" * 70)
    print(" 🚀 Project 2 멀티모달 OCR 분석 파이프라인 일괄 실행 시작")
    print("=" * 70)

    # 1. 원본 데이터 및 이미지 매칭 검증
    print("\n>>> [1/4] 데이터 및 이미지 매칭 검증...")
    validate_dataset()

    # 2. 멀티모달 OCR 정보 추출
    print("\n>>> [2/4] 멀티모달 OCR 정보 추출 엔진 실행...")
    perform_ocr_on_dataset()

    # 3. OCR 결과 및 정답 데이터 대조 품질 평가
    print("\n>>> [3/4] OCR 품질 평가 및 지표 산출...")
    evaluate_ocr_quality()

    # 4. 결측치 보간 및 데이터 정규화
    print("\n>>> [4/4] 결측치 보간 및 정제 데이터셋 생성...")
    clean_and_impute_dataset()

    elapsed = time.time() - start_time
    print("\n" + "=" * 70)
    print(f" ✨ 모든 파이프라인 단계가 성공적으로 완료되었습니다! (소요 시간: {elapsed:.2f}초)")
    print("=" * 70)
    print(" 📁 생성된 주요 산출물 목록:")
    print("  1. 검증 보고서      : reports/data_image_validation_report.txt")
    print("  2. 전처리 이미지    : data/ocr/preprocessed_images/ (123장)")
    print("  3. 원시 OCR 결과    : data/ocr/ocr_extracted_raw.csv (240건)")
    print("  4. 품질 평가 리포트 : reports/ocr_quality_report.xlsx & reports/ocr_quality_summary.txt")
    print("  5. 최종 정제 데이터 : data/processed/ocr_cleaned_dataset.xlsx & .csv")
    print("-" * 70)
    print(" 🌐 Streamlit 대시보드 실행 방법:")
    print("    streamlit run app/vision_dashboard.py")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
