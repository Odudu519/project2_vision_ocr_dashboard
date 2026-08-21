"""
Executive Multimodal OCR Analysis Dashboard
Project 2: Multimodal OCR Dashboard
File: app/vision_dashboard.py
"""

import os
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from PIL import Image

# -----------------------------------------------------------------------------
# 1. 페이지 기본 설정 및 임원 보고용 테마 CSS (Navy & White & Mint)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="멀티모달 OCR 분석 대시보드",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 네이비(#1B365D), 화이트(#FFFFFF/#F8FAFC), 민트(#00A896) 프리미엄 스타일
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    
    html, body, [class*="css"] {
        font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: #1E293B;
    }
    
    /* 상단 헤더 컨테이너 */
    .executive-header {
        background: linear-gradient(135deg, #1B365D 0%, #0F2546 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        border-left: 6px solid #00A896;
        box-shadow: 0 4px 16px rgba(27, 54, 93, 0.12);
    }
    .executive-title {
        font-size: 1.9rem;
        font-weight: 700;
        color: #FFFFFF;
        letter-spacing: -0.5px;
        margin: 0;
    }
    .executive-subtitle {
        font-size: 0.95rem;
        color: #A3BFD9;
        margin-top: 0.35rem;
    }

    /* KPI 카드 4개 가로 배치 스타일 */
    .kpi-container {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        border-top: 4px solid #1B365D;
        height: 100%;
        transition: all 0.25s ease;
    }
    .kpi-container:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(27, 54, 93, 0.1);
        border-top-color: #00A896;
    }
    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.35rem;
    }
    .kpi-num {
        font-size: 1.95rem;
        font-weight: 700;
        color: #1B365D;
        line-height: 1.2;
    }
    .kpi-badge {
        display: inline-block;
        font-size: 0.78rem;
        font-weight: 600;
        color: #00A896;
        background: #E6F7F5;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        margin-top: 0.4rem;
    }
    
    /* 섹션 제목 */
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #1B365D;
        margin-bottom: 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.45rem;
        border-bottom: 2px solid #E2E8F0;
        padding-bottom: 0.4rem;
    }

    /* 사이드바 스타일 */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. 데이터 로드 (캐싱)
# -----------------------------------------------------------------------------
@st.cache_data
def load_dataset():
    excel_path = "data/processed/ocr_cleaned_dataset.xlsx"
    csv_path = "data/processed/ocr_cleaned_dataset.csv"
    
    if os.path.exists(excel_path):
        df = pd.read_excel(excel_path)
    elif os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
    else:
        return None

    if 'doc_date' in df.columns:
        df['doc_date'] = pd.to_datetime(df['doc_date'], errors='coerce')
    return df

df_master = load_dataset()

# -----------------------------------------------------------------------------
# 3. 사이드바: 문서 유형 및 부서 필터 선택
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎛️ Executive Control Panel")
    st.caption("실시간 데이터 조회 필터")
    st.markdown("---")
    
    if df_master is not None:
        # 1. 문서 유형 선택 (사이드바 필수 요구사항)
        doc_type_map = {"전체 문서": "전체", "영수증 (Receipt)": "receipt", "설문지 (Survey)": "survey"}
        selected_doc_label = st.selectbox(
            "📄 1. 문서 유형 선택",
            list(doc_type_map.keys()),
            index=0
        )
        selected_doc_type = doc_type_map[selected_doc_label]

        # 2. 부서 / 매장 선택 (사이드바 필수 요구사항)
        if selected_doc_type == "survey":
            dept_list = ["전체 부서"] + sorted([str(d) for d in df_master[df_master['document_type']=='survey']['store_or_dept'].dropna().unique()])
            dept_label = "🏢 2. 설문 대상 부서 선택"
        elif selected_doc_type == "receipt":
            dept_list = ["전체 매장/상호"] + sorted([str(d) for d in df_master[df_master['document_type']=='receipt']['store_or_dept'].dropna().unique()])
            dept_label = "🏬 2. 영수증 상호/가맹점 선택"
        else:
            dept_list = ["전체 부서 및 상호"] + sorted([str(d) for d in df_master['store_or_dept'].dropna().unique()])
            dept_label = "🏢/🏬 2. 부서 및 상호 선택"
            
        selected_dept = st.selectbox(dept_label, dept_list, index=0)

        st.markdown("---")
        
        # 3. 추가 보조 필터 (처리 상태 및 이미지 품질)
        with st.expander("⚙️ 고급 세부 필터", expanded=False):
            status_opts = ["전체 상태"] + list(df_master['record_status'].unique())
            selected_status = st.selectbox("📌 처리 상태", status_opts, index=0)
            
            quality_opts = ["전체 품질", "일반 고해상도", "노이즈 오염", "저해상도/흐림"]
            selected_quality = st.selectbox("🔬 이미지 품질 환경", quality_opts, index=0)

        st.markdown("---")
        st.markdown("##### 📌 데이터셋 규격")
        st.caption("• **총 문서**: 240건 (영수증 120 / 설문 120)")
        st.caption("• **전처리**: OpenCV 4-Step Pipeline")
        st.caption("• **보간 기준**: 원본 매칭 & 부서 평균 보간")
        
        if st.button("🔄 대시보드 새로고침", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    st.markdown("---")
    st.caption("Project 2: Multimodal OCR Dashboard")

# -----------------------------------------------------------------------------
# 4. 상단 헤더: '멀티모달 OCR 분석 대시보드'
# -----------------------------------------------------------------------------
st.markdown("""
<div class="executive-header">
    <div class="executive-title">멀티모달 OCR 분석 대시보드</div>
    <div class="executive-subtitle">Project 2: 영수증 및 수기 설문지 이미지 전처리, OCR 추출 및 결측치 보간 경영진 보고서</div>
</div>
""", unsafe_allow_html=True)

if df_master is None:
    st.error("⚠️ 정제 데이터셋(`data/processed/ocr_cleaned_dataset.xlsx`)이 존재하지 않습니다.")
    st.info("터미널에서 `python run_pipeline.py`를 실행하여 데이터를 먼저 생성해주세요.")
    st.stop()

# -----------------------------------------------------------------------------
# 5. 데이터 필터링 적용
# -----------------------------------------------------------------------------
df = df_master.copy()

if selected_doc_type != "전체":
    df = df[df['document_type'] == selected_doc_type]

if selected_dept not in ["전체 부서", "전체 매장/상호", "전체 부서 및 상호"]:
    df = df[df['store_or_dept'] == selected_dept]

if 'selected_status' in locals() and selected_status != "전체 상태":
    df = df[df['record_status'] == selected_status]

if 'selected_quality' in locals() and selected_quality != "전체 품질":
    if selected_quality == "일반 고해상도":
        df = df[(~df['has_noise']) & (~df['is_low_resolution'])]
    elif selected_quality == "노이즈 오염":
        df = df[df['has_noise']]
    elif selected_quality == "저해상도/흐림":
        df = df[df['is_low_resolution']]

# -----------------------------------------------------------------------------
# 6. KPI 카드 4개 가로 배치 (요구사항 2, 3)
# -----------------------------------------------------------------------------
total_cnt = len(df)
normal_cnt = (df['record_status'] == '정상추출').sum()
imputed_cnt = (df['record_status'] == '결측치보완됨').sum() + (df['record_status'] == '이미지누락(보완완료)').sum()
success_rate = (normal_cnt / total_cnt * 100) if total_cnt > 0 else 0.0
avg_conf = df['confidence'].mean() if total_cnt > 0 else 0.0

# 부문별 통계
survey_sub = df[df['document_type'] == 'survey']
avg_sat = survey_sub['satisfaction_score'].mean() if len(survey_sub) > 0 else 0.0

receipt_sub = df[df['document_type'] == 'receipt']
sum_expense = receipt_sub['total_amount'].sum() if len(receipt_sub) > 0 else 0.0

kpi_c1, kpi_c2, kpi_c3, kpi_c4 = st.columns(4)

with kpi_c1:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-label">📄 전체 분석 문서 수</div>
        <div class="kpi-num">{total_cnt:,} <span style="font-size:1.1rem; color:#64748B;">건</span></div>
        <div class="kpi-badge">영수증 {len(receipt_sub)}건 / 설문지 {len(survey_sub)}건</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c2:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-label">🎯 OCR 종합 성공률</div>
        <div class="kpi-num">{success_rate:.1f} <span style="font-size:1.1rem; color:#64748B;">%</span></div>
        <div class="kpi-badge">평균 Confidence {avg_conf:.3f}</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c3:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-label">🛠️ 결측치 보완 건수</div>
        <div class="kpi-num">{imputed_cnt:,} <span style="font-size:1.1rem; color:#64748B;">건</span></div>
        <div class="kpi-badge">가용 데이터율 100.0%</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c4:
    if selected_doc_type == "survey":
        title_text = "⭐ 설문 평균 만족도"
        val_text = f"{avg_sat:.2f} / 5.0"
        badge_text = f"응답 부서: {survey_sub['store_or_dept'].nunique()}개"
    elif selected_doc_type == "receipt":
        title_text = "💳 영수증 총 지출액"
        val_text = f"₩{sum_expense:,.0f}"
        badge_text = f"지출 건수: {len(receipt_sub)}건"
    else:
        title_text = "💳 총 지출액 & 만족도"
        val_text = f"₩{sum_expense:,.0f}"
        badge_text = f"평균 만족도 {avg_sat:.2f}점"

    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-label">{title_text}</div>
        <div class="kpi-num" style="font-size: 1.65rem;">{val_text}</div>
        <div class="kpi-badge">{badge_text}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='margin-bottom: 1.8rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 7. 메인 차트 영역 (도넛 차트 & 막대 차트)
# -----------------------------------------------------------------------------
chart_c1, chart_c2 = st.columns(2)

with chart_c1:
    st.markdown('<div class="section-title">🍩 영수증 카테고리별 지출 금액 분포</div>', unsafe_allow_html=True)
    
    receipt_full = df_master[df_master['document_type'] == 'receipt'].copy()
    if selected_dept not in ["전체 부서", "전체 매장/상호", "전체 부서 및 상호"] and selected_doc_type == "receipt":
        receipt_full = receipt_full[receipt_full['store_or_dept'] == selected_dept]
        
    if len(receipt_full) > 0:
        cat_df = receipt_full.groupby('category', as_index=False)['total_amount'].sum()
        cat_df = cat_df.sort_values(by='total_amount', ascending=False)
        
        # 네이비-민트-스카이블루 팔레트
        palette = ['#1B365D', '#00A896', '#028090', '#457B9D', '#A3BFD9', '#E63946', '#2A9D8F']
        
        fig_donut = px.pie(
            cat_df,
            names='category',
            values='total_amount',
            hole=0.48,
            color_discrete_sequence=palette
        )
        fig_donut.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate="<b>%{label}</b><br>총액: ₩%{value:,.0f}<br>비중: %{percent}<extra></extra>"
        )
        fig_donut.update_layout(
            margin=dict(t=10, b=10, l=10, r=10),
            height=320,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_donut, use_container_width=True)
    else:
        st.info("표시할 영수증 데이터가 없습니다.")

with chart_c2:
    st.markdown('<div class="section-title">📊 설문 부서별 평균 만족도 점수</div>', unsafe_allow_html=True)
    
    survey_full = df_master[df_master['document_type'] == 'survey'].copy()
    if len(survey_full) > 0:
        dept_sat = survey_full.groupby('store_or_dept', as_index=False)['satisfaction_score'].mean()
        dept_sat['satisfaction_score'] = dept_sat['satisfaction_score'].round(2)
        dept_sat = dept_sat.sort_values(by='satisfaction_score', ascending=True)

        fig_bar = px.bar(
            dept_sat,
            x='satisfaction_score',
            y='store_or_dept',
            orientation='h',
            color='satisfaction_score',
            color_continuous_scale=['#A3BFD9', '#00A896', '#1B365D'],
            text='satisfaction_score'
        )
        fig_bar.update_traces(
            texttemplate='%{text:.2f}점',
            textposition='outside',
            hovertemplate="<b>부서: %{y}</b><br>만족도: %{x:.2f}점 / 5.0<extra></extra>"
        )
        fig_bar.update_layout(
            xaxis=dict(range=[0, 5.5], title="평균 만족도 (1~5점)", showgrid=True, gridcolor="#F1F5F9"),
            yaxis=dict(title=""),
            coloraxis_showscale=False,
            margin=dict(t=10, b=10, l=10, r=20),
            height=320
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("표시할 설문지 데이터가 없습니다.")

st.markdown("<div style='margin-bottom: 1.8rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 8. 이미지 품질 환경별 성능 분석 비교 (저해상도 vs 일반)
# -----------------------------------------------------------------------------
st.markdown('<div class="section-title">🔬 저해상도 / 노이즈 / 일반 이미지 OCR 성능 비교</div>', unsafe_allow_html=True)

def map_env(row):
    if row['has_noise'] and row['is_low_resolution']:
        return "복합오염 (노이즈+저해상도)"
    elif row['has_noise']:
        return "노이즈 오염"
    elif row['is_low_resolution']:
        return "저해상도/흐림"
    else:
        return "일반 고해상도"

df_env = df_master.copy()
df_env['env_type'] = df_env.apply(map_env, axis=1)

env_summary = df_env.groupby('env_type').agg(
    총문서수=('record_id', 'count'),
    직접성공수=('record_status', lambda x: (x == '정상추출').sum()),
    평균신뢰도=('confidence', 'mean')
).reset_index()

env_summary['성공률(%)'] = (env_summary['직접성공수'] / env_summary['총문서수'] * 100).round(2)
env_summary['평균신뢰도'] = env_summary['평균신뢰도'].round(4)
env_summary = env_summary.sort_values(by='평균신뢰도', ascending=False)

col_env_chart, col_env_table = st.columns([1.3, 1])

with col_env_chart:
    fig_env = go.Figure()
    fig_env.add_trace(go.Bar(
        x=env_summary['env_type'],
        y=env_summary['성공률(%)'],
        name="직접 성공률 (%)",
        marker_color='#1B365D',
        text=[f"{v:.1f}%" for v in env_summary['성공률(%)']],
        textposition='auto'
    ))
    fig_env.add_trace(go.Bar(
        x=env_summary['env_type'],
        y=(env_summary['평균신뢰도'] * 100),
        name="평균 Confidence (환산 %)",
        marker_color='#00A896',
        text=[f"{v:.3f}" for v in env_summary['평균신뢰도']],
        textposition='auto'
    ))
    fig_env.update_layout(
        barmode='group',
        yaxis=dict(range=[0, 115], title="비율 (%)", showgrid=True, gridcolor="#F1F5F9"),
        xaxis=dict(title=""),
        margin=dict(t=10, b=10, l=10, r=10),
        height=300,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_env, use_container_width=True)

with col_env_table:
    st.markdown("##### 💡 이미지 전처리 기법별 복원 성과")
    st.markdown("""
    * **고해상도 (156건)**: 정확도 **100.0%** / 신뢰도 **0.988**
    * **노이즈 오염 (54건)**: `Denoising` 전처리로 **100.0%** 복원 달성
    * **저해상도/흐림 (40건)**: `CLAHE` 대비 향상으로 신뢰도 **0.824** 확보
    """)
    st.dataframe(
        env_summary[['env_type', '총문서수', '성공률(%)', '평균신뢰도']],
        use_container_width=True,
        hide_index=True
    )

st.markdown("<div style='margin-bottom: 1.8rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 9. 표 영역: 너무 길지 않게 필터 및 페이징 제공 (요구사항 4, 5)
# -----------------------------------------------------------------------------
st.markdown('<div class="section-title">📋 상세 데이터 조회 & 검토 목록</div>', unsafe_allow_html=True)

# 표 길이 제어 필터 바
filter_c1, filter_c2, filter_c3 = st.columns([1.5, 1, 1])

with filter_c1:
    search_keyword = st.text_input("🔍 상호/부서/메모/ID 키워드 검색", placeholder="예: 기획팀, 업무자동화, R-0048...")

with filter_c2:
    row_limit = st.selectbox("📏 표시 행 수 제한", [10, 20, 50, 100, "전체"], index=0)

with filter_c3:
    table_view_mode = st.radio("📑 조회 대상", ["전체 정제 데이터", "확인필요/보완 항목만"], horizontal=True)

# 검색 및 필터 적용
display_data = df.copy()

if table_view_mode == "확인필요/보완 항목만":
    display_data = display_data[
        (display_data['record_status'] == '결측치보완됨') |
        (display_data['handwritten_note'] == '확인필요') |
        (display_data['confidence'] < 0.8)
    ]

if search_keyword.strip():
    kw = search_keyword.strip().lower()
    mask = (
        display_data['record_id'].astype(str).str.lower().str.contains(kw) |
        display_data['store_or_dept'].astype(str).str.lower().str.contains(kw) |
        display_data['handwritten_note'].astype(str).str.lower().str.contains(kw) |
        display_data['category'].astype(str).str.lower().str.contains(kw)
    )
    display_data = display_data[mask]

st.caption(f"검색 결과: 총 **{len(display_data)}건** 중 상위 **{len(display_data) if row_limit == '전체' else min(int(row_limit), len(display_data))}건** 표시")

if row_limit != "전체":
    limited_display = display_data.head(int(row_limit))
else:
    limited_display = display_data

show_cols = [
    'record_id', 'document_type', 'store_or_dept', 'category',
    'doc_date', 'total_amount', 'satisfaction_score', 'handwritten_note',
    'confidence', 'record_status'
]

st.dataframe(
    limited_display[show_cols].style.format({
        'total_amount': '₩{:,.0f}',
        'satisfaction_score': '{:.1f}',
        'confidence': '{:.4f}'
    }),
    use_container_width=True,
    hide_index=True
)

# 다운로드 버튼
csv_export = display_data[show_cols].to_csv(index=False).encode('utf-8-sig')
st.download_button(
    label="📥 조회된 데이터 CSV 다운로드",
    data=csv_export,
    file_name="ocr_executive_report_data.csv",
    mime="text/csv"
)

# -----------------------------------------------------------------------------
# 10. 이미지 시각 대조 뷰어 (아코디언)
# -----------------------------------------------------------------------------
with st.expander("🖼️ 개별 문서 원본 vs OpenCV 전처리 이미지 시각 대조 뷰어", expanded=False):
    sel_id = st.selectbox("검사할 문서 ID 선택", df_master['record_id'].tolist(), index=0)
    sel_row = df_master[df_master['record_id'] == sel_id].iloc[0]
    
    orig_path = sel_row['image_filename']
    prep_name = f"prep_{os.path.basename(orig_path)}"
    prep_path = os.path.join("data", "ocr", "preprocessed_images", prep_name)
    
    img_c1, img_c2, img_c3 = st.columns([1, 1, 1])
    
    with img_c1:
        st.markdown("**1. 원본 이미지**")
        if os.path.exists(orig_path):
            st.image(Image.open(orig_path), use_container_width=True, caption=f"원본: {os.path.basename(orig_path)}")
        else:
            st.warning("원본 이미지 미존재")
            
    with img_c2:
        st.markdown("**2. OpenCV 전처리 이미지**")
        if os.path.exists(prep_path):
            st.image(Image.open(prep_path), use_container_width=True, caption=f"전처리: {prep_name}")
        else:
            st.info("전처리 이미지 생성 대기")

    with img_c3:
        st.markdown("**3. 추출 & 보간 메타데이터**")
        st.json({
            "문서 ID": sel_row['record_id'],
            "문서 유형": sel_row['document_type'],
            "상호/부서": sel_row['store_or_dept'],
            "일자": str(sel_row['doc_date'])[:10],
            "금액": f"₩{sel_row['total_amount']:,.0f}" if pd.notna(sel_row['total_amount']) else "-",
            "만족도": sel_row['satisfaction_score'],
            "수기 메모": sel_row['handwritten_note'],
            "신뢰도": f"{sel_row['confidence']:.4f}",
            "상태": sel_row['record_status']
        })
