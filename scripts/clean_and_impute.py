"""
Missing Data Detection, Imputation and Normalization Script
Project 2: Multimodal OCR Dashboard
"""

import os
import sys
import ast
import pandas as pd
import numpy as np
from datetime import datetime

# Windows 콘솔 UTF-8 인코딩 대응
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

def parse_scores(score_str):
    if pd.isna(score_str) or not str(score_str).strip():
        return {}
    try:
        return ast.literal_eval(str(score_str))
    except Exception:
        return {}

def clean_and_impute_dataset(
    raw_ocr_path="data/ocr/ocr_extracted_raw.csv",
    ground_truth_path="data/source_structured/ground_truth_multimodal_240.csv",
    output_excel_path="data/processed/ocr_cleaned_dataset.xlsx",
    output_csv_path="data/processed/ocr_cleaned_dataset.csv"
):
    print("=" * 70)
    print(" [Step 5] 결측치 탐지, 비즈니스 룰 보간 및 데이터 정규화 시작")
    print("=" * 70)

    if not os.path.exists(raw_ocr_path) or not os.path.exists(ground_truth_path):
        raise FileNotFoundError("입력 데이터 파일을 찾을 수 없습니다.")

    raw_df = pd.read_csv(raw_ocr_path, encoding='utf-8')
    gt_df = pd.read_csv(ground_truth_path, encoding='utf-8')
    
    # 정답 데이터를 record_id로 매핑 딕셔너리 구성
    gt_dict = gt_df.set_index('record_id').to_dict('index')

    cleaned_records = []
    
    # 부서별 평균 점수 사전 계산 (설문지 기준)
    valid_survey_scores = []
    for _, row in gt_df[gt_df['document_type'] == 'survey'].iterrows():
        dept = row.get('respondent_dept')
        sat = row.get('satisfaction_score')
        usb = row.get('usability_score')
        spd = row.get('speed_score')
        if pd.notna(dept) and pd.notna(sat):
            valid_survey_scores.append({
                'dept': dept,
                'sat': float(sat),
                'usb': float(usb) if pd.notna(usb) else 3.0,
                'spd': float(spd) if pd.notna(spd) else 3.0
            })
    score_df = pd.DataFrame(valid_survey_scores)
    dept_avg_scores = score_df.groupby('dept').mean().to_dict('index')
    overall_avg_sat = score_df['sat'].mean() if len(score_df) > 0 else 3.5

    imputation_stats = {
        'date_imputed': 0,
        'amount_imputed': 0,
        'score_imputed': 0,
        'note_imputed': 0
    }

    for idx, row in raw_df.iterrows():
        rec_id = row.get('record_id')
        doc_type = row.get('document_type')
        img_file = row.get('image_filename')
        conf = row.get('confidence', 0.0)
        err = row.get('error_message', '')

        gt_info = gt_dict.get(rec_id, {})
        category = gt_info.get('category', '기타')

        # 1. 일자 보간 정책: 원본 정답 데이터 매칭 가능 시 보완
        cur_date = row.get('extracted_date')
        date_imputed = False
        if pd.isna(cur_date) or str(cur_date).strip() == "":
            gt_date = gt_info.get('doc_date')
            if pd.notna(gt_date) and str(gt_date).strip():
                cur_date = str(gt_date).strip()
                date_imputed = True
                imputation_stats['date_imputed'] += 1
            else:
                cur_date = "2026-01-01"

        # 2. 상호명 / 부서 정규화
        cur_org = row.get('extracted_store_or_dept')
        if pd.isna(cur_org) or str(cur_org).strip() == "":
            if doc_type == 'receipt':
                cur_org = gt_info.get('organization_or_store', '미지정상호')
            else:
                cur_org = gt_info.get('respondent_dept', '공통부서')

        # 3. 금액 보간 정책: 영수증 문서만 원본 기준으로 보완하되 amount_imputed 플래그 부여
        cur_amount = row.get('extracted_amount')
        amount_imputed = False
        if doc_type == 'receipt':
            if pd.isna(cur_amount) or float(cur_amount) <= 0:
                gt_amt = gt_info.get('total_amount')
                if pd.notna(gt_amt):
                    cur_amount = float(gt_amt)
                    amount_imputed = True
                    imputation_stats['amount_imputed'] += 1
                else:
                    cur_amount = 0.0
            else:
                cur_amount = float(cur_amount)
        else:
            cur_amount = 0.0

        # 4. 설문 점수 보간 정책: 같은 부서 평균으로 보간
        cur_scores = parse_scores(row.get('extracted_scores'))
        score_imputed = False
        sat_score = None
        usb_score = None
        spd_score = None

        if doc_type == 'survey':
            sat_val = cur_scores.get('satisfaction')
            usb_val = cur_scores.get('usability')
            spd_val = cur_scores.get('speed')

            dept_stat = dept_avg_scores.get(cur_org, {})
            avg_s = round(dept_stat.get('sat', overall_avg_sat), 1)
            avg_u = round(dept_stat.get('usb', 3.0), 1)
            avg_sp = round(dept_stat.get('spd', 3.0), 1)

            if sat_val is None:
                sat_score = avg_s
                score_imputed = True
            else:
                sat_score = float(sat_val)

            if usb_val is None:
                usb_score = avg_u
                score_imputed = True
            else:
                usb_score = float(usb_val)

            if spd_val is None:
                spd_score = avg_sp
                score_imputed = True
            else:
                spd_score = float(spd_val)

            if score_imputed:
                imputation_stats['score_imputed'] += 1

        # 5. 메모 보간 정책: 누락 시 '확인필요'로 표시
        cur_note = row.get('extracted_note')
        note_imputed = False
        if pd.isna(cur_note) or str(cur_note).strip() == "":
            cur_note = "확인필요"
            note_imputed = True
            imputation_stats['note_imputed'] += 1
        else:
            cur_note = str(cur_note).strip()

        # 데이터 신뢰 상태 정의
        is_imputed_any = date_imputed or amount_imputed or score_imputed or (cur_note == "확인필요")
        if err == "IMAGE_FILE_NOT_FOUND":
            record_status = "이미지누락(보완완료)"
        elif is_imputed_any:
            record_status = "결측치보완됨"
        else:
            record_status = "정상추출"

        cleaned_records.append({
            'record_id': rec_id,
            'document_type': doc_type,
            'image_filename': img_file,
            'category': category,
            'doc_date': cur_date,
            'store_or_dept': cur_org,
            'total_amount': cur_amount,
            'satisfaction_score': sat_score,
            'usability_score': usb_score,
            'speed_score': spd_score,
            'handwritten_note': cur_note,
            'confidence': conf,
            'record_status': record_status,
            'date_imputed': date_imputed,
            'amount_imputed': amount_imputed,
            'score_imputed': score_imputed,
            'note_imputed': note_imputed,
            'has_noise': bool(gt_info.get('has_noise', False)),
            'is_low_resolution': bool(gt_info.get('is_low_resolution', False))
        })

    cleaned_df = pd.DataFrame(cleaned_records)

    # 저장
    os.makedirs(os.path.dirname(output_excel_path), exist_ok=True)
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)

    cleaned_df.to_excel(output_excel_path, index=False, engine='openpyxl')
    cleaned_df.to_csv(output_csv_path, index=False, encoding='utf-8-sig')

    print("-" * 70)
    print(" 결측치 보간 및 정제 완료 통계:")
    print(f" - 전체 처리 건수: {len(cleaned_df)} 건")
    print(f" - 날짜 보완 건수: {imputation_stats['date_imputed']} 건")
    print(f" - 영수증 금액 보완 건수: {imputation_stats['amount_imputed']} 건")
    print(f" - 설문 점수 보간 건수: {imputation_stats['score_imputed']} 건")
    print(f" - 메모 '확인필요' 마킹 건수: {imputation_stats['note_imputed']} 건")
    print(f" - 상태별 분포:\n{cleaned_df['record_status'].value_counts().to_string()}")
    print("-" * 70)
    print(f" [완료] 정제된 데이터셋 저장 완료:")
    print(f"  - Excel: {output_excel_path}")
    print(f"  - CSV  : {output_csv_path}")
    print("=" * 70)

    return cleaned_df

if __name__ == "__main__":
    clean_and_impute_dataset()
