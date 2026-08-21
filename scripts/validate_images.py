"""
Data and Image Matching Validation Script
Project 2: Multimodal OCR Dashboard
"""

import os
import sys
import pandas as pd
from datetime import datetime

# Windows 콘솔 UTF-8 인코딩 대응
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

def validate_dataset(
    csv_path="data/source_structured/ground_truth_multimodal_240.csv",
    report_output_path="reports/data_image_validation_report.txt"
):
    print("=" * 70)
    print(" [Step 1] 데이터 및 이미지 매칭 무결성 검증 시작")
    print("=" * 70)

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV 파일을 찾을 수 없습니다: {csv_path}")

    # CSV 로드
    df = pd.read_csv(csv_path, encoding='utf-8')
    total_records = len(df)
    
    # 1. 중복 record_id 검사
    duplicated_mask = df.duplicated(subset=['record_id'], keep=False)
    duplicated_df = df[duplicated_mask]
    duplicate_count = df['record_id'].duplicated().sum()

    # 2. 이미지 파일 존재 여부 및 확장자 검사
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
    
    validation_results = []
    for idx, row in df.iterrows():
        rec_id = row.get('record_id', '')
        doc_type = row.get('document_type', '')
        img_rel_path = str(row.get('image_filename', '')).strip()
        
        # 파일 경로 정규화 (Windows/Linux 호환)
        norm_path = os.path.normpath(img_rel_path)
        file_exists = os.path.exists(norm_path)
        
        # 확장자 체크
        _, ext = os.path.splitext(norm_path)
        valid_ext = ext.lower() in allowed_extensions
        
        validation_results.append({
            'record_id': rec_id,
            'document_type': doc_type,
            'image_filename': img_rel_path,
            'exists': file_exists,
            'valid_ext': valid_ext,
            'extension': ext.lower(),
            'file_size_bytes': os.path.getsize(norm_path) if file_exists else 0
        })

    val_df = pd.DataFrame(validation_results)
    
    existing_count = int(val_df['exists'].sum())
    missing_count = int((~val_df['exists']).sum())
    invalid_ext_count = int((~val_df['valid_ext']).sum())
    
    missing_df = val_df[~val_df['exists']]
    invalid_ext_df = val_df[~val_df['valid_ext']]
    
    # 보고서 텍스트 생성
    os.makedirs(os.path.dirname(report_output_path), exist_ok=True)
    
    lines = []
    lines.append("=" * 70)
    lines.append("         Project 2 데이터 및 이미지 매칭 검증 보고서")
    lines.append("=" * 70)
    lines.append(f"검증 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"검증 대상 CSV: {csv_path}")
    lines.append("-" * 70)
    lines.append("1. 전체 요약 통계")
    lines.append(f" - 전체 레코드 수 (CSV 행 수): {total_records} 건")
    lines.append(f" - 실제 존재하는 이미지 수: {existing_count} 건 (정상 매칭)")
    lines.append(f" - 누락된 이미지 수: {missing_count} 건")
    lines.append(f" - 중복된 record_id 수: {duplicate_count} 건")
    lines.append(f" - 비정상 확장자 파일 수: {invalid_ext_count} 건")
    lines.append("-" * 70)
    
    # 문서 유형별 현황
    lines.append("2. 문서 유형별 이미지 매칭 현황")
    lines.append(f"{'문서 유형':<15} | {'CSV 레코드':<12} | {'존재 파일':<12} | {'누락 파일':<12}")
    lines.append("-" * 60)
    for dtype, grp in val_df.groupby('document_type'):
        tot = len(grp)
        ex = int(grp['exists'].sum())
        mis = tot - ex
        lines.append(f"{dtype:<15} | {tot:<12} | {ex:<12} | {mis:<12}")
    lines.append("-" * 70)

    # 3. 중복 record_id 상세 표
    lines.append("3. 중복 record_id 검사 결과")
    if duplicate_count > 0:
        lines.append(f" [경고] {duplicate_count}건의 중복 record_id가 발견되었습니다:")
        lines.append(duplicated_df[['record_id', 'document_type', 'image_filename']].to_string(index=False))
    else:
        lines.append(" [정상] 중복된 record_id가 없습니다. 모든 record_id가 고유합니다.")
    lines.append("-" * 70)

    # 4. 잘못된 확장자 상세 표
    lines.append("4. 파일 확장자 유효성 검사 결과")
    if invalid_ext_count > 0:
        lines.append(f" [경고] {invalid_ext_count}건의 잘못된 확장자가 발견되었습니다:")
        lines.append(invalid_ext_df[['record_id', 'image_filename', 'extension']].to_string(index=False))
    else:
        lines.append(" [정상] 모든 이미지 파일이 유효한 확장자(.jpg, .jpeg, .png 등)를 사용하고 있습니다.")
    lines.append("-" * 70)

    # 5. 누락 이미지 목록 표 (상위 및 전체 통계)
    lines.append("5. 누락 이미지 목록 상세 (Missing Files Summary)")
    if missing_count > 0:
        lines.append(f" [안내] 총 {missing_count}건의 이미지가 data/input_images 에 존재하지 않습니다.")
        lines.append(" 누락된 항목 목록 (일부 발췌 / 전체 117건):")
        lines.append(f"{'No.':<5} | {'record_id':<10} | {'document_type':<12} | {'image_filename'}")
        lines.append("-" * 70)
        for i, (_, row) in enumerate(missing_df.iterrows(), 1):
            if i <= 15 or i > missing_count - 5:  # 상위 15개 및 하위 5개 표시
                lines.append(f"{i:<5} | {row['record_id']:<10} | {row['document_type']:<12} | {row['image_filename']}")
            elif i == 16:
                lines.append(f"{'...':<5} | {'...':<10} | {'...':<12} | ... (중략 {missing_count - 20}건) ...")
    else:
        lines.append(" [정상] 누락된 이미지가 없습니다. 모든 이미지가 정상 존재합니다.")
    lines.append("=" * 70)

    report_text = "\n".join(lines)
    
    with open(report_output_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
        
    print(report_text)
    print(f"\n [완료] 검증 결과 보고서가 저장되었습니다: {report_output_path}")
    return val_df, report_text

if __name__ == "__main__":
    validate_dataset()
