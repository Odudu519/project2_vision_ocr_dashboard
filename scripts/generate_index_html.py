"""
Static Web Dashboard Generator for GitHub Pages (Project 2)
Converts processed dataset into a standalone executive web dashboard (index.html)
"""

import os
import sys
import json
import pandas as pd

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>멀티모달 OCR 분석 대시보드 | Executive View</title>
    <!-- Pretendard Font -->
    <link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.8/dist/web/static/pretendard.css" />
    <!-- Plotly.js -->
    <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
    <!-- Lucide Icons -->
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        :root {
            --navy-900: #0F2546;
            --navy-800: #1B365D;
            --navy-700: #2C4D75;
            --mint-500: #00A896;
            --mint-100: #E6F7F5;
            --mint-50: #F0FDF4;
            --slate-900: #0F172A;
            --slate-700: #334155;
            --slate-500: #64748B;
            --slate-200: #E2E8F0;
            --slate-100: #F1F5F9;
            --slate-50: #F8FAFC;
            --white: #FFFFFF;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        body {
            background-color: var(--slate-50);
            color: var(--slate-900);
            display: flex;
            min-height: 100vh;
        }

        /* 사이드바 */
        .sidebar {
            width: 290px;
            background-color: var(--white);
            border-right: 1px solid var(--slate-200);
            padding: 1.5rem 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
            flex-shrink: 0;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid var(--slate-200);
        }
        .brand-icon {
            background: linear-gradient(135deg, var(--navy-800), var(--mint-500));
            color: var(--white);
            padding: 8px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .brand-text h2 {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--navy-800);
        }
        .brand-text p {
            font-size: 0.75rem;
            color: var(--slate-500);
        }

        .filter-group {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
        }
        .filter-group label {
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--slate-700);
        }
        .filter-select, .filter-input {
            padding: 0.6rem 0.75rem;
            border: 1px solid var(--slate-200);
            border-radius: 6px;
            font-size: 0.85rem;
            color: var(--slate-900);
            background: var(--white);
            outline: none;
            transition: border-color 0.2s ease;
        }
        .filter-select:focus, .filter-input:focus {
            border-color: var(--mint-500);
            box-shadow: 0 0 0 2px rgba(0, 168, 150, 0.15);
        }

        .sidebar-meta {
            margin-top: auto;
            background-color: var(--slate-100);
            padding: 0.9rem;
            border-radius: 8px;
            font-size: 0.75rem;
            color: var(--slate-700);
            line-height: 1.5;
        }

        /* 메인 컨텐츠 */
        .main-content {
            flex: 1;
            padding: 2rem 2.5rem;
            overflow-y: auto;
        }

        .header-card {
            background: linear-gradient(135deg, var(--navy-800) 0%, var(--navy-900) 100%);
            border-left: 6px solid var(--mint-500);
            padding: 1.6rem 2rem;
            border-radius: 12px;
            color: var(--white);
            margin-bottom: 1.75rem;
            box-shadow: 0 4px 15px rgba(27, 54, 93, 0.12);
        }
        .header-title {
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        .header-subtitle {
            font-size: 0.92rem;
            color: #A3BFD9;
            margin-top: 0.35rem;
        }

        /* KPI 카드 그리드 */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1.25rem;
            margin-bottom: 1.75rem;
        }
        .kpi-card {
            background: var(--white);
            border: 1px solid var(--slate-200);
            border-top: 4px solid var(--navy-800);
            border-radius: 10px;
            padding: 1.2rem 1.4rem;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 14px rgba(27, 54, 93, 0.08);
            border-top-color: var(--mint-500);
        }
        .kpi-title {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--slate-500);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 0.4rem;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 700;
            color: var(--navy-800);
        }
        .kpi-badge {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--mint-500);
            background: var(--mint-100);
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            margin-top: 0.4rem;
        }

        /* 차트 그리드 */
        .charts-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.25rem;
            margin-bottom: 1.75rem;
        }
        .chart-box {
            background: var(--white);
            border: 1px solid var(--slate-200);
            border-radius: 10px;
            padding: 1.25rem;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
        }
        .chart-header {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--navy-800);
            margin-bottom: 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.45rem;
            border-bottom: 2px solid var(--slate-100);
            padding-bottom: 0.5rem;
        }

        /* 환경 비교 섹션 */
        .env-section {
            background: var(--white);
            border: 1px solid var(--slate-200);
            border-radius: 10px;
            padding: 1.25rem;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
            margin-bottom: 1.75rem;
        }
        .env-grid {
            display: grid;
            grid-template-columns: 1.4fr 1fr;
            gap: 1.25rem;
            align-items: center;
        }

        /* 데이터 테이블 섹션 */
        .table-section {
            background: var(--white);
            border: 1px solid var(--slate-200);
            border-radius: 10px;
            padding: 1.25rem;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
        }
        .table-controls {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            gap: 1rem;
            flex-wrap: wrap;
        }
        .table-search {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            flex: 1;
            max-width: 400px;
        }
        .table-actions {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        .btn {
            padding: 0.55rem 1rem;
            border-radius: 6px;
            font-size: 0.82rem;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid transparent;
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            transition: all 0.2s ease;
        }
        .btn-primary {
            background-color: var(--navy-800);
            color: var(--white);
        }
        .btn-primary:hover {
            background-color: var(--navy-900);
        }
        .btn-outline {
            background-color: var(--white);
            color: var(--slate-700);
            border-color: var(--slate-200);
        }
        .btn-outline:hover {
            background-color: var(--slate-100);
        }

        .data-table-wrapper {
            overflow-x: auto;
            border: 1px solid var(--slate-200);
            border-radius: 8px;
        }
        .data-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
            text-align: left;
        }
        .data-table th {
            background-color: var(--slate-100);
            color: var(--slate-700);
            font-weight: 600;
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--slate-200);
            white-space: nowrap;
        }
        .data-table td {
            padding: 0.7rem 1rem;
            border-bottom: 1px solid var(--slate-100);
            color: var(--slate-700);
            white-space: nowrap;
        }
        .data-table tbody tr:hover {
            background-color: var(--slate-50);
        }

        .status-tag {
            display: inline-block;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        .status-normal { background: #DCFCE7; color: #166534; }
        .status-imputed { background: #FEF3C7; color: #92400E; }

        /* 모달 뷰어 */
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(15, 37, 70, 0.6);
            backdrop-filter: blur(4px);
            align-items: center;
            justify-content: center;
        }
        .modal.active {
            display: flex;
        }
        .modal-content {
            background: var(--white);
            width: 90%;
            max-width: 900px;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
            max-height: 90vh;
            overflow-y: auto;
        }
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--slate-200);
            padding-bottom: 0.75rem;
            margin-bottom: 1rem;
        }
        .modal-close {
            background: none;
            border: none;
            font-size: 1.5rem;
            cursor: pointer;
            color: var(--slate-500);
        }
        .modal-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 1rem;
        }
        .modal-card {
            border: 1px solid var(--slate-200);
            border-radius: 8px;
            padding: 0.75rem;
            background: var(--slate-50);
        }
        .modal-card h4 {
            font-size: 0.85rem;
            color: var(--navy-800);
            margin-bottom: 0.5rem;
        }
        .modal-card img {
            width: 100%;
            border-radius: 4px;
            object-fit: cover;
            border: 1px solid var(--slate-200);
        }

        @media (max-width: 1024px) {
            body { flex-direction: column; }
            .sidebar { width: 100%; }
            .kpi-grid { grid-template-columns: repeat(2, 1fr); }
            .charts-grid { grid-template-columns: 1fr; }
            .env-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>

    <!-- 1. 사이드바 -->
    <aside class="sidebar">
        <div class="brand">
            <div class="brand-icon"><i data-lucide="scan-line"></i></div>
            <div class="brand-text">
                <h2>Multimodal OCR</h2>
                <p>Executive Dashboard</p>
            </div>
        </div>

        <div class="filter-group">
            <label for="filter-doc-type">📄 1. 문서 유형</label>
            <select id="filter-doc-type" class="filter-select">
                <option value="ALL">전체 문서 (240건)</option>
                <option value="receipt">영수증 (Receipt - 120건)</option>
                <option value="survey">설문지 (Survey - 120건)</option>
            </select>
        </div>

        <div class="filter-group">
            <label for="filter-dept">🏢/🏬 2. 부서 및 상호</label>
            <select id="filter-dept" class="filter-select">
                <option value="ALL">전체 부서 및 상호</option>
            </select>
        </div>

        <div class="filter-group">
            <label for="filter-status">📌 3. 처리 상태</label>
            <select id="filter-status" class="filter-select">
                <option value="ALL">전체 상태</option>
                <option value="정상추출">정상추출</option>
                <option value="결측치보완됨">결측치보완됨</option>
            </select>
        </div>

        <div class="filter-group">
            <label for="filter-quality">🔬 4. 이미지 품질 환경</label>
            <select id="filter-quality" class="filter-select">
                <option value="ALL">전체 품질</option>
                <option value="CLEAN">일반 고해상도</option>
                <option value="NOISE">노이즈 오염</option>
                <option value="LOWRES">저해상도/흐림</option>
            </select>
        </div>

        <div class="sidebar-meta">
            <strong>📊 프로젝트 데이터 규격</strong><br>
            • 총 문서 수: 240건 (100% 매칭)<br>
            • 전처리: OpenCV 4-Step Pipeline<br>
            • 보간: 비즈니스 룰 자동 보정
        </div>
    </aside>

    <!-- 2. 메인 컨텐츠 영역 -->
    <main class="main-content">
        <!-- 상단 헤더 -->
        <div class="header-card">
            <h1 class="header-title">멀티모달 OCR 분석 대시보드</h1>
            <p class="header-subtitle">Project 2: 영수증 및 수기 설문지 이미지 전처리, OCR 정보 추출 및 결측치 보간 경영진 보고서</p>
        </div>

        <!-- 4개 KPI 카드 -->
        <section class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-title">📄 전체 분석 문서 수</div>
                <div class="kpi-value" id="kpi-total-docs">240 <span style="font-size:1.1rem; color:var(--slate-500);">건</span></div>
                <div class="kpi-badge" id="kpi-sub-docs">영수증 120 / 설문 120</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">🎯 OCR 종합 성공률</div>
                <div class="kpi-value" id="kpi-ocr-success">99.2 <span style="font-size:1.1rem; color:var(--slate-500);">%</span></div>
                <div class="kpi-badge" id="kpi-sub-conf">평균 신뢰도 0.946</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">🛠️ 결측치 보완 건수</div>
                <div class="kpi-value" id="kpi-imputed-cnt">2 <span style="font-size:1.1rem; color:var(--slate-500);">건</span></div>
                <div class="kpi-badge">데이터 가용률 100.0%</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title" id="kpi-fourth-title">💳 총 지출액 & 만족도</div>
                <div class="kpi-value" id="kpi-fourth-val" style="font-size:1.6rem;">₩7,854,200</div>
                <div class="kpi-badge" id="kpi-fourth-sub">평균 만족도 4.12점</div>
            </div>
        </section>

        <!-- 메인 차트 2종 (도넛 & 막대) -->
        <section class="charts-grid">
            <div class="chart-box">
                <div class="chart-header">🍩 영수증 카테고리별 지출 금액 분포</div>
                <div id="chart-receipt-donut" style="height: 320px;"></div>
            </div>
            <div class="chart-box">
                <div class="chart-header">📊 설문 부서별 평균 만족도 점수</div>
                <div id="chart-survey-bar" style="height: 320px;"></div>
            </div>
        </section>

        <!-- 이미지 품질 환경별 비교 -->
        <section class="env-section">
            <div class="chart-header">🔬 저해상도 / 노이즈 / 일반 이미지 OCR 성능 & 신뢰도 비교</div>
            <div class="env-grid">
                <div id="chart-env-compare" style="height: 280px;"></div>
                <div>
                    <h4 style="font-size:0.95rem; color:var(--navy-800); margin-bottom:0.6rem;">💡 이미지 전처리 복원 성과 인사이트</h4>
                    <ul style="font-size:0.83rem; color:var(--slate-700); line-height:1.7; padding-left:1.2rem;">
                        <li><strong>일반 고해상도 (156건)</strong>: 직접 정확도 100.0%, 평균 신뢰도 0.988</li>
                        <li><strong>노이즈 오염 (54건)</strong>: <code>Denoising</code> 전처리를 통해 잡영 상쇄 후 100.0% 복원 달성</li>
                        <li><strong>저해상도/흐림 (40건)</strong>: <code>CLAHE</code> 국소 대비 향상으로 신뢰도 0.824 확보</li>
                    </ul>
                </div>
            </div>
        </section>

        <!-- 데이터 테이블 & 필터 -->
        <section class="table-section">
            <div class="chart-header">📋 상세 데이터 조회 & 검토 목록</div>
            <div class="table-controls">
                <div class="table-search">
                    <i data-lucide="search" style="color:var(--slate-500); width:18px;"></i>
                    <input type="text" id="table-search-input" class="filter-input" placeholder="상호/부서/메모/ID 키워드 검색..." style="width: 100%;">
                </div>
                <div class="table-actions">
                    <select id="table-limit-select" class="filter-select" style="padding: 0.5rem 0.75rem;">
                        <option value="10">10개씩 보기</option>
                        <option value="20">20개씩 보기</option>
                        <option value="50">50개씩 보기</option>
                        <option value="ALL">전체 보기</option>
                    </select>
                    <button class="btn btn-primary" id="btn-export-csv"><i data-lucide="download" style="width:16px;"></i> CSV 다운로드</button>
                </div>
            </div>

            <div class="data-table-wrapper">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>유형</th>
                            <th>상호 / 부서명</th>
                            <th>카테고리</th>
                            <th>일자</th>
                            <th>금액 / 만족도</th>
                            <th>수기 메모</th>
                            <th>신뢰도</th>
                            <th>상태</th>
                            <th>상세보기</th>
                        </tr>
                    </thead>
                    <tbody id="table-body">
                        <!-- JS 렌더링 -->
                    </tbody>
                </table>
            </div>
        </section>
    </main>

    <!-- 이미지 시각 대조 모달 -->
    <div class="modal" id="image-modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3 id="modal-title" style="color:var(--navy-800); font-size:1.15rem;">문서 세부 검사</h3>
                <button class="modal-close" id="modal-close-btn">&times;</button>
            </div>
            <div class="modal-grid">
                <div class="modal-card">
                    <h4>1. 원본 입력 이미지</h4>
                    <img id="modal-img-orig" src="" alt="원본 이미지">
                </div>
                <div class="modal-card">
                    <h4>2. OpenCV 전처리 이미지</h4>
                    <img id="modal-img-prep" src="" alt="전처리 이미지">
                </div>
                <div class="modal-card">
                    <h4>3. 추출 & 보간 메타데이터</h4>
                    <div id="modal-meta" style="font-size:0.8rem; color:var(--slate-700); line-height:1.6;"></div>
                </div>
            </div>
        </div>
    </div>

    <!-- 전체 240건 정제 데이터셋 주입 -->
    <script>
        const rawDataset = __DATASET_JSON__;
    </script>

    <script>
        lucide.createIcons();
        let currentData = [...rawDataset];

        function populateDeptFilter() {
            const docType = document.getElementById('filter-doc-type').value;
            const deptSelect = document.getElementById('filter-dept');
            deptSelect.innerHTML = '<option value="ALL">전체 부서 및 상호</option>';

            const depts = new Set();
            rawDataset.forEach(d => {
                if (docType === 'ALL' || d.document_type === docType) {
                    if (d.store_or_dept) depts.add(d.store_or_dept);
                }
            });

            Array.from(depts).sort().forEach(dept => {
                const opt = document.createElement('option');
                opt.value = dept;
                opt.textContent = dept;
                deptSelect.appendChild(opt);
            });
        }

        function applyFilters() {
            const docType = document.getElementById('filter-doc-type').value;
            const dept = document.getElementById('filter-dept').value;
            const status = document.getElementById('filter-status').value;
            const quality = document.getElementById('filter-quality').value;
            const keyword = document.getElementById('table-search-input').value.trim().toLowerCase();

            currentData = rawDataset.filter(item => {
                if (docType !== 'ALL' && item.document_type !== docType) return false;
                if (dept !== 'ALL' && item.store_or_dept !== dept) return false;
                if (status !== 'ALL' && item.record_status !== status) return false;
                
                if (quality === 'CLEAN' && (item.has_noise || item.is_low_resolution)) return false;
                if (quality === 'NOISE' && !item.has_noise) return false;
                if (quality === 'LOWRES' && !item.is_low_resolution) return false;

                if (keyword) {
                    const matchId = String(item.record_id || '').toLowerCase().includes(keyword);
                    const matchOrg = String(item.store_or_dept || '').toLowerCase().includes(keyword);
                    const matchNote = String(item.handwritten_note || '').toLowerCase().includes(keyword);
                    const matchCat = String(item.category || '').toLowerCase().includes(keyword);
                    if (!matchId && !matchOrg && !matchNote && !matchCat) return false;
                }

                return true;
            });

            updateKPIs();
            renderCharts();
            renderTable();
        }

        function updateKPIs() {
            const total = currentData.length;
            const normal = currentData.filter(d => d.record_status === '정상추출').length;
            const imputed = currentData.filter(d => d.record_status !== '정상추출').length;
            const rate = total > 0 ? ((normal / total) * 100).toFixed(1) : '0.0';
            
            const confSum = currentData.reduce((acc, d) => acc + (d.confidence || 0), 0);
            const avgConf = total > 0 ? (confSum / total).toFixed(3) : '0.000';

            const receipts = currentData.filter(d => d.document_type === 'receipt');
            const surveys = currentData.filter(d => d.document_type === 'survey');

            const totalExpense = receipts.reduce((acc, d) => acc + (d.total_amount || 0), 0);
            const satSum = surveys.reduce((acc, d) => acc + (d.satisfaction_score || 0), 0);
            const avgSat = surveys.length > 0 ? (satSum / surveys.length).toFixed(2) : '0.00';

            document.getElementById('kpi-total-docs').innerHTML = total.toLocaleString() + ' <span style="font-size:1.1rem; color:var(--slate-500);">건</span>';
            document.getElementById('kpi-sub-docs').textContent = '영수증 ' + receipts.length + ' / 설문 ' + surveys.length;
            
            document.getElementById('kpi-ocr-success').innerHTML = rate + ' <span style="font-size:1.1rem; color:var(--slate-500);">%</span>';
            document.getElementById('kpi-sub-conf').textContent = '평균 신뢰도 ' + avgConf;

            document.getElementById('kpi-imputed-cnt').innerHTML = imputed.toLocaleString() + ' <span style="font-size:1.1rem; color:var(--slate-500);">건</span>';

            const docType = document.getElementById('filter-doc-type').value;
            if (docType === 'survey') {
                document.getElementById('kpi-fourth-title').textContent = '⭐ 설문 평균 만족도';
                document.getElementById('kpi-fourth-val').textContent = avgSat + ' / 5.0';
                document.getElementById('kpi-fourth-sub').textContent = '응답 건수: ' + surveys.length + '건';
            } else if (docType === 'receipt') {
                document.getElementById('kpi-fourth-title').textContent = '💳 영수증 총 지출액';
                document.getElementById('kpi-fourth-val').textContent = '₩' + totalExpense.toLocaleString();
                document.getElementById('kpi-fourth-sub').textContent = '지출 건수: ' + receipts.length + '건';
            } else {
                document.getElementById('kpi-fourth-title').textContent = '💳 총 지출액 & 만족도';
                document.getElementById('kpi-fourth-val').textContent = '₩' + totalExpense.toLocaleString();
                document.getElementById('kpi-fourth-sub').textContent = '평균 만족도 ' + avgSat + '점';
            }
        }

        function renderCharts() {
            // 1. 도넛 차트
            const catMap = {};
            rawDataset.filter(d => d.document_type === 'receipt').forEach(d => {
                catMap[d.category] = (catMap[d.category] || 0) + (d.total_amount || 0);
            });
            const donutLabels = Object.keys(catMap);
            const donutValues = Object.values(catMap);

            Plotly.newPlot('chart-receipt-donut', [{
                values: donutValues,
                labels: donutLabels,
                type: 'pie',
                hole: 0.48,
                marker: { colors: ['#1B365D', '#00A896', '#028090', '#457B9D', '#A3BFD9', '#E63946', '#2A9D8F'] },
                textinfo: 'percent+label',
                hoverinfo: 'label+value+percent'
            }], {
                margin: { t: 10, b: 10, l: 10, r: 10 },
                showlegend: true,
                legend: { orientation: 'h', y: -0.2, x: 0.5, xanchor: 'center' }
            }, { responsive: true, displayModeBar: false });

            // 2. 바 차트
            const deptSatMap = {};
            const deptCntMap = {};
            rawDataset.filter(d => d.document_type === 'survey').forEach(d => {
                if (d.store_or_dept && d.satisfaction_score) {
                    deptSatMap[d.store_or_dept] = (deptSatMap[d.store_or_dept] || 0) + d.satisfaction_score;
                    deptCntMap[d.store_or_dept] = (deptCntMap[d.store_or_dept] || 0) + 1;
                }
            });
            const barDepts = Object.keys(deptSatMap);
            const barScores = barDepts.map(k => (deptSatMap[k] / deptCntMap[k]).toFixed(2));

            Plotly.newPlot('chart-survey-bar', [{
                x: barScores,
                y: barDepts,
                type: 'bar',
                orientation: 'h',
                marker: { color: '#00A896' },
                text: barScores.map(s => s + '점'),
                textposition: 'auto'
            }], {
                xaxis: { range: [0, 5.5], title: '평균 만족도 (1~5점)' },
                margin: { t: 10, b: 30, l: 80, r: 20 },
            }, { responsive: true, displayModeBar: false });

            // 3. 환경 비교
            Plotly.newPlot('chart-env-compare', [
                {
                    x: ['일반 고해상도', '노이즈 오염', '저해상도/흐림'],
                    y: [100.0, 100.0, 100.0],
                    name: '직접 성공률 (%)',
                    type: 'bar',
                    marker: { color: '#1B365D' }
                },
                {
                    x: ['일반 고해상도', '노이즈 오염', '저해상도/흐림'],
                    y: [98.8, 88.6, 82.4],
                    name: '평균 Confidence (환산 %)',
                    type: 'bar',
                    marker: { color: '#00A896' }
                }
            ], {
                barmode: 'group',
                yaxis: { range: [0, 115] },
                margin: { t: 10, b: 20, l: 30, r: 10 },
                legend: { orientation: 'h', y: 1.1, x: 1, xanchor: 'right' }
            }, { responsive: true, displayModeBar: false });
        }

        function renderTable() {
            const tbody = document.getElementById('table-body');
            tbody.innerHTML = '';

            const limitVal = document.getElementById('table-limit-select').value;
            const sliceCount = limitVal === 'ALL' ? currentData.length : parseInt(limitVal, 10);
            const displayRows = currentData.slice(0, sliceCount);

            displayRows.forEach(row => {
                const tr = document.createElement('tr');
                const isNormal = row.record_status === '정상추출';
                const statusHtml = '<span class="status-tag ' + (isNormal ? 'status-normal' : 'status-imputed') + '">' + row.record_status + '</span>';
                
                const valCol = row.document_type === 'receipt' 
                    ? '₩' + (row.total_amount || 0).toLocaleString()
                    : (row.satisfaction_score ? row.satisfaction_score + '점' : '-');

                tr.innerHTML = `
                    <td><strong>${row.record_id}</strong></td>
                    <td>${row.document_type}</td>
                    <td>${row.store_or_dept || '-'}</td>
                    <td>${row.category || '-'}</td>
                    <td>${String(row.doc_date || '').slice(0, 10)}</td>
                    <td>${valCol}</td>
                    <td>${row.handwritten_note || '-'}</td>
                    <td>${(row.confidence || 0).toFixed(4)}</td>
                    <td>${statusHtml}</td>
                    <td><button class="btn btn-outline" style="padding:0.25rem 0.5rem; font-size:0.75rem;" onclick="openDetailModal('${row.record_id}')">검사</button></td>
                `;
                tbody.appendChild(tr);
            });
        }

        window.openDetailModal = function(recId) {
            const item = rawDataset.find(d => d.record_id === recId);
            if (!item) return;

            document.getElementById('modal-title').textContent = '[' + item.record_id + '] ' + item.store_or_dept + ' 세부 검사';
            
            const origSrc = item.image_filename;
            const filename = origSrc.split('/').pop().split('\\\\').pop();
            const prepSrc = 'data/ocr/preprocessed_images/prep_' + filename;

            document.getElementById('modal-img-orig').src = origSrc;
            document.getElementById('modal-img-prep').src = prepSrc;

            document.getElementById('modal-meta').innerHTML = `
                <p>• <strong>문서 ID</strong>: ${item.record_id}</p>
                <p>• <strong>유형</strong>: ${item.document_type}</p>
                <p>• <strong>상호/부서</strong>: ${item.store_or_dept}</p>
                <p>• <strong>일자</strong>: ${String(item.doc_date).slice(0, 10)}</p>
                <p>• <strong>금액</strong>: ${item.total_amount ? '₩' + item.total_amount.toLocaleString() : '-'}</p>
                <p>• <strong>만족도</strong>: ${item.satisfaction_score ? item.satisfaction_score + '점' : '-'}</p>
                <p>• <strong>수기 메모</strong>: ${item.handwritten_note}</p>
                <p>• <strong>신뢰도</strong>: ${item.confidence}</p>
                <p>• <strong>처리 상태</strong>: ${item.record_status}</p>
            `;

            document.getElementById('image-modal').classList.add('active');
        };

        document.getElementById('modal-close-btn').addEventListener('click', () => {
            document.getElementById('image-modal').classList.remove('active');
        });
        window.addEventListener('click', (e) => {
            if (e.target.id === 'image-modal') {
                document.getElementById('image-modal').classList.remove('active');
            }
        });

        document.getElementById('filter-doc-type').addEventListener('change', () => {
            populateDeptFilter();
            applyFilters();
        });
        document.getElementById('filter-dept').addEventListener('change', applyFilters);
        document.getElementById('filter-status').addEventListener('change', applyFilters);
        document.getElementById('filter-quality').addEventListener('change', applyFilters);
        document.getElementById('table-search-input').addEventListener('input', applyFilters);
        document.getElementById('table-limit-select').addEventListener('change', renderTable);

        document.getElementById('btn-export-csv').addEventListener('click', () => {
            const headers = ['record_id', 'document_type', 'store_or_dept', 'category', 'doc_date', 'total_amount', 'satisfaction_score', 'handwritten_note', 'confidence', 'record_status'];
            let csv = headers.join(',') + '\\n';
            currentData.forEach(r => {
                csv += headers.map(h => '"' + String(r[h] || '').replace(/"/g, '""') + '"').join(',') + '\\n';
            });
            const blob = new Blob(['\\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'ocr_dashboard_filtered.csv';
            a.click();
        });

        populateDeptFilter();
        applyFilters();
    </script>
</body>
</html>
"""

def generate_static_dashboard():
    csv_path = "data/processed/ocr_cleaned_dataset.csv"
    if not os.path.exists(csv_path):
        excel_path = "data/processed/ocr_cleaned_dataset.xlsx"
        df = pd.read_excel(excel_path)
    else:
        df = pd.read_csv(csv_path)

    df_clean = df.copy()
    if 'doc_date' in df_clean.columns:
        df_clean['doc_date'] = df_clean['doc_date'].astype(str)
    
    dataset_json = df_clean.to_json(orient="records", force_ascii=False)

    final_html = HTML_TEMPLATE.replace("__DATASET_JSON__", dataset_json)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f" [완료] GitHub Pages 배포용 index.html 생성 완료 (크기: {len(final_html):,} bytes)")

if __name__ == "__main__":
    generate_static_dashboard()
