import streamlit as st
import pandas as pd
import os
import zipfile
import re
import glob
import subprocess
import base64
import time
import shutil
from pdfminer.high_level import extract_text
import docx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import plotly.graph_objects as go
import plotly.express as px

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(page_title="ATS Score Dashboard", layout="wide", initial_sidebar_state="expanded")

# ============================================================
# GLOBAL CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

[data-testid="stAppViewContainer"] {
    background: #0f1117;
    font-family: 'DM Sans', sans-serif;
}
[data-testid="stAppViewContainer"] > .main > .block-container {
    padding: 2rem 2.5rem 4rem;
    max-width: 1400px;
}

[data-testid="stSidebar"] {
    background: #16181f !important;
    border-right: 1px solid #2a2d3a;
}
[data-testid="stSidebar"] * { color: #c9cdd6 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #ffffff !important; }
[data-testid="stSidebar"] .stTextArea textarea,
[data-testid="stSidebar"] .stSelectbox > div > div,
[data-testid="stSidebar"] .stFileUploader {
    background: #1e2130 !important;
    border: 1px solid #2e3247 !important;
    border-radius: 10px !important;
    color: #e0e3ed !important;
}

h1, h2, h3, h4 { font-family: 'Syne', sans-serif !important; }
.main-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.1rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.5px;
    margin-bottom: 0.2rem;
}
.main-subtitle {
    font-size: 0.95rem;
    color: #6b7280;
    margin-bottom: 1.8rem;
    font-weight: 400;
}

.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #4f87ff;
    margin-bottom: 0.6rem;
}
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #f0f2f8;
    margin-bottom: 1.2rem;
}

/* ── Metric Cards ── */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 2rem;
}
.metric-card {
    background: #1a1d27;
    border: 1px solid #252836;
    border-radius: 16px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 16px 16px 0 0;
}
.metric-card.blue::before  { background: linear-gradient(90deg, #4f87ff, #7b5ea7); }
.metric-card.green::before { background: linear-gradient(90deg, #10b981, #34d399); }
.metric-card.red::before   { background: linear-gradient(90deg, #ef4444, #f87171); }
.metric-card.gold::before  { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.metric-card.teal::before  { background: linear-gradient(90deg, #06b6d4, #22d3ee); }
.metric-card:hover { transform: translateY(-2px); box-shadow: 0 8px 30px rgba(0,0,0,0.3); }
.metric-icon { font-size: 1.6rem; margin-bottom: 10px; display: block; }
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1;
    margin-bottom: 4px;
}
.metric-card.green .metric-value { color: #34d399; }
.metric-card.red   .metric-value { color: #f87171; }
.metric-card.blue  .metric-value { color: #7db3ff; }
.metric-card.gold  .metric-value { color: #fbbf24; }
.metric-card.teal  .metric-value { color: #22d3ee; }
.metric-label {
    font-size: 0.8rem;
    color: #6b7280;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── TOP CANDIDATE SPOTLIGHT CARD ── */
.top-candidate-spotlight {
    background: linear-gradient(135deg, #0a1f10 0%, #111827 60%, #1a1d27 100%);
    border: 2px solid #10b981;
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.top-candidate-spotlight::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 160px; height: 160px;
    background: radial-gradient(circle, #10b98133, transparent 70%);
    border-radius: 50%;
}
.spotlight-crown { font-size: 2.5rem; margin-bottom: 8px; display: block; }
.spotlight-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #10b981;
    margin-bottom: 6px;
}
.spotlight-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 12px;
}
.spotlight-stats { display: flex; gap: 24px; flex-wrap: wrap; }
.spotlight-stat {
    background: #1a2e22;
    border: 1px solid #10b98144;
    border-radius: 10px;
    padding: 10px 18px;
    text-align: center;
}
.spotlight-stat-val {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    color: #10b981;
}
.spotlight-stat-lbl { font-size: 0.72rem; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; }

/* ── Resume Cards ── */
.resume-card {
    background: #1a1d27;
    border: 1px solid #252836;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: border-color 0.2s, transform 0.2s;
    position: relative;
    overflow: hidden;
    flex-wrap: wrap;
    gap: 8px;
}
.resume-card.top-pick {
    border-color: #10b981;
    background: linear-gradient(135deg, #0d2018 0%, #1a1d27 100%);
}
.resume-card.top-pick::after {
    content: '⭐ TOP PICK';
    position: absolute;
    top: 0; right: 0;
    background: #10b981;
    color: #fff;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 3px 10px;
    border-radius: 0 14px 0 8px;
}
.resume-card:hover { transform: translateX(3px); border-color: #3d4160; }
.candidate-rank {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 800;
    color: #3d4160;
    min-width: 36px;
}
.candidate-name {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #e8eaf6;
    flex: 1;
    margin: 0 14px;
    min-width: 120px;
}
.ats-badge {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.9rem;
    padding: 6px 16px;
    border-radius: 50px;
    min-width: 80px;
    text-align: center;
}
.ats-high   { background: #0d2018; color: #10b981; border: 1.5px solid #10b981; }
.ats-mid    { background: #1f1800; color: #f59e0b; border: 1.5px solid #f59e0b; }
.ats-low    { background: #200d0d; color: #ef4444; border: 1.5px solid #ef4444; }
.match-badge { font-size: 0.78rem; color: #6b7280; margin-left: 10px; min-width: 90px; }
.category-pill {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 50px;
    background: #1e2130;
    color: #4f87ff;
    border: 1px solid #4f87ff44;
    letter-spacing: 0.5px;
    margin-left: 8px;
}

/* ── Search Bar ── */
.search-wrapper {
    background: #1a1d27;
    border: 1px solid #2a2d3a;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    overflow: hidden;
}

/* ── Chart section ── */
.chart-card {
    background: #1a1d27;
    border: 1px solid #252836;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 1.5rem;
}
.chart-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #f0f2f8;
    margin-bottom: 4px;
}
.chart-subtitle { font-size: 0.8rem; color: #6b7280; margin-bottom: 16px; }

/* ── Divider ── */
.dash-divider {
    border: none;
    border-top: 1px solid #1f2235;
    margin: 1.8rem 0;
}

/* ── Run Button ── */
.stButton > button {
    background: linear-gradient(135deg, #4f87ff, #7b5ea7) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.5px !important;
    height: 3.2em !important;
    width: 100% !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

/* ── Progress bar ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #4f87ff, #10b981) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #1a1d27 !important;
    border: 1px solid #252836 !important;
    border-radius: 10px !important;
    color: #c9cdd6 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0f1117; }
::-webkit-scrollbar-thumb { background: #2a2d3a; border-radius: 3px; }

/* ── Search input override ── */
.stTextInput > div > div > input {
    background: #1a1d27 !important;
    border: 1px solid #2a2d3a !important;
    border-radius: 12px !important;
    color: #e0e3ed !important;
    font-family: 'DM Sans', sans-serif !important;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DOMAIN DEFINITIONS
# ============================================================
ALLOWED_DOMAINS = {
    "Chef": [
        "chef", "cook", "culinary", "kitchen", "cooking", "baking", "pastry",
        "cuisine", "recipe", "food preparation", "menu", "sous chef", "head chef",
        "gastronomy", "catering", "hospitality", "restaurant", "grill", "sauté",
        "knife skills", "food safety", "haccp", "baker", "commis"
    ],
    "Data Analyst": [
        "data analyst", "analytics", "python", "sql", "tableau", "power bi",
        "excel", "machine learning", "statistics", "data visualization", "r programming",
        "pandas", "numpy", "data mining", "business intelligence", "bi", "etl",
        "big data", "spark", "hadoop", "data science", "regression", "forecasting",
        "kpi", "dashboard", "data cleaning", "data warehouse", "looker"
    ],
    "Teacher": [
        "teacher", "teaching", "education", "curriculum", "lesson plan", "pedagogy",
        "classroom", "school", "students", "instructor", "professor", "tutor",
        "academic", "learning", "assessment", "grading", "lecture", "mentoring",
        "educational", "cbse", "icse", "syllabus", "faculty", "coaching", "trainer"
    ],
    "Accountant": [
        "accountant", "accounting", "finance", "audit", "taxation", "tally",
        "bookkeeping", "financial statements", "balance sheet", "gst", "income tax",
        "payroll", "accounts payable", "accounts receivable", "cpa", "ca",
        "ifrs", "gaap", "reconciliation", "ledger", "journal", "erp", "sap",
        "cost accounting", "budget", "forecasting", "compliance", "statutory"
    ],
    "Information Technology": [
        "software", "developer", "programming", "java", "python", "javascript",
        "html", "css", "react", "node", "angular", "backend", "frontend",
        "fullstack", "database", "mysql", "mongodb", "aws", "cloud", "devops",
        "linux", "networking", "cybersecurity", "it support", "system administrator",
        "api", "git", "agile", "scrum", "software engineer", "web developer",
        "mobile app", "android", "ios", "flutter", "django", "flask", "spring"
    ],
    "Designer": [
        "designer", "design", "graphic design", "ui", "ux", "user interface",
        "user experience", "figma", "adobe", "photoshop", "illustrator", "indesign",
        "sketch", "wireframe", "prototype", "branding", "logo", "typography",
        "visual design", "motion graphics", "animation", "after effects", "premiere",
        "creative", "illustration", "canva", "color theory", "design thinking"
    ]
}


def detect_category(resume_text):
    """Detect the domain category from resume text. Returns (category, score) or (None, 0)."""
    text_lower = resume_text.lower()
    scores = {}
    for domain, keywords in ALLOWED_DOMAINS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        scores[domain] = count
    best = max(scores, key=scores.get)
    if scores[best] >= 2:
        return best, scores[best]
    return None, 0


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def ocr_pdf(pdf_path):
    base = os.path.basename(pdf_path).replace(' ', '_').replace('.pdf', '')
    out_prefix = f'/tmp/ocr_{base}'
    try:
        subprocess.run(['pdftoppm', '-r', '120', pdf_path, out_prefix],
                       capture_output=True, timeout=30)
    except Exception:
        return ""
    images = sorted(glob.glob(f'{out_prefix}*.ppm'))
    text = ''
    for img in images:
        try:
            r = subprocess.run(['tesseract', img, 'stdout', '--psm', '6'],
                               capture_output=True, text=True, timeout=45)
            text += r.stdout + ' '
        except Exception:
            pass
        finally:
            if os.path.exists(img):
                os.remove(img)
    return text.strip()


def extract_resume_text(file_path):
    text = ""
    if file_path.lower().endswith(".pdf"):
        try:
            text = extract_text(file_path)
        except Exception:
            pass
        if not text.strip():
            text = ocr_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        try:
            doc = docx.Document(file_path)
            text = " ".join([p.text for p in doc.paragraphs])
        except Exception:
            pass
    elif file_path.lower().endswith(".txt"):
        try:
            with open(file_path, "r", errors="ignore") as f:
                text = f.read()
        except Exception:
            pass
    return text


def clean_text(text):
    text = text.lower()
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'\W+', ' ', text)
    return text


def get_candidate_name(filename):
    name = os.path.splitext(filename)[0]
    name = re.sub(r'\s*\(\d+\)\s*$', '', name)
    return name.strip()


def calculate_ats_score(resume_clean, jd_clean, similarity_score):
    resume_words = set(resume_clean.split())
    jd_words     = set(jd_clean.split())
    if not jd_words:
        return round(similarity_score * 100, 1)
    keyword_match  = len(resume_words & jd_words) / len(jd_words)
    length_score   = min(len(resume_clean.split()) / 400, 1.0)
    combined = (0.5 * keyword_match + 0.3 * similarity_score + 0.2 * length_score) * 100
    return round(min(combined, 100), 1)


def ats_class(score):
    if score >= 55:
        return "ats-high"
    elif score >= 30:
        return "ats-mid"
    return "ats-low"


def ats_color(score):
    if score >= 55:
        return "#10b981"
    elif score >= 30:
        return "#f59e0b"
    return "#ef4444"


def pdf_to_base64(file_path):
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("""
    <div style='padding:6px 0 18px;'>
        <div style='font-family:Syne,sans-serif;font-size:1.1rem;font-weight:800;color:#ffffff;'>
            ⚡ ATS Dashboard
        </div>
        <div style='font-size:0.78rem;color:#4b5162;margin-top:2px;'>Resume Screening Engine</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**🎯 Target Role**")
    category_input = st.selectbox(
        "", ["Chef", "Data Analyst", "Teacher", "Accountant",
             "Information Technology", "Designer"],
        label_visibility="collapsed"
    )

    st.markdown("**📝 Job Description**")
    job_description = st.text_area(
        "", height=190,
        placeholder="Paste the job description here...",
        label_visibility="collapsed"
    )

    st.markdown("**📂 Upload Resumes (ZIP)**")
    uploaded_file = st.file_uploader("", type=["zip"], label_visibility="collapsed")

    st.markdown("**🏆 Shortlist Top K**")
    top_k = st.slider("", min_value=3, max_value=30, value=10, label_visibility="collapsed")

    st.markdown("**🎚 Min ATS Score Filter (%)**")
    min_ats = st.slider("", min_value=0, max_value=80, value=20, label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)
    run_button = st.button("🚀  Run Screening", use_container_width=True)




# ============================================================
# HEADER
# ============================================================
st.markdown('<div class="main-title">🚀 Resume Screening & ATS Score Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">AI-powered candidate ranking — Upload resumes, enter a JD, and get ranked results instantly. Only resumes matching allowed domains are processed.</div>', unsafe_allow_html=True)


# ============================================================
# PROCESSING
# ============================================================
if run_button:
    if uploaded_file is None or not job_description.strip():
        st.error("⚠️ Please upload a ZIP file and enter a job description.")
        st.stop()

    start_time = time.time()

    extract_dir = "/tmp/ats_resumes"
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)

    with open("/tmp/ats_upload.zip", "wb") as f:
        f.write(uploaded_file.read())
    with zipfile.ZipFile("/tmp/ats_upload.zip", 'r') as z:
        z.extractall(extract_dir)

    all_files = []
    for root, _, files in os.walk(extract_dir):
        for file in files:
            if file.lower().endswith(('.pdf', '.docx', '.txt')) and not file.startswith('__'):
                all_files.append((file, os.path.join(root, file)))

    if not all_files:
        st.error("No valid resume files found in ZIP.")
        st.stop()

    prog_bar = st.progress(0)
    status   = st.empty()

    resume_texts    = []
    candidate_names = []
    file_paths_map  = {}
    raw_texts_map   = {}
    seen = set()

    for i, (filename, filepath) in enumerate(all_files):
        name = get_candidate_name(filename)
        if name.lower() in seen:
            prog_bar.progress((i + 1) / len(all_files))
            continue
        seen.add(name.lower())
        status.markdown(f"<span style='color:#6b7280;font-size:0.85rem;'>📖 Reading {name}...</span>",
                        unsafe_allow_html=True)
        raw = extract_resume_text(filepath)
        if raw.strip():
            resume_texts.append(raw)
            candidate_names.append(name)
            file_paths_map[name] = filepath
            raw_texts_map[name]  = raw
        prog_bar.progress((i + 1) / len(all_files))

    prog_bar.empty()
    status.empty()

    if not resume_texts:
        st.error("Could not extract text from any resume.")
        st.stop()

    selected_role = category_input

    # Domain filtering — strict: only resumes matching selected role are processed
    status.markdown("<span style='color:#6b7280;font-size:0.85rem;'>🔍 Detecting resume domains...</span>",
                    unsafe_allow_html=True)

    domain_filtered_texts  = []
    domain_filtered_names  = []
    domain_filtered_paths  = {}
    domain_categories      = {}
    rejected_names         = []

    for name, text in zip(candidate_names, resume_texts):
        cat, score = detect_category(text)
        if cat == selected_role:
            domain_filtered_texts.append(text)
            domain_filtered_names.append(name)
            domain_filtered_paths[name] = file_paths_map[name]
            domain_categories[name]     = cat
        else:
            rejected_names.append(name)

    # Build full domain distribution across ALL resumes (for pie chart)
    all_domain_counts = {}
    for name, text in zip(candidate_names, resume_texts):
        cat, score = detect_category(text)
        label = cat if cat else "Unrecognized"
        all_domain_counts[label] = all_domain_counts.get(label, 0) + 1

    status.empty()

    if not domain_filtered_texts:
        st.error("No resumes matched the allowed domains (Chef, Data Analyst, Teacher, Accountant, IT, Designer). Please upload relevant resumes.")
        st.stop()

    resumes_clean = [clean_text(r) for r in domain_filtered_texts]
    jd_clean      = clean_text(job_description)

    # ── TF-IDF + Cosine Similarity (core model) ──
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000, ngram_range=(1, 2))
    vectors    = vectorizer.fit_transform(resumes_clean + [jd_clean])
    similarity = cosine_similarity(vectors[:-1], vectors[-1]).flatten()

    results = []
    for i, name in enumerate(domain_filtered_names):
        ats   = calculate_ats_score(resumes_clean[i], jd_clean, float(similarity[i]))
        sim   = round(float(similarity[i]) * 100, 1)
        cat   = domain_categories.get(name, "Unknown")
        results.append({
            "Candidate":      name,
            "ATS Score (%)":  ats,
            "Similarity (%)": sim,
            "Category":       cat,
            "file_path":      domain_filtered_paths.get(name, "")
        })

    df = pd.DataFrame(results).sort_values("ATS Score (%)", ascending=False).reset_index(drop=True)

    st.session_state["df"]              = df
    st.session_state["top_k"]           = top_k
    st.session_state["min_ats"]         = min_ats
    st.session_state["elapsed"]         = round(time.time() - start_time, 2)
    st.session_state["total_resumes"]   = len(candidate_names)   # all files processed
    st.session_state["total"]           = len(df)
    st.session_state["jd_role"]         = category_input
    st.session_state["selected_role"]   = category_input
    st.session_state["rejected"]        = rejected_names
    st.session_state["all_domain_counts"] = all_domain_counts
    st.session_state["search_query"]    = ""


# ============================================================
# DISPLAY
# ============================================================
if "df" in st.session_state:

    df       = st.session_state["df"]
    top_k    = st.session_state["top_k"]
    min_ats  = st.session_state["min_ats"]
    elapsed  = st.session_state["elapsed"]
    rejected = st.session_state.get("rejected", [])
    selected_role  = st.session_state.get("selected_role", st.session_state.get("jd_role", ""))
    total_resumes  = st.session_state.get("total_resumes", len(df))

    # Qualified: matches selected role (already filtered) AND ATS >= threshold
    qualified    = df[df["ATS Score (%)"] >= min_ats]
    not_qualified_count = total_resumes - len(qualified)
    top_df       = qualified.head(top_k)

    # ── SEARCH BAR ──────────────────────────────────────────
    st.markdown('<div class="section-label">🔍 Search</div>', unsafe_allow_html=True)
    search_query = st.text_input(
        "", placeholder="🔍 Search candidate by name...",
        value=st.session_state.get("search_query", ""),
        label_visibility="collapsed",
        key="search_input"
    )
    st.session_state["search_query"] = search_query

    if search_query.strip():
        df_display = df[df["Candidate"].str.lower().str.contains(search_query.strip().lower())]
        if df_display.empty:
            st.warning(f'No candidates found matching "{search_query}"')
        else:
            st.markdown(f"<div style='font-size:0.82rem;color:#6b7280;margin-bottom:1rem;'>Showing {len(df_display)} result(s) for <b style='color:#4f87ff;'>'{search_query}'</b></div>",
                        unsafe_allow_html=True)
            for rank, (_, row) in enumerate(df_display.iterrows(), start=1):
                badge = ats_class(row["ATS Score (%)"])
                cat   = row.get("Category", "—")
                st.markdown(f"""
                <div class="resume-card">
                    <span class="candidate-rank">#{rank}</span>
                    <span class="candidate-name">👤 {row['Candidate']}</span>
                    <span class="category-pill">🏷 {cat}</span>
                    <span class="match-badge">Match: {row['Similarity (%)']}%</span>
                    <span class="ats-badge {badge}">ATS {row['ATS Score (%)']}%</span>
                </div>""", unsafe_allow_html=True)
        st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── SUMMARY METRICS ─────────────────────────────────────
    st.markdown('<div class="section-label">Overview</div>', unsafe_allow_html=True)
    st.markdown(
        f"<div style='font-size:0.85rem;color:#6b7280;margin-bottom:1rem;'>"
        f"📌 Showing results for role: <b style='color:#4f87ff;'>{selected_role}</b>"
        f"</div>",
        unsafe_allow_html=True
    )
    avg_similarity_score = df["Similarity (%)"].mean() if not df.empty else 0

    m1, m2, m3, m4, m5 = st.columns(5)

    with m1:
        st.markdown(f"""
        <div class="metric-card blue">
            <span class="metric-icon">📄</span>
            <div class="metric-value">{total_resumes}</div>
            <div class="metric-label">Total Resumes</div>
        </div>""", unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-card green">
            <span class="metric-icon">✅</span>
            <div class="metric-value">{len(qualified)}</div>
            <div class="metric-label">Qualified (Role + ATS Match)</div>
        </div>""", unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-card red">
            <span class="metric-icon">❌</span>
            <div class="metric-value">{not_qualified_count}</div>
            <div class="metric-label">Not Qualified</div>
        </div>""", unsafe_allow_html=True)

    with m4:
        st.markdown(f"""
        <div class="metric-card teal">
            <span class="metric-icon">⏱</span>
            <div class="metric-value">{elapsed}s</div>
            <div class="metric-label">Time Taken</div>
        </div>""", unsafe_allow_html=True)

    with m5:
        st.markdown(f"""
        <div class="metric-card gold">
            <span class="metric-icon">📊</span>
            <div class="metric-value">{round(avg_similarity_score, 2)}%</div>
            <div class="metric-label">Avg Match Score</div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── TOP CANDIDATE SPOTLIGHT ──────────────────────────────
    if not top_df.empty:
        best = top_df.iloc[0]
        best_cat = best.get("Category", "—")
        st.markdown('<div class="section-label">🏆 Best Candidate</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="top-candidate-spotlight">
            <span class="spotlight-crown">👑</span>
            <div class="spotlight-label">Top Candidate — Highest ATS Score</div>
            <div class="spotlight-name">👤 {best['Candidate']}</div>
            <div class="spotlight-stats">
                <div class="spotlight-stat">
                    <div class="spotlight-stat-val">{best['ATS Score (%)']}%</div>
                    <div class="spotlight-stat-lbl">ATS Score</div>
                </div>
                <div class="spotlight-stat">
                    <div class="spotlight-stat-val">{best['Similarity (%)']}%</div>
                    <div class="spotlight-stat-lbl">Similarity</div>
                </div>
                <div class="spotlight-stat">
                    <div class="spotlight-stat-val">{best_cat}</div>
                    <div class="spotlight-stat-lbl">Domain</div>
                </div>
                <div class="spotlight-stat">
                    <div class="spotlight-stat-val">#{1}</div>
                    <div class="spotlight-stat-lbl">Rank</div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── SHORTLIST ────────────────────────────────────────────
    st.markdown('<div class="section-label">Shortlist</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">🏆 Top {min(top_k, len(qualified))} Qualified Candidates</div>',
                unsafe_allow_html=True)

    if top_df.empty:
        st.warning("No candidates passed the minimum ATS filter. Try lowering the threshold.")
    else:
        for rank, (_, row) in enumerate(top_df.iterrows(), start=1):
            is_top  = rank == 1
            cls     = "resume-card top-pick" if is_top else "resume-card"
            badge   = ats_class(row["ATS Score (%)"])
            name    = row["Candidate"]
            fp      = row["file_path"]
            cat     = row.get("Category", "—")

            col_card, col_btn = st.columns([5, 1])

            with col_card:
                st.markdown(f"""
                <div class="{cls}">
                    <span class="candidate-rank">#{rank}</span>
                    <span class="candidate-name">👤 {name}</span>
                    <span class="category-pill">🏷 {cat}</span>
                    <span class="match-badge">Match: {row['Similarity (%)']}%</span>
                    <span class="ats-badge {badge}">ATS {row['ATS Score (%)']}%</span>
                </div>""", unsafe_allow_html=True)

            with col_btn:
                if fp and os.path.exists(fp) and fp.lower().endswith(".pdf"):
                    btn_key = f"view_{rank}_{name}"
                    if st.button("📄 View", key=btn_key, use_container_width=True):
                        st.session_state[f"show_pdf_{name}"] = not st.session_state.get(f"show_pdf_{name}", False)
                    if st.session_state.get(f"show_pdf_{name}", False):
                        b64 = pdf_to_base64(fp)
                        st.markdown(f"""
                        <div style="margin:8px 0 16px;border-radius:12px;overflow:hidden;border:1px solid #252836;">
                            <iframe src="data:application/pdf;base64,{b64}"
                                    width="100%" height="600px" style="border:none;display:block;"></iframe>
                        </div>""", unsafe_allow_html=True)
                elif fp and os.path.exists(fp):
                    with open(fp, "rb") as ff:
                        st.download_button("⬇ Download", data=ff.read(),
                                           file_name=os.path.basename(fp),
                                           key=f"dl_{rank}_{name}",
                                           use_container_width=True)

    st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── FULL RANKED TABLE ────────────────────────────────────
    st.markdown('<div class="section-label">All Candidates</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 Full Ranked List</div>', unsafe_allow_html=True)

    for rank, (_, row) in enumerate(df.iterrows(), start=1):
        badge        = ats_class(row["ATS Score (%)"])
        name         = row["Candidate"]
        fp           = row["file_path"]
        cat          = row.get("Category", "—")
        is_qualified = row["ATS Score (%)"] >= min_ats

        col_card, col_btn = st.columns([5, 1])
        with col_card:
            border_style = "border-color:#10b981;" if is_qualified else "border-color:#ef444455;"
            st.markdown(f"""
            <div class="resume-card" style="{border_style}">
                <span class="candidate-rank">#{rank}</span>
                <span class="candidate-name">👤 {name}</span>
                <span class="category-pill">🏷 {cat}</span>
                <span style="font-size:0.75rem;color:{'#10b981' if is_qualified else '#ef4444'};
                             margin-right:6px;font-weight:600;">
                    {'✅ Qualified' if is_qualified else '❌ Filtered'}
                </span>
                <span class="match-badge">Match: {row['Similarity (%)']}%</span>
                <span class="ats-badge {badge}">ATS {row['ATS Score (%)']}%</span>
            </div>""", unsafe_allow_html=True)

        with col_btn:
            if fp and os.path.exists(fp) and fp.lower().endswith(".pdf"):
                btn_key = f"view_all_{rank}_{name}"
                if st.button("📄 View", key=btn_key, use_container_width=True):
                    st.session_state[f"show_all_pdf_{name}"] = not st.session_state.get(f"show_all_pdf_{name}", False)
                if st.session_state.get(f"show_all_pdf_{name}", False):
                    b64 = pdf_to_base64(fp)
                    st.markdown(f"""
                    <div style="margin:8px 0 16px;border-radius:12px;overflow:hidden;border:1px solid #252836;">
                        <iframe src="data:application/pdf;base64,{b64}"
                                width="100%" height="600px" style="border:none;display:block;"></iframe>
                    </div>""", unsafe_allow_html=True)
            elif fp and os.path.exists(fp):
                with open(fp, "rb") as ff:
                    st.download_button("⬇ Download", data=ff.read(),
                                       file_name=os.path.basename(fp),
                                       key=f"dl_all_{rank}_{name}",
                                       use_container_width=True)

    # Rejected (wrong domain)
    if rejected:
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander(f"⚠️ {len(rejected)} resumes rejected (domain not matched)", expanded=False):
            for name in rejected:
                st.markdown(f"<span style='color:#ef4444;font-size:0.85rem;'>✗ {name}</span>", unsafe_allow_html=True)

    st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── SEPARATE CHARTS ──────────────────────────────────────
    st.markdown('<div class="section-label">Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Score Visualizations</div>', unsafe_allow_html=True)

    chart_df = df.head(20).copy()

    # Graph 1: ATS Score Bar Chart
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">📈 Graph 1 — ATS Score</div>
            <div class="chart-subtitle">Keyword match + similarity + resume length weighted score</div>
        </div>""", unsafe_allow_html=True)

        bar_colors = [ats_color(s) for s in chart_df["ATS Score (%)"]]
        fig1 = go.Figure(go.Bar(
            x=chart_df["Candidate"],
            y=chart_df["ATS Score (%)"],
            marker_color="#4f87ff",
            text=[f"{v}%" for v in chart_df["ATS Score (%)"]],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>ATS Score: %{y}%<extra></extra>",
        ))
        fig1.update_layout(
            plot_bgcolor="#1a1d27",
            paper_bgcolor="#1a1d27",
            font=dict(color="#c9cdd6", family="DM Sans"),
            xaxis=dict(tickangle=-30, gridcolor="#252836", tickfont=dict(size=10)),
            yaxis=dict(range=[0, 110], gridcolor="#252836", ticksuffix="%"),
            margin=dict(t=20, b=80, l=10, r=10),
            height=360,
            showlegend=False,
        )
        st.plotly_chart(fig1, use_container_width=True)

    # Graph 2: Similarity Score Bar Chart
    with col_g2:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">🔗 Graph 2 — Similarity Score</div>
            <div class="chart-subtitle">TF-IDF cosine similarity between resume and job description</div>
        </div>""", unsafe_allow_html=True)

        fig2 = go.Figure(go.Bar(
            x=chart_df["Candidate"],
            y=chart_df["Similarity (%)"],
            marker_color="#4f87ff",
            marker_line_color="#7b5ea7",
            marker_line_width=1.5,
            opacity=0.85,
            text=[f"{v}%" for v in chart_df["Similarity (%)"]],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Similarity: %{y}%<extra></extra>",
        ))
        fig2.update_layout(
            plot_bgcolor="#1a1d27",
            paper_bgcolor="#1a1d27",
            font=dict(color="#c9cdd6", family="DM Sans"),
            xaxis=dict(tickangle=-30, gridcolor="#252836", tickfont=dict(size=10)),
            yaxis=dict(range=[0, 110], gridcolor="#252836", ticksuffix="%"),
            margin=dict(t=20, b=80, l=10, r=10),
            height=360,
            showlegend=False,
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Domain Distribution ──────────────────────────────────
    all_domain_counts = st.session_state.get("all_domain_counts", {})
    if all_domain_counts:
        st.markdown("<br>", unsafe_allow_html=True)
        cat_counts = pd.DataFrame(
            list(all_domain_counts.items()), columns=["Category", "Count"]
        ).sort_values("Count", ascending=False)
        fig3 = px.pie(
            cat_counts, names="Category", values="Count",
            color_discrete_sequence=["#4f87ff","#10b981","#f59e0b","#ef4444","#7b5ea7","#06b6d4"],
            hole=0.5
        )
        fig3.update_traces(
            textinfo="label+percent",
            textfont=dict(color="white", size=14),
            hovertemplate="<b>%{label}</b><br>Count: %{value}<extra></extra>"
        )
        fig3.update_layout(
            plot_bgcolor="#1a1d27",
            paper_bgcolor="#1a1d27",
            font=dict(color="white", size=14, family="DM Sans"),
            legend=dict(bgcolor="#1a1d27", bordercolor="#252836", font=dict(color="white", size=13)),
            margin=dict(t=40, b=20, l=20, r=20),
            height=340,
            title=dict(text="🏷 Domain Distribution — All Uploaded Resumes", font=dict(size=14, color="#f0f2f8")),
        )
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<hr class="dash-divider">', unsafe_allow_html=True)

    # ── FOOTER ───────────────────────────────────────────────
    st.markdown(
        f"<div style='text-align:center;color:#3d4160;font-size:0.78rem;margin-top:2rem;'>"
        f"⏱ Screened {st.session_state['total']} resumes in {elapsed}s · "
        f"Role: {st.session_state['jd_role']} · "
        f"Domains: Chef | Data Analyst | Teacher | Accountant | IT | Designer"
        f"</div>",
        unsafe_allow_html=True
    )