

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from src.engine.rag_pipeline  import ingest_pdf, query, get_doctor_questions
from src.engine.tts_handler   import text_to_speech_base64, audio_player_html
from src.engine.languages     import LANGUAGES

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title = "MediExplain AI",
    page_icon  = "🏥",
    layout     = "wide",
    initial_sidebar_state = "expanded",
)

# ── Professional CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Import Google Font */
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  * { font-family: 'Inter', sans-serif !important; }

  /* Hide Streamlit default elements */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1rem !important; }

  /* ── Hero header ── */
  .hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border: 1px solid rgba(102,126,234,0.3);
    border-radius: 20px;
    padding: 2.5rem 2rem;
    text-align: center;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
  }
  .hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(circle at 30% ,50%, rgba(102,126,234,0.15) 0%, transparent 60%),
                radial-gradient(circle at 70% ,50%, rgba(118,75,162,0.15) 0%, transparent 60%);
  }
  .hero-title {
    font-size: 2.4rem; font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #667eea, #06b6d4);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
  }
  .hero-sub {
    color: rgba(255,255,255,0.7); font-size: 1rem;
    font-weight: 300; margin-bottom: 1rem;
  }
  .lang-pill {
    display: inline-block; padding: 5px 16px;
    border-radius: 50px; font-size: 12px; font-weight: 500;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    color: rgba(255,255,255,0.85); margin: 3px;
  }

  /* ── Stats cards ── */
  .stat-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin-bottom: 1.5rem; }
  .stat-card {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid rgba(102,126,234,0.25);
    border-radius: 14px; padding: 1.2rem;
    text-align: center; transition: transform 0.2s;
  }
  .stat-card:hover { transform: translateY(-2px); }
  .stat-num { font-size: 2rem; font-weight: 700; color: #a78bfa; }
  .stat-lbl { font-size: 12px; color: rgba(255,255,255,0.5); margin-top: 4px; text-transform: uppercase; letter-spacing: 0.05em; }

  /* ── Upload zone ── */
  .upload-zone {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 2px dashed rgba(102,126,234,0.4);
    border-radius: 20px; padding: 3rem 2rem;
    text-align: center; transition: all 0.3s;
  }
  .upload-icon { font-size: 3rem; margin-bottom: 1rem; }
  .upload-title { font-size: 1.3rem; font-weight: 600; color: #e2e8f0; margin-bottom: 0.5rem; }
  .upload-sub { color: rgba(255,255,255,0.5); font-size: 0.9rem; }

  /* ── Chat bubbles ── */
  .chat-wrap { display: flex; margin: 8px 0; }
  .chat-wrap.user { justify-content: flex-end; }
  .chat-wrap.bot  { justify-content: flex-start; }
  .bubble-user {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white; padding: 12px 18px;
    border-radius: 20px 20px 4px 20px;
    max-width: 80%; font-size: 15px; line-height: 1.6;
    box-shadow: 0 4px 15px rgba(102,126,234,0.3);
  }
  .bubble-bot {
    background: linear-gradient(135deg, #1e2a3a, #1a2332);
    border: 1px solid rgba(102,126,234,0.2);
    color: #e2e8f0; padding: 14px 18px;
    border-radius: 20px 20px 20px 4px;
    max-width: 85%; font-size: 15px; line-height: 1.75;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
  }
  .bot-label {
    font-size: 11px; font-weight: 600; letter-spacing: 0.08em;
    color: #667eea; margin-bottom: 8px;
    text-transform: uppercase;
  }

  /* ── Findings ── */
  .finding-red    { background: rgba(229,62,62,0.08);  border-left: 4px solid #e53e3e; padding: 10px 14px; border-radius: 0 10px 10px 0; margin: 6px 0; }
  .finding-yellow { background: rgba(214,158,46,0.08); border-left: 4px solid #d69e2e; padding: 10px 14px; border-radius: 0 10px 10px 0; margin: 6px 0; }
  .finding-green  { background: rgba(56,161,105,0.08); border-left: 4px solid #38a169; padding: 10px 14px; border-radius: 0 10px 10px 0; margin: 6px 0; }
  .finding-text   { font-size: 14px; color: #e2e8f0; }
  .finding-val    { font-weight: 600; color: #fff; }

  /* ── Section labels ── */
  .section-label {
    font-size: 11px; font-weight: 700; letter-spacing: 0.1em;
    color: #667eea; text-transform: uppercase;
    margin-bottom: 10px; padding-bottom: 6px;
    border-bottom: 1px solid rgba(102,126,234,0.2);
  }

  /* ── Quick question pills ── */
  .quick-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }

  /* ── Doctor question cards ── */
  .dq-card {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid rgba(102,126,234,0.2);
    border-radius: 12px; padding: 14px 18px;
    margin: 8px 0; font-size: 14px; color: #e2e8f0;
  }
  .dq-num { color: #a78bfa; font-weight: 700; margin-right: 8px; }

  /* ── Disclaimer ── */
  .disclaimer {
    background: rgba(214,158,46,0.08);
    border: 1px solid rgba(214,158,46,0.3);
    border-radius: 10px; padding: 10px 16px;
    font-size: 13px; color: rgba(255,255,255,0.6);
    margin-bottom: 1rem;
  }

  /* ── Voice widget container ── */
  .voice-wrap {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid rgba(102,126,234,0.25);
    border-radius: 16px; padding: 16px 20px;
    margin-bottom: 12px;
  }

  /* ── Sidebar ── */
  section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%) !important;
    border-right: 1px solid rgba(102,126,234,0.15) !important;
  }
  section[data-testid="stSidebar"] * { color: rgba(255,255,255,0.85) !important; }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] {
    background: #1a1a2e !important;
    border-radius: 12px; padding: 4px; gap: 4px;
    border: 1px solid rgba(102,126,234,0.2);
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: rgba(255,255,255,0.5) !important;
    font-weight: 500 !important;
  }
  .stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
  }

  /* ── Buttons ── */
  .stButton > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; font-weight: 500 !important;
    padding: 8px 20px !important; transition: all 0.2s !important;
  }
  .stButton > button:hover { opacity: 0.9 !important; transform: translateY(-1px) !important; }

  /* ── File uploader ── */
  [data-testid="stFileUploaderDropzone"] {
    background: rgba(102,126,234,0.05) !important;
    border: 2px dashed rgba(102,126,234,0.4) !important;
    border-radius: 14px !important;
  }

  /* ── Metrics ── */
  [data-testid="stMetric"] {
    background: linear-gradient(135deg, #1a1a2e, #16213e) !important;
    border: 1px solid rgba(102,126,234,0.2) !important;
    border-radius: 14px !important; padding: 1rem !important;
  }
  [data-testid="stMetricValue"] { color: #a78bfa !important; font-size: 1.8rem !important; }
  [data-testid="stMetricLabel"] { color: rgba(255,255,255,0.5) !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
DEFAULTS = {
    "messages":       [],
    "doc_ready":      False,
    "doc_info":       {},
    "findings":       [],
    "raw_text":       "",
    "doctor_qs":      [],
    "language":       "Hindi",
    "voice_out":      True,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Hero header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-title">🏥 MediExplain AI</div>
  <div class="hero-sub">Upload any medical report — get instant AI explanations in your language</div>
  <div>
    <span class="lang-pill">🇬🇧 English</span>
    <span class="lang-pill">🇮🇳 हिंदी Hindi</span>
    <span class="lang-pill">🌾 हरयाणवी Haryanvi</span>
    <span class="lang-pill">🌟 ਪੰਜਾਬੀ Punjabi</span>
  </div>
  <div style="margin-top:10px;font-size:12px;color:rgba(255,255,255,0.4);">
    🎤 Voice Input &nbsp;·&nbsp; 🔊 Voice Output &nbsp;·&nbsp; ⌨️ Type &nbsp;·&nbsp; ⚡ Powered by Groq
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="disclaimer">
  ⚠️ <strong>Disclaimer:</strong> MediExplain AI is for educational purposes only.
  Always consult a qualified doctor for medical decisions.
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌐 Language")
    lang_keys   = list(LANGUAGES.keys())
    lang_labels = [LANGUAGES[l]["label"] for l in lang_keys]
    chosen      = st.radio("", lang_labels, index=lang_keys.index(st.session_state.language))
    st.session_state.language = lang_keys[lang_labels.index(chosen)]
    language  = st.session_state.language
    lang_cfg  = LANGUAGES[language]

    st.markdown("---")
    st.markdown("## ⚙️ Settings")
    st.session_state.voice_out = st.toggle("🔊 Speak answers", value=st.session_state.voice_out)
    st.caption("Use **Google Chrome** for voice input")

    st.markdown("---")
    st.markdown("## 📋 How to use")
    st.markdown("""
1. 📄 Upload your PDF report
2. 🎤 Tap mic and speak  
   — or —  
   ⌨️ Type your question
3. 🤖 Get answer in your language
4. 🔊 Click Listen to hear it
    """)

    st.markdown("---")
    st.markdown("## ⚡ Powered by")
    st.markdown("""
- 🤖 **Groq** (llama3-8b)
- 🔢 **sentence-transformers**
- 🗄️ **ChromaDB** (in-memory)
- 📄 **pdfplumber**
- 🔊 **gTTS**
    """)

    if st.session_state.doc_ready:
        st.markdown("---")
        if st.button("🗑️ Clear & Upload New"):
            for k, v in DEFAULTS.items():
                st.session_state[k] = v
            st.rerun()

# ── Voice widget HTML ─────────────────────────────────────────────────────────
def voice_widget(language: str) -> None:
    lang_cfg    = LANGUAGES[language]
    speech_code = lang_cfg["speech_code"]
    placeholder = lang_cfg["placeholder"]

    components.html(f"""
<div style="font-family:'Inter',sans-serif;background:linear-gradient(135deg,#1a1a2e,#16213e);
            border:1px solid rgba(102,126,234,0.3);border-radius:16px;padding:18px 20px;">
  <div style="font-size:11px;font-weight:700;letter-spacing:.1em;color:#667eea;
              text-transform:uppercase;margin-bottom:14px;">
    🎤 Voice Input — speak in {language}
  </div>
  <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
    <div id="orb" onclick="toggle()"
      style="width:64px;height:64px;border-radius:50%;flex-shrink:0;cursor:pointer;
             background:linear-gradient(135deg,#667eea,#764ba2);
             display:flex;align-items:center;justify-content:center;
             font-size:1.8rem;box-shadow:0 0 24px rgba(102,126,234,0.4);
             transition:all .2s;user-select:none;">🎤</div>
    <div style="flex:1;min-width:180px;">
      <div id="status" style="font-size:13px;color:rgba(255,255,255,0.5);margin-bottom:8px;">
        Tap mic → speak → click Send
      </div>
      <div id="transcript"
        style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);
               border-radius:10px;padding:10px 14px;min-height:40px;
               font-size:14px;color:rgba(255,255,255,0.6);font-style:italic;">
        {placeholder}
      </div>
    </div>
    <button id="sendbtn" onclick="send()" disabled
      style="padding:10px 20px;border-radius:50px;border:none;
             background:linear-gradient(135deg,#667eea,#764ba2);
             color:#fff;font-size:13px;font-weight:600;
             cursor:pointer;opacity:.35;transition:opacity .2s;white-space:nowrap;
             font-family:'Inter',sans-serif;">Send ↗</button>
  </div>
  <div id="err" style="color:#fc8181;font-size:12px;margin-top:8px;display:none;"></div>
</div>
<style>
@keyframes pulse {{
  0%   {{ box-shadow: 0 0 0  0   rgba(229,62,62,0.6); }}
  70%  {{ box-shadow: 0 0 0 18px rgba(229,62,62,0); }}
  100% {{ box-shadow: 0 0 0  0   rgba(229,62,62,0); }}
}}
.listening {{ animation:pulse 1.1s infinite!important;
              background:linear-gradient(135deg,#e53e3e,#c05621)!important; }}
</style>
<script>
let rec=null,active=false,tx='';
function toggle(){{active?stop():start();}}
function start(){{
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){{showErr('Use Google Chrome for voice input');return;}}
  rec=new SR();rec.lang='{speech_code}';
  rec.continuous=false;rec.interimResults=true;
  rec.onstart=()=>{{
    active=true;tx='';
    document.getElementById('orb').classList.add('listening');
    document.getElementById('orb').textContent='🔴';
    document.getElementById('status').textContent='🎙️ Listening… speak now';
    document.getElementById('transcript').textContent='';
    document.getElementById('transcript').style.fontStyle='normal';
    document.getElementById('err').style.display='none';
  }};
  rec.onresult=(e)=>{{
    let fi='',in_='';
    for(let i=e.resultIndex;i<e.results.length;i++){{
      if(e.results[i].isFinal)fi+=e.results[i][0].transcript;
      else in_+=e.results[i][0].transcript;
    }}
    document.getElementById('transcript').textContent=fi||in_;
    if(fi){{tx=fi;const b=document.getElementById('sendbtn');b.disabled=false;b.style.opacity='1';}}
  }};
  rec.onerror=(e)=>{{stop();showErr('Error: '+e.error+'. Try Chrome.');}}
  rec.onend=()=>stop();
  rec.start();
}}
function stop(){{
  active=false;if(rec)rec.stop();
  const o=document.getElementById('orb');
  o.classList.remove('listening');o.textContent='🎤';
  document.getElementById('status').textContent=tx?'✅ Done! Click Send ↗':'Tap mic to speak';
}}
function send(){{
  if(!tx)return;
  window.parent.postMessage({{type:'streamlit:setComponentValue',value:tx}},'*');
  document.getElementById('transcript').textContent='✅ Sent: '+tx;
  document.getElementById('status').textContent='Check the chat below ↓';
  const b=document.getElementById('sendbtn');b.disabled=true;b.style.opacity='.35';
  tx='';
}}
function showErr(m){{const e=document.getElementById('err');e.textContent=m;e.style.display='block';}}
</script>
""", height=160)


# ── Handle question ───────────────────────────────────────────────────────────
def handle_question(q: str):
    if not q.strip(): return
    st.session_state.messages.append({"role": "user", "content": q})
    with st.spinner("🔬 Analyzing report…"):
        result = query(q, language)
        answer = result["answer"]
        sources = result["sources"]
    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
    if st.session_state.voice_out:
        b64 = text_to_speech_base64(answer, language)
        if b64:
            st.session_state.messages[-1]["audio"] = b64
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# UPLOAD SCREEN
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.doc_ready:
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("""
        <div class="upload-zone">
          <div class="upload-icon">📄</div>
          <div class="upload-title">Upload Your Medical Report</div>
          <div class="upload-sub">Blood reports · MRI · Lab tests · Prescriptions</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        uploaded = st.file_uploader("", type=["pdf"], label_visibility="collapsed")

        if uploaded:
            progress = st.progress(0, text="📄 Extracting text from PDF…")
            try:
                progress.progress(20, text="📄 Extracting text…")
                file_bytes = uploaded.read()
                progress.progress(40, text="🧩 Splitting into chunks…")
                info = ingest_pdf(file_bytes, uploaded.name)
                progress.progress(70, text="🔢 Generating embeddings…")
                progress.progress(90, text="🗄️ Storing in vector DB…")
                progress.progress(100, text="✅ Done!")

                st.session_state.doc_ready = True
                st.session_state.doc_info  = info
                st.session_state.findings  = info.get("findings", [])
                st.session_state.raw_text  = info.get("raw_text", "")
                st.session_state.messages  = [{
                    "role":    "assistant",
                    "content": lang_cfg["greeting"],
                    "sources": [],
                }]
                abn = sum(1 for f in st.session_state.findings if f["status"] != "NORMAL")
                st.success(f"✅ **{info['filename']}** — {info['pages']} pages · {info['chunks']} chunks · {abn} abnormal values found")
                st.rerun()
            except Exception as e:
                progress.empty()
                st.error(f"❌ {e}")

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        for col_, lbl in zip([c1,c2,c3,c4], ["🩸 Blood Test","🫁 MRI Scan","🧪 Lab Report","💊 Prescription"]):
            col_.markdown(
                f"<div style='text-align:center;padding:8px;background:rgba(102,126,234,0.08);"
                f"border:1px solid rgba(102,126,234,0.2);border-radius:10px;font-size:13px;"
                f"color:rgba(255,255,255,0.7)'>{lbl}</div>",
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════════════════════
# MAIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
else:
    info     = st.session_state.doc_info
    findings = st.session_state.findings

    # ── Stats ─────────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    abn = sum(1 for f in findings if f["status"] != "NORMAL")
    c1.metric("📄 Pages",    info.get("pages",  "—"))
    c2.metric("🧩 Chunks",   info.get("chunks", "—"))
    c3.metric("⚠️ Abnormal", abn)
    c4.metric("✅ Normal",    len(findings) - abn)
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "💬 Ask (Type + Voice)",
        "📊 Health Dashboard",
        "👨‍⚕️ Doctor Questions",
        "ℹ️ About",
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — CHAT
    # ══════════════════════════════════════════════════════════════════════════
    with tab1:
        col_info, col_voice = st.columns([3, 2])
        with col_info:
            st.markdown(
                f"<div style='font-size:13px;color:rgba(255,255,255,0.5)'>"
                f"📄 <strong style='color:#e2e8f0'>{info.get('filename','')}</strong> &nbsp;·&nbsp; "
                f"🌐 {lang_cfg['label']} &nbsp;·&nbsp; "
                f"{'🔊 Voice ON' if st.session_state.voice_out else '🔇 Voice OFF'}"
                f"</div>",
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # Voice widget
        st.markdown('<div class="section-label">🎤 Voice Input</div>', unsafe_allow_html=True)
        voice_widget(language)
        st.caption("After speaking → click Send ↗ → copy text → paste in chat box below")

        # Quick questions
        QUICK = {
            "English":  ["What does my report say?",       "Which values are abnormal?",  "What should I eat?",      "Is my hemoglobin ok?"],
            "Hindi":    ["रिपोर्ट क्या कहती है?",           "कौन सी value गलत है?",        "क्या खाना चाहिए?",        "हीमोग्लोबिन ठीक है?"],
            "Haryanvi": ["म्हारी रिपोर्ट के कहवे सै?",      "कौन सी value खराब सै?",       "के खाणा चाहिए?",          "हीमोग्लोबिन ठीक सै?"],
            "Punjabi":  ["ਰਿਪੋਰਟ ਕੀ ਕਹਿੰਦੀ?",              "ਕਿਹੜੀ ਵੈਲਿਊ ਗਲਤ ਹੈ?",       "ਕੀ ਖਾਣਾ ਚਾਹੀਦਾ?",        "ਹੀਮੋਗਲੋਬਿਨ ਠੀਕ ਹੈ?"],
        }
        st.markdown('<div class="section-label">💡 Quick Questions</div>', unsafe_allow_html=True)
        q_cols = st.columns(4)
        for col_, q in zip(q_cols, QUICK.get(language, QUICK["English"])):
            if col_.button(q, key=f"q_{q}"):
                handle_question(q)

        st.markdown("---")

        # Chat history
        st.markdown('<div class="section-label">💬 Conversation</div>', unsafe_allow_html=True)
        for idx, msg in enumerate(st.session_state.messages):
            if msg["role"] == "user":
                st.markdown(
                    f'<div class="chat-wrap user"><div class="bubble-user">🧑 {msg["content"]}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="chat-wrap bot"><div class="bubble-bot">'
                    f'<div class="bot-label">🏥 MediExplain AI · {language}</div>'
                    f'{msg["content"]}</div></div>',
                    unsafe_allow_html=True,
                )
                # Auto-play audio if available
                if msg.get("audio"):
                    components.html(audio_player_html(msg["audio"]), height=45)
                # Listen button
                b_col, _ = st.columns([1, 5])
                if st.session_state.voice_out:
                    if b_col.button("🔊 Listen", key=f"tts_{idx}"):
                        b64 = text_to_speech_base64(msg["content"], language)
                        if b64:
                            components.html(audio_player_html(b64), height=45)
                # Sources
                if msg.get("sources"):
                    with st.expander(f"📎 {len(msg['sources'])} report sections used"):
                        for s in msg["sources"]:
                            st.caption(f"Section #{s['chunk_index']} · confidence {s['similarity']} · {s['text'][:160]}…")

        st.markdown("<br>", unsafe_allow_html=True)

        # Typing input
        st.markdown('<div class="section-label">⌨️ Type Your Question</div>', unsafe_allow_html=True)
        typed = st.chat_input(lang_cfg["placeholder"])
        if typed:
            handle_question(typed)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — HEALTH DASHBOARD
    # ══════════════════════════════════════════════════════════════════════════
    with tab2:
        if not findings:
            st.info("No standard medical parameters detected. Ask questions in the chat tab.")
        else:
            col_pie, col_list = st.columns([1, 2])
            with col_pie:
                counts = {"🔴 High Risk": 0, "🟡 Borderline": 0, "🟢 Normal": 0}
                for f in findings:
                    if f["severity"] == "red":     counts["🔴 High Risk"]  += 1
                    elif f["severity"] == "yellow": counts["🟡 Borderline"] += 1
                    else:                           counts["🟢 Normal"]     += 1

                fig = go.Figure(data=[go.Pie(
                    labels        = list(counts.keys()),
                    values        = list(counts.values()),
                    hole          = 0.55,
                    marker_colors = ["#e53e3e","#d69e2e","#38a169"],
                    textinfo      = "percent+label",
                    textfont_size = 12,
                )])
                fig.update_layout(
                    paper_bgcolor = "rgba(0,0,0,0)",
                    plot_bgcolor  = "rgba(0,0,0,0)",
                    font_color    = "#e2e8f0",
                    showlegend    = False,
                    height        = 280,
                    margin        = dict(t=20, b=0, l=0, r=0),
                    annotations   = [dict(
                        text      = f"<b>{len(findings)}</b><br>params",
                        x=0.5, y=0.5, font_size=16,
                        font_color="#a78bfa", showarrow=False,
                    )],
                )
                st.plotly_chart(fig, use_container_width=True)

            with col_list:
                for f in findings:
                    icon = "🔴" if f["severity"]=="red" else ("🟡" if f["severity"]=="yellow" else "🟢")
                    st.markdown(
                        f'<div class="finding-{f["severity"]}">'
                        f'<span class="finding-text">{icon} <span class="finding-val">{f["parameter"]}</span> &nbsp;·&nbsp; '
                        f'Your value: <span class="finding-val">{f["value"]} {f["unit"]}</span> &nbsp;·&nbsp; '
                        f'Normal: {f["normal_range"]} &nbsp;·&nbsp; <span class="finding-val">{f["status"]}</span>'
                        f'</span></div>',
                        unsafe_allow_html=True,
                    )

            st.markdown("<br>")
            st.markdown("### 📊 Full Parameter Table")
            df = pd.DataFrame(findings)[["parameter","value","unit","normal_range","status"]]
            df.columns = ["Parameter","Your Value","Unit","Normal Range","Status"]

            def style_status(val):
                if val == "HIGH" or val == "LOW":
                    return "background-color:rgba(229,62,62,0.15);color:#fc8181;font-weight:600"
                return "background-color:rgba(56,161,105,0.15);color:#68d391;font-weight:600"

            st.dataframe(
                df.style.applymap(style_status, subset=["Status"]),
                use_container_width=True, hide_index=True,
            )

            # Ask about abnormals
            abn_params = [f["parameter"] for f in findings if f["status"] != "NORMAL"]
            if abn_params:
                st.markdown("<br>")
                if st.button(f"💬 Explain my {len(abn_params)} abnormal value(s) in {language}"):
                    handle_question(f"Explain my abnormal values: {', '.join(abn_params)}. What do they mean and what should I do?")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — DOCTOR QUESTIONS
    # ══════════════════════════════════════════════════════════════════════════
    with tab3:
        LABELS = {
            "English":"Questions to Ask Your Doctor","Hindi":"डॉक्टर से पूछें",
            "Haryanvi":"डॉक्टर तै पूछो","Punjabi":"ਡਾਕਟਰ ਤੋਂ ਪੁੱਛੋ",
        }
        st.markdown(f"### 👨‍⚕️ {LABELS.get(language, LABELS['English'])}")
        st.markdown("Smart questions based on your report to ask at your next appointment:")

        if not st.session_state.doctor_qs:
            if st.button("🤖 Generate My Personalized Questions"):
                with st.spinner("Generating smart questions…"):
                    st.session_state.doctor_qs = get_doctor_questions(st.session_state.findings)
                st.rerun()
        else:
            for i, q in enumerate(st.session_state.doctor_qs, 1):
                q_col, btn_col = st.columns([8, 1])
                with q_col:
                    st.markdown(
                        f'<div class="dq-card"><span class="dq-num">Q{i}.</span>{q}</div>',
                        unsafe_allow_html=True,
                    )
                with btn_col:
                    if st.session_state.voice_out:
                        if st.button("🔊", key=f"dq_{i}"):
                            b64 = text_to_speech_base64(q, language)
                            if b64:
                                components.html(audio_player_html(b64), height=45)

            st.markdown("<br>")
            if st.button("🔄 Regenerate Questions"):
                st.session_state.doctor_qs = []
                st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — ABOUT
    # ══════════════════════════════════════════════════════════════════════════
    with tab4:
        st.markdown("### 🧠 RAG Pipeline")
        st.code("""
PDF Upload
   ↓  pdfplumber — extracts text + tables
   ↓  LangChain — splits into 1000-char chunks (200 overlap)
   ↓  sentence-transformers — converts chunks to vectors
   ↓  ChromaDB — stores vectors in-memory

Your Question (typed or spoken)
   ↓  sentence-transformers — embeds question
   ↓  ChromaDB — cosine similarity search → top 5 chunks
   ↓  Groq (llama3-8b) — generates answer in your language
   ↓  gTTS — converts answer to audio
        """, language="")

        st.markdown("### 🛠️ Tech Stack (Cloud Edition)")
        st.dataframe(pd.DataFrame([
            {"Component":"PDF Extraction",  "Tech":"pdfplumber",              "Cost":"Free"},
            {"Component":"Text Chunking",   "Tech":"LangChain",               "Cost":"Free"},
            {"Component":"Embeddings",      "Tech":"sentence-transformers",   "Cost":"Free"},
            {"Component":"Vector Store",    "Tech":"ChromaDB in-memory",      "Cost":"Free"},
            {"Component":"LLM",             "Tech":"Groq llama3-8b",          "Cost":"Free"},
            {"Component":"Voice Input",     "Tech":"Web Speech API (Chrome)", "Cost":"Free"},
            {"Component":"Voice Output",    "Tech":"gTTS",                    "Cost":"Free"},
            {"Component":"Deployment",      "Tech":"Streamlit Cloud",         "Cost":"Free"},
        ]), use_container_width=True, hide_index=True)
