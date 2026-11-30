import streamlit as st
import pandas as pd
import folium
import json
import base64
import requests
from datetime import datetime

# ==============================================================================
# 🎨 [UI 및 기본 설정 영역] - 밝은 흑백 모노톤 & 동백꽃 갤러리 테마
# ==============================================================================
SITE_TITLE = "제주시 월평동 4·3 기억 숲"
SITE_SUBTITLE = "제주 4·3 당시 월평마을의 잃어버린 터와 주민들의 기억을 기록·보존하는 디지털 전시관입니다."

# 색상 설정 (밝은 흑백 모노톤 + 선명한 동백 레드 포인트)
COLOR_PRIMARY_BLACK = "#111827"  # 메인 차콜 블랙 (텍스트 및 강조)
COLOR_ACCENT_RED = "#E11D48"     # 선명한 동백꽃 레드 포인트
COLOR_BG_WHITE = "#FAFAFA"       # 밝고 깨끗한 화이트 그레이 배경
COLOR_CARD_BG = "#FFFFFF"        # 순백색 카드 배경
COLOR_BORDER = "#E4E4E7"         # 미니멀 라이트 그레이 테두리

# 코드 내장형 고화질 동백꽃 일러스트 (SVG)
CAMELLIA_SVG_HERO = """<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" style="width:100%; height:100%;">
<path d="M100 105 C65 75, 30 95, 45 135 C65 140, 90 125, 100 105 Z" fill="#1F2937" opacity="0.85"/>
<path d="M105 100 C135 65, 175 80, 160 120 C140 130, 115 118, 105 100 Z" fill="#374151" opacity="0.8"/>
<path d="M100 110 C80 145, 105 180, 130 160 C135 140, 120 120, 100 110 Z" fill="#111827" opacity="0.75"/>
<circle cx="100" cy="62" r="28" fill="#E11D48"/>
<circle cx="136" cy="88" r="28" fill="#BE123C"/>
<circle cx="122" cy="130" r="28" fill="#E11D48"/>
<circle cx="78" cy="130" r="28" fill="#BE123C"/>
<circle cx="64" cy="88" r="28" fill="#E11D48"/>
<circle cx="100" cy="76" r="20" fill="#FB7185" opacity="0.65"/>
<circle cx="120" cy="95" r="20" fill="#F43F5E" opacity="0.7"/>
<circle cx="112" cy="118" r="20" fill="#FB7185" opacity="0.65"/>
<circle cx="88" cy="118" r="20" fill="#F43F5E" opacity="0.7"/>
<circle cx="80" cy="95" r="20" fill="#FB7185" opacity="0.65"/>
<circle cx="100" cy="100" r="13" fill="#FACC15"/>
<circle cx="95" cy="95" r="2.5" fill="#FEF08A"/>
<circle cx="105" cy="96" r="2.5" fill="#FEF08A"/>
<circle cx="100" cy="105" r="2.5" fill="#FEF08A"/>
<circle cx="94" cy="103" r="2" fill="#CA8A04"/>
<circle cx="106" cy="103" r="2" fill="#CA8A04"/>
</svg>"""

CAMELLIA_ICON_SMALL = """<svg viewBox="0 0 40 40" width="20" height="20" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle; margin-right: 4px;">
<circle cx="20" cy="11" r="7" fill="#E11D48"/>
<circle cx="28" cy="17" r="7" fill="#BE123C"/>
<circle cx="25" cy="27" r="7" fill="#E11D48"/>
<circle cx="15" cy="27" r="7" fill="#BE123C"/>
<circle cx="12" cy="17" r="7" fill="#E11D48"/>
<circle cx="20" cy="20" r="4.5" fill="#FACC15"/>
</svg>"""

# ==============================================================================
# 1. 페이지 기본 설정 및 커스텀 CSS
# ==============================================================================
st.set_page_config(
    page_title=SITE_TITLE,
    page_icon="🌺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(f"""
<style>
    header[data-testid="stHeader"],
    footer,
    #MainMenu,
    div[class*="viewerBadge"],
    div[class*="StatusWidget"],
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    div[data-testid="stStatusWidget"],
    a[href*="streamlit.io"] {{
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        position: fixed !important;
        bottom: -9999px !important;
    }}

    .stApp {{
        background-color: {COLOR_BG_WHITE};
        color: {COLOR_PRIMARY_BLACK};
    }}
    .block-container {{
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 1.2rem !important;
        padding-right: 1.2rem !important;
        max-width: 1080px;
    }}

    .hero-banner {{
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #FFFFFF 0%, #F4F4F5 100%);
        border: 1px solid {COLOR_BORDER};
        border-top: 4px solid {COLOR_PRIMARY_BLACK};
        padding: 2.4rem 2rem;
        border-radius: 18px;
        color: {COLOR_PRIMARY_BLACK};
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.04);
    }}
    .hero-content {{
        position: relative;
        z-index: 2;
        max-width: 76%;
    }}
    .hero-flower {{
        position: absolute;
        right: 24px;
        top: 50%;
        transform: translateY(-50%);
        width: 155px;
        height: 155px;
        z-index: 1;
        opacity: 0.95;
        pointer-events: none;
    }}
    .hero-badge {{
        display: inline-flex;
        align-items: center;
        background-color: #FFF1F2;
        border: 1px solid #FECDD3;
        color: {COLOR_ACCENT_RED};
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 700;
        margin-bottom: 0.85rem;
    }}
    .hero-title {{
        font-size: 2.05rem;
        font-weight: 900;
        color: {COLOR_PRIMARY_BLACK};
        margin: 0 0 0.6rem 0;
        letter-spacing: -0.8px;
        word-break: keep-all;
    }}
    .hero-desc {{
        font-size: 0.98rem;
        color: #52525B;
        margin: 0;
        line-height: 1.55;
        word-break: keep-all;
    }}

    .stat-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 1.4rem;
    }}
    .stat-box {{
        background: {COLOR_CARD_BG};
        border: 1px solid {COLOR_BORDER};
        border-radius: 14px;
        padding: 1.1rem 1rem;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.02);
    }}
    .stat-label {{
        font-size: 0.8rem;
        font-weight: 600;
        color: #71717A;
        margin-bottom: 5px;
    }}
    .stat-val {{
        font-size: 1.25rem;
        font-weight: 800;
        color: {COLOR_PRIMARY_BLACK};
    }}

    .archive-card {{
        background-color: {COLOR_CARD_BG};
        border: 1px solid {COLOR_BORDER};
        border-radius: 14px;
        padding: 1.35rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 14px rgba(0,0,0,0.025);
        word-break: keep-all;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .archive-card:hover {{
        border-color: #A1A1AA;
        box-shadow: 0 6px 20px rgba(0,0,0,0.05);
    }}
    .cat-badge {{
        display: inline-block;
        background-color: #18181B;
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: -0.2px;
    }}
    .meta-text {{
        color: #71717A;
        font-size: 0.82rem;
        margin-top: 0.65rem;
        padding-top: 0.55rem;
        border-top: 1px dashed #E4E4E7;
        line-height: 1.4;
    }}

    button[data-baseweb="tab"] {{
        font-weight: 700 !important;
        color: #52525B !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {COLOR_ACCENT_RED} !important;
    }}

    @media (max-width: 768px) {{
        .block-container {{
            padding-top: 0.9rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
        }}
        .hero-banner {{
            padding: 1.5rem 1.2rem;
            border-radius: 14px;
        }}
        .hero-content {{
            max-width: 100%;
        }}
        .hero-flower {{
            width: 95px;
            height: 95px;
            right: -10px;
            top: 14px;
            transform: none;
            opacity: 0.25;
        }}
        .hero-badge {{
            font-size: 0.74rem;
            padding: 3px 9px;
        }}
        .hero-title {{
            font-size: 1.45rem !important;
            line-height: 1.3;
        }}
        .hero-desc {{
            font-size: 0.88rem !important;
        }}
        .stat-grid {{
            grid-template-columns: repeat(2, 1fr);
            gap: 8px;
        }}
        .stat-box {{
            padding: 0.8rem;
        }}
        .stat-val {{
            font-size: 1.05rem;
        }}
        .archive-card {{
            padding: 1.05rem;
        }}
        button[data-baseweb="tab"] p {{
            font-size: 0.84rem !important;
        }}
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. 깃허브(GitHub) 연동 데이터 영구 저장 및 불러오기 함수 (자료 + 유적지 핀)
# ==============================================================================
DEFAULT_RECORDS = [
    {
        "id": "rec_001",
        "title": "1948년 11월 월평마을 소개령과 잃어버린 웃동네 터 조사",
        "category": "문서/사료",
        "location": "월평 웃동네 옛터",
        "year": "1948",
        "author": "월평동 4·3 조사팀",
        "source": "제주4·3사건진상조사보고서 및 마을 원로 구술 채록",
        "summary": "중산간 지역 소개령 당시 월평마을 상단부(웃동네) 가옥 전소 경위와 주민 피난 경로를 정리한 기초 조사 자료입니다.",
        "content": "1948년 11월 중순, 해안선으로부터 5km 이상 떨어진 중산간 마을에 대한 강경 진압 작전과 소개령이 내려지면서 월평동 웃동네 일대 40여 가구가 전소되었습니다.\n\n당시 주민들은 아라동과 영평동 방면, 또는 해안가 친척 집으로 흩어져 피난 생활을 이어갔으며, 현재도 대나무 숲과 팽나무 주변으로 옛 집터의 올레길과 돌담 흔적이 남아 있습니다.",
        "image_url": "",
        "published": True,
        "created_at": "2026-11-10"
    },
    {
        "id": "rec_002",
        "title": "월평 본동 옛 성담(방어벽) 축조 및 주민 동원 기록",
        "category": "현장 사진",
        "location": "월평마을 본동 옛터",
        "year": "1949",
        "author": "현장기록반",
        "source": "제주시 월평동 향토지 및 현장 답사 기록",
        "summary": "1949년 초 마을 외곽을 둘러싸고 쌓았던 전략촌 성담의 잔존 구간과 당시 주민들의 보초 동원 실태를 기록했습니다.",
        "content": "소개령 이후 남아 있던 본동 주민들은 마을 외곽에 높이 약 2~3m 규모의 돌담(성담)을 쌓도록 동원되었습니다.\n\n현재 마을 안길 일부 구간에는 당시 쌓았던 겹담 형태의 성담 하단부가 보존되어 있어, 당시 마을의 긴박했던 상황을 증언하고 있습니다.",
        "image_url": "",
        "published": True,
        "created_at": "2026-11-11"
    },
    {
        "id": "rec_003",
        "title": "[구술채록] '불탄 집터에 다시 돌담을 쌓기까지' - 월평동 어르신 증언",
        "category": "구술 증언",
        "location": "월평동 마을회관 일대",
        "year": "1950",
        "author": "구술기록단",
        "source": "2025년 월평동 4·3 생애사 구술 프로젝트",
        "summary": "유년 시절 4·3을 겪은 월평동 원로 주민의 피난 기억과 1950년대 마을 재건 과정에 대한 생생한 증언입니다.",
        "content": "\"그때는 밤마다 총소리가 들려서 밭담 밑에 숨어 지냈지. 나중에 마을이 다시 복구될 때도 터만 남아 있어서 처음부터 돌을 하나씩 날라 집을 다시 지었어.\"\n\n본 기록은 구술자의 동의를 얻어 원문의 제주어 어휘를 최대한 살려 채록하였습니다.",
        "image_url": "",
        "published": True,
        "created_at": "2026-11-12"
    }
]

DEFAULT_LOCATIONS = [
    {
        "id": "loc_001",
        "name": "월평마을 본동 옛터",
        "lat": 33.4735,
        "lon": 126.5592,
        "period": "1948 ~ 1950년대",
        "summary": "4·3 당시 마을 중심지로, 1949년 전략촌 성담 축조의 중심 구역입니다.",
        "detail": "월평마을 본동은 1948년 말 중산간 소개령 이후에도 일부 주민들이 남아 생활하며 마을을 지켰던 중심 공간입니다. 1949년 초 마을 외곽을 두르는 방어용 돌담(성담)이 축조되었으며, 현재도 옛 안길과 팽나무 주변에 당시의 생활 흔적이 남아 있습니다.",
        "image_url": ""
    },
    {
        "id": "loc_002",
        "name": "월평 웃동네 잃어버린 마을 터",
        "lat": 33.4678,
        "lon": 126.5615,
        "period": "1948년 11월 전소",
        "summary": "1948년 11월 중산간 소개령 당시 전소되어 복구되지 못한 옛 집터 일대입니다.",
        "detail": "본동 위쪽 중산간 경사면에 자리 잡고 있던 자연마을(웃동네)입니다. 1948년 11월 강경 진압 작전과 소개령으로 40여 가구가 불에 타 소실되었고, 사건 이후에도 주민들이 다시 돌아오지 못하면서 '잃어버린 마을'로 남게 되었습니다.",
        "image_url": ""
    },
    {
        "id": "loc_003",
        "name": "월평 옛 성담(방어벽) 잔존 구간",
        "lat": 33.4748,
        "lon": 126.5570,
        "period": "1949년 초 축조",
        "summary": "주민들이 동원되어 쌓았던 마을 외곽 방어용 돌담 흔적이 남아 있는 곳입니다.",
        "detail": "토벌대와 무장대의 충돌이 빈번하던 시기, 주민들이 직접 돌을 날라 높이 2~3m 규모로 쌓았던 성담의 일부 구간입니다. 일반 밭담보다 두껍고 촘촘하게 쌓아 올린 겹담 구조가 특징입니다.",
        "image_url": ""
    },
    {
        "id": "loc_004",
        "name": "월평동 마을회관 및 구술 채록 거점",
        "lat": 33.4729,
        "lon": 126.5585,
        "period": "현재 기록 거점",
        "summary": "월평동 원로 주민들의 4·3 기억과 생애사 구술 기록이 모이는 공간입니다.",
        "detail": "오늘날 월평동 주민들이 모여 마을의 역사를 나누고, 4·3을 직접 겪은 어르신들의 생애사와 증언을 채록·보존하는 거점 공간입니다.",
        "image_url": ""
    }
]

def github_api_available():
    return all(k in st.secrets for k in ["GITHUB_TOKEN", "GITHUB_REPO"])

def load_json_from_github(file_path, default_data, session_key):
    if not github_api_available():
        if session_key not in st.session_state:
            st.session_state[session_key] = [item.copy() for item in default_data]
        return st.session_state[session_key]

    token = st.secrets["GITHUB_TOKEN"]
    repo = st.secrets["GITHUB_REPO"]
    url = f"https://api.github.com/repos/{repo}/contents/{file_path}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
    res = requests.get(url, headers=headers)

    if res.status_code == 200:
        content = base64.b64decode(res.json()["content"]).decode("utf-8")
        return json.loads(content)
    else:
        return [item.copy() for item in default_data]

def save_json_to_github(file_path, data, commit_msg, session_key):
    if not github_api_available():
        st.session_state[session_key] = data
        return True

    token = st.secrets["GITHUB_TOKEN"]
    repo = st.secrets["GITHUB_REPO"]
    url = f"https://api.github.com/repos/{repo}/contents/{file_path}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}

    get_res = requests.get(url, headers=headers)
    sha = get_res.json().get("sha") if get_res.status_code == 200 else None

    encoded = base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
    payload = {"message": commit_msg, "content": encoded}
    if sha:
        payload["sha"] = sha

    put_res = requests.put(url, headers=headers, json=payload)
    return put_res.status_code in [200, 201]

def upload_image_to_github(uploaded_file):
    if not github_api_available() or uploaded_file is None:
        return ""

    token = st.secrets["GITHUB_TOKEN"]
    repo = st.secrets["GITHUB_REPO"]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"images/{timestamp}_{uploaded_file.name}"
    url = f"https://api.github.com/repos/{repo}/contents/{safe_name}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}

    encoded = base64.b64encode(uploaded_file.getvalue()).decode("utf-8")
    payload = {"message": f"Upload image {safe_name}", "content": encoded}
    res = requests.put(url, headers=headers, json=payload)

    if res.status_code in [200, 201]:
        return f"https://raw.githubusercontent.com/{repo}/main/{safe_name}"
    return ""

# 장소 상세 설명 모달 창 (@st.dialog)
@st.dialog("📍 유적지 상세 기록", width="large")
def open_location_modal(loc):
    st.markdown(f"<span class='cat-badge'>{loc.get('period', '제주 4·3 유적')}</span>", unsafe_allow_html=True)
    st.markdown(f"### {loc['name']}")
    st.markdown("---")
    if loc.get("image_url"):
        st.image(loc["image_url"], caption=loc["name"], use_container_width=True)
    st.markdown(f"**핵심 요약:** {loc['summary']}")
    st.write(loc.get("detail", loc["summary"]))

# ==============================================================================
# 3. 세션 상태 및 권한(관리자 로그인) 관리
# ==============================================================================
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

records = load_json_from_github("data/records.json", DEFAULT_RECORDS, "local_records")
locations_data = load_json_from_github("data/locations.json", DEFAULT_LOCATIONS, "local_locations")
visible_records = records if st.session_state.is_admin else [r for r in records if r.get("published", True)]

# ==============================================================================
# 4. 상단 헤더 & 관계자 로그인 바
# ==============================================================================
top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    st.markdown(f"<div style='padding-top:6px; font-size:0.85rem; color:#52525B; font-weight:600;'>{CAMELLIA_ICON_SMALL} JEJU 4·3 REGIONAL ARCHIVE &nbsp;|&nbsp; 제주시 월평동</div>", unsafe_allow_html=True)
with top_col2:
    if st.session_state.is_admin:
        if st.button("🔓 로그아웃", use_container_width=True):
            st.session_state.is_admin = False
            st.rerun()
    else:
        with st.popover("🔐 관계자 로그인", use_container_width=True):
            st.markdown("**관계자 전용 로그인**")
            st.caption("일반 시청자는 로그인 없이 모든 공개 자료를 열람할 수 있습니다.")
            input_id = st.text_input("아이디", key="login_id")
            input_pw = st.text_input("비밀번호", type="password", key="login_pw")
            if st.button("로그인", type="primary", use_container_width=True):
                admin_id = st.secrets.get("ADMIN_ID", "admin_wolpyeong")
                admin_pw = st.secrets.get("ADMIN_PW", "43jeju1948")
                if input_id == admin_id and input_pw == admin_pw:
                    st.session_state.is_admin = True
                    st.success("관계자 모드로 전환되었습니다.")
                    st.rerun()
                else:
                    st.error("아이디 또는 비밀번호가 일치하지 않습니다.")

st.markdown(f"""<div class="hero-banner">
<div class="hero-content">
<div class="hero-badge">{CAMELLIA_ICON_SMALL} 기억과 평화의 디지털 아카이브</div>
<h1 class="hero-title">{SITE_TITLE}</h1>
<p class="hero-desc">{SITE_SUBTITLE}</p>
</div>
<div class="hero-flower">{CAMELLIA_SVG_HERO}</div>
</div>""", unsafe_allow_html=True)

# ==============================================================================
# 5. 메인 탭 메뉴 구성
# ==============================================================================
tab_names = ["🏠 홈", "📚 자료 목록", "🗺️ 유적지 지도", "⏳ 사건 연표"]
if st.session_state.is_admin:
    tab_names.append("✍️ 자료 등록·관리")

tabs = st.tabs(tab_names)

# [탭 1] 아카이브 홈
with tabs[0]:
    mode_text = "관계자 편집" if st.session_state.is_admin else "누구나 열람"
    st.markdown(f"""
    <div class="stat-grid">
        <div class="stat-box"><div class="stat-label">전체 등록 사료</div><div class="stat-val">{len(visible_records)}건</div></div>
        <div class="stat-box"><div class="stat-label">조사 권역</div><div class="stat-val">{len(locations_data)}개 주요 터</div></div>
        <div class="stat-box"><div class="stat-label">기록 시기</div><div class="stat-val">1947 ~ 현재</div></div>
        <div class="stat-box"><div class="stat-label">열람 권한</div><div class="stat-val">{mode_text}</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"<h3 style='font-size:1.2rem; font-weight:800; color:#111827; margin-bottom:0.8rem;'>{CAMELLIA_ICON_SMALL} 등록된 월평동 4·3 기록</h3>", unsafe_allow_html=True)
    for rec in visible_records[:3]:
        status_tag = "" if rec.get("published", True) else " 🔒 [비공개 임시저장]"
        st.markdown(f"""
        <div class="archive-card">
            <span class="cat-badge">{rec['category']}</span> <span style="color:{COLOR_ACCENT_RED}; font-weight:700; font-size:0.85rem;">{status_tag}</span>
            <h4 style="margin: 10px 0 6px 0; color:{COLOR_PRIMARY_BLACK}; font-size:1.12rem; font-weight:800;">{rec['title']}</h4>
            <p style="margin: 0; color:#3F3F46; font-size:0.94rem; line-height:1.5;">{rec['summary']}</p>
            <div class="meta-text">📍 {rec['location']} &nbsp;|&nbsp; 📅 {rec['year']}년 &nbsp;|&nbsp; ✍️ {rec['author']}</div>
        </div>
        """, unsafe_allow_html=True)

# [탭 2] 자료 목록 및 상세 열람
with tabs[1]:
    f_col1, f_col2 = st.columns([1, 2])
    with f_col1:
        selected_cat = st.selectbox("자료 유형 필터", ["전체", "문서/사료", "현장 사진", "구술 증언", "논문/기사"])
    with f_col2:
        search_kw = st.text_input("키워드 검색", placeholder="예: 웃동네, 성담, 소개령...")

    filtered = visible_records
    if selected_cat != "전체":
        filtered = [r for r in filtered if r["category"] == selected_cat]
    if search_kw:
        kw = search_kw.lower()
        filtered = [r for r in filtered if kw in r["title"].lower() or kw in r["content"].lower() or kw in r["location"].lower()]

    st.caption(f"총 **{len(filtered)}건**의 기록이 검색되었습니다.")

    for rec in filtered:
        badge = "" if rec.get("published", True) else "🔒 [임시저장] "
        with st.expander(f"{badge}[{rec['category']}] {rec['title']} ({rec['year']}년)"):
            st.markdown(f"**요약:** {rec['summary']}")
            st.markdown("---")
            if rec.get("image_url"):
                st.image(rec["image_url"], caption=rec["title"], use_container_width=True)
            st.write(rec["content"])
            st.info(f"📌 **출처:** {rec['source']} | **작성:** {rec['author']} | **등록일:** {rec['created_at']}")

# [탭 3] 월평동 유적지 지도 (핀 클릭 시 상세 카드 창 표시 + 하단 모달 창 열기)
with tabs[2]:
    st.markdown(f"<h3 style='font-size:1.2rem; font-weight:800; color:#111827;'>{CAMELLIA_ICON_SMALL} 제주시 월평동 4·3 주요 조사 지점</h3>", unsafe_allow_html=True)
    st.caption("지도 위의 핀을 누르면 상세 설명 창이 열리며, 아래 목록 버튼으로 큰 창에서도 볼 수 있습니다.")

    center_lat = sum(l["lat"] for l in locations_data) / len(locations_data) if locations_data else 33.4718
    center_lon = sum(l["lon"] for l in locations_data) / len(locations_data) if locations_data else 126.5595

    m = folium.Map(location=[center_lat, center_lon], zoom_start=15)
    for loc in locations_data:
        img_html = f"<img src='{loc['image_url']}' style='width:100%; border-radius:8px; margin:8px 0; max-height:140px; object-fit:cover;'/>" if loc.get("image_url") else ""
        popup_html = f"""
        <div style="font-family: sans-serif; width: 240px; line-height: 1.45; word-break: keep-all;">
            <span style="background:#18181B; color:#fff; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:bold;">{loc.get('period', '4·3 유적')}</span>
            <h4 style="margin:6px 0 4px 0; font-size:15px; color:#111827;">{loc['name']}</h4>
            {img_html}
            <p style="margin:0; font-size:12.5px; color:#3F3F46;">{loc.get('detail', loc['summary'])}</p>
        </div>
        """
        folium.Marker(
            [loc["lat"], loc["lon"]],
            popup=folium.Popup(popup_html, max_width=270),
            tooltip=loc["name"],
            icon=folium.Icon(color="red", icon="info-sign")
        ).add_to(m)

    st.components.v1.html(m._repr_html_(), height=420)

    st.markdown("#### 📌 등록된 유적지 목록 (큰 창으로 상세 보기)")
    loc_cols = st.columns(2)
    for idx, loc in enumerate(locations_data):
        with loc_cols[idx % 2]:
            st.markdown(f"""
            <div class="archive-card" style="padding: 1rem; margin-bottom: 0.5rem;">
                <span class="cat-badge">{loc.get('period', '조사 지점')}</span>
                <h4 style="margin: 8px 0 4px 0; font-size:1rem; font-weight:800; color:{COLOR_PRIMARY_BLACK};">📍 {loc['name']}</h4>
                <p style="margin: 0; font-size:0.86rem; color:#52525B;">{loc['summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"🔍 '{loc['name']}' 상세 설명 창 열기", key=f"open_loc_{loc['id']}", use_container_width=True):
                open_location_modal(loc)

# [탭 4] 사건 연표
with tabs[3]:
    st.markdown(f"<h3 style='font-size:1.2rem; font-weight:800; color:#111827;'>{CAMELLIA_ICON_SMALL} 제주시 월평동 4·3 주요 연표</h3>", unsafe_allow_html=True)
    timeline_items = [
        ("1947년 3월", "3·1절 발포 사건 이후 제주 전역 긴장 고조 및 월평마을 내 청년 활동 전개"),
        ("1948년 11월", "중산간 지역 강경 진압 작전 및 소개령 발령 — 월평 웃동네 일대 가옥 전소 및 주민 피난"),
        ("1949년 초", "해안·중간 지대 전략촌화 정책에 따라 월평 본동 외곽 성담 축조 및 보초 동원"),
        ("1950년대 중반", "한라산 금족령 해제 이후 월평마을 본동 중심의 주민 귀환 및 마을 재건"),
        ("2020년대 ~ 현재", "월평동 4·3 유적지 기초 조사, 잃어버린 마을 터 기록화 및 주민 구술 채록 사업 진행")
    ]
    for period, event in timeline_items:
        st.markdown(f"""
        <div class="archive-card" style="border-left: 4px solid {COLOR_ACCENT_RED}; padding: 1.05rem 1.25rem;">
            <strong style="color:{COLOR_ACCENT_RED}; font-size:1.02rem;">{CAMELLIA_ICON_SMALL} {period}</strong>
            <p style="margin: 6px 0 0 0; color:#27272A; line-height:1.5;">{event}</p>
        </div>
        """, unsafe_allow_html=True)

# [탭 5] 관계자 전용 자료 등록 및 수정/삭제 + 지도 핀 추가/수정/삭제
if st.session_state.is_admin:
    with tabs[4]:
        admin_tab1, admin_tab2 = st.tabs(["📚 조사 자료 등록·수정", "📍 유적지 지도 핀 추가·수정·삭제"])

        # 서브탭 1: 자료 등록 및 수정/삭제
        with admin_tab1:
            st.subheader("✍️ 새 조사 자료 업로드")
            with st.form("upload_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                new_title = c1.text_input("자료 제목 *", placeholder="예: 월평동 냇가 일대 유적 현장 답사 보고")
                new_cat = c2.selectbox("자료 유형 *", ["문서/사료", "현장 사진", "구술 증언", "논문/기사"])

                c3, c4, c5 = st.columns(3)
                new_loc = c3.text_input("관련 장소", value="제주시 월평동")
                new_year = c4.text_input("사건/자료 연도", value="1948")
                new_author = c5.text_input("작성자/조사팀", value="월평동 4·3 조사팀")

                new_source = st.text_input("자료 출처 / 참고문헌", placeholder="예: 제주4·3평화재단 아카이브, 현장 직접 촬영 등")
                new_summary = st.text_input("한 줄 요약 *", placeholder="목록 카드에 표시될 핵심 요약 문장을 적어주세요.")
                new_content = st.text_area("상세 본문 내용 *", height=180, placeholder="조사한 상세 기록이나 구술 내용을 입력하세요.")
                new_image = st.file_uploader("현장 사진 또는 문서 스캔본 첨부 (선택)", type=["png", "jpg", "jpeg"])
                is_published = st.checkbox("즉시 시청자에게 공개하기 (체크 해제 시 비공개 임시저장)", value=True)

                submitted = st.form_submit_button("📥 아카이브에 저장하기", type="primary")
                if submitted:
                    if not new_title or not new_summary or not new_content:
                        st.warning("제목, 한 줄 요약, 상세 본문 내용은 필수 입력 항목입니다.")
                    else:
                        with st.spinner("자료를 저장하는 중입니다..."):
                            img_url = upload_image_to_github(new_image)
                            new_item = {
                                "id": f"rec_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                                "title": new_title,
                                "category": new_cat,
                                "location": new_loc,
                                "year": new_year,
                                "author": new_author,
                                "source": new_source if new_source else "자체 조사 기록",
                                "summary": new_summary,
                                "content": new_content,
                                "image_url": img_url,
                                "published": is_published,
                                "created_at": datetime.now().strftime("%Y-%m-%d")
                            }
                            records.insert(0, new_item)
                            if save_json_to_github("data/records.json", records, f"Add record: {new_title}", "local_records"):
                                st.success("새 자료가 성공적으로 저장되었습니다!")
                                st.rerun()
                            else:
                                st.error("저장 중 오류가 발생했습니다. Secrets 설정을 확인해 주세요.")

            st.markdown("---")
            st.subheader("🗂️ 기존 등록 자료 수정 / 삭제 관리")
            for idx, rec in enumerate(records):
                with st.expander(f"관리: {rec['title']} ({'공개중' if rec.get('published', True) else '비공개'})"):
                    edit_title = st.text_input("제목 수정", value=rec["title"], key=f"t_{rec['id']}")
                    edit_summary = st.text_input("요약 수정", value=rec["summary"], key=f"s_{rec['id']}")
                    edit_content = st.text_area("본문 수정", value=rec["content"], key=f"c_{rec['id']}")
                    edit_pub = st.checkbox("공개 상태 유지", value=rec.get("published", True), key=f"p_{rec['id']}")

                    b1, b2 = st.columns([1, 5])
                    if b1.button("💾 수정 저장", key=f"save_{rec['id']}"):
                        records[idx]["title"] = edit_title
                        records[idx]["summary"] = edit_summary
                        records[idx]["content"] = edit_content
                        records[idx]["published"] = edit_pub
                        save_json_to_github("data/records.json", records, f"Edit record: {edit_title}", "local_records")
                        st.success("수정되었습니다.")
                        st.rerun()
                    if b2.button("🗑️ 삭제", key=f"del_{rec['id']}"):
                        records.pop(idx)
                        save_json_to_github("data/records.json", records, f"Delete record: {rec['title']}", "local_records")
                        st.warning("삭제되었습니다.")
                        st.rerun()

        # 서브탭 2: 지도 위 클릭으로 좌표 확인 후 새 핀 추가 & 기존 핀 수정/삭제
        with admin_tab2:
            st.subheader("📍 새 유적지 지도 핀 추가")
            st.caption("아래 지도에서 원하는 위치를 클릭하면 그 자리에 위도·경도 좌표 말풍선이 바로 뜹니다. 확인된 숫자를 아래 칸에 입력해 주세요.")

            pick_map = folium.Map(location=[33.4718, 126.5595], zoom_start=15)
            for loc in locations_data:
                folium.Marker(
                    [loc["lat"], loc["lon"]],
                    tooltip=f"기존 핀: {loc['name']}",
                    icon=folium.Icon(color="red", icon="info-sign")
                ).add_to(pick_map)
            pick_map.add_child(folium.LatLngPopup())
            st.components.v1.html(pick_map._repr_html_(), height=340)

            with st.form("add_pin_form", clear_on_submit=True):
                c_lat, c_lon = st.columns(2)
                pin_lat = c_lat.number_input("위도 (지도 클릭 시 표시되는 첫 번째 숫자) *", value=33.472000, format="%.6f", step=0.0001)
                pin_lon = c_lon.number_input("경도 (지도 클릭 시 표시되는 두 번째 숫자) *", value=126.559000, format="%.6f", step=0.0001)

                p1, p2 = st.columns(2)
                pin_name = p1.text_input("장소 이름 *", placeholder="예: 월평동 옛 주둔소 터")
                pin_period = p2.text_input("시기/분류", value="1948년 유적")

                pin_summary = st.text_input("한 줄 요약 *", placeholder="목록 카드에 짧게 표시될 설명")
                pin_detail = st.text_area("상세 설명 (핀 클릭 시 새 창에 표시됨) *", height=140, placeholder="이 장소의 4·3 당시 역사와 현재 남아 있는 흔적을 자세히 적어주세요.")
                pin_image = st.file_uploader("현장 사진 첨부 (선택)", type=["png", "jpg", "jpeg"], key="pin_img_uploader")

                pin_submitted = st.form_submit_button("📌 지도에 핀 추가하기", type="primary")
                if pin_submitted:
                    if not pin_name or not pin_summary or not pin_detail:
                        st.warning("장소 이름, 한 줄 요약, 상세 설명을 모두 입력해 주세요.")
                    else:
                        with st.spinner("지도 핀을 저장하는 중입니다..."):
                            pin_img_url = upload_image_to_github(pin_image)
                            new_pin = {
                                "id": f"loc_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                                "name": pin_name,
                                "lat": float(pin_lat),
                                "lon": float(pin_lon),
                                "period": pin_period,
                                "summary": pin_summary,
                                "detail": pin_detail,
                                "image_url": pin_img_url
                            }
                            locations_data.append(new_pin)
                            if save_json_to_github("data/locations.json", locations_data, f"Add map pin: {pin_name}", "local_locations"):
                                st.success(f"'{pin_name}' 핀이 지도에 추가되었습니다!")
                                st.rerun()
                            else:
                                st.error("저장 중 오류가 발생했습니다.")

            st.markdown("---")
            st.subheader("🗂️ 기존 등록 지도 핀 수정 / 삭제 관리")
            for idx, loc in enumerate(locations_data):
                with st.expander(f"핀 관리: {loc['name']} ({loc.get('period', '4·3 유적')})"):
                    ep1, ep2 = st.columns(2)
                    edit_pin_name = ep1.text_input("장소 이름 수정", value=loc["name"], key=f"pname_{loc['id']}")
                    edit_pin_period = ep2.text_input("시기/분류 수정", value=loc.get("period", "1948년 유적"), key=f"pperiod_{loc['id']}")

                    elat_col, elon_col = st.columns(2)
                    edit_pin_lat = elat_col.number_input("위도 (lat) 수정", value=float(loc["lat"]), format="%.6f", step=0.0001, key=f"plat_{loc['id']}")
                    edit_pin_lon = elon_col.number_input("경도 (lon) 수정", value=float(loc["lon"]), format="%.6f", step=0.0001, key=f"plon_{loc['id']}")

                    edit_pin_summary = st.text_input("한 줄 요약 수정", value=loc["summary"], key=f"psummary_{loc['id']}")
                    edit_pin_detail = st.text_area("상세 설명 수정", value=loc.get("detail", loc["summary"]), height=120, key=f"pdetail_{loc['id']}")
                    edit_pin_image = st.file_uploader("현장 사진 교체 (선택 - 미첨부 시 기존 사진 유지)", type=["png", "jpg", "jpeg"], key=f"pimg_{loc['id']}")

                    pb1, pb2 = st.columns([1, 5])
                    if pb1.button("💾 핀 수정 저장", key=f"save_pin_{loc['id']}"):
                        updated_img_url = upload_image_to_github(edit_pin_image) if edit_pin_image else loc.get("image_url", "")
                        locations_data[idx]["name"] = edit_pin_name
                        locations_data[idx]["period"] = edit_pin_period
                        locations_data[idx]["lat"] = float(edit_pin_lat)
                        locations_data[idx]["lon"] = float(edit_pin_lon)
                        locations_data[idx]["summary"] = edit_pin_summary
                        locations_data[idx]["detail"] = edit_pin_detail
                        locations_data[idx]["image_url"] = updated_img_url
                        if save_json_to_github("data/locations.json", locations_data, f"Edit map pin: {edit_pin_name}", "local_locations"):
                            st.success("핀 정보가 수정되었습니다.")
                            st.rerun()
                        else:
                            st.error("수정 저장 중 오류가 발생했습니다.")
                    if pb2.button("🗑️ 핀 삭제", key=f"del_pin_{loc['id']}"):
                        locations_data.pop(idx)
                        save_json_to_github("data/locations.json", locations_data, f"Delete map pin: {loc['name']}", "local_locations")
                        st.warning("핀이 삭제되었습니다.")
                        st.rerun()
