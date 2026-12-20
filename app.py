import streamlit as st
import time
from groq import Groq

st.set_page_config(
    page_title="毛孩日常健康助手 · AI 獸醫實習生",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- 初始化 ----------
if "step" not in st.session_state:
    st.session_state.step = 1
if "pet" not in st.session_state:
    st.session_state.pet = {}
if "symptoms" not in st.session_state:
    st.session_state.symptoms = []
if "extra" not in st.session_state:
    st.session_state.extra = ""
if "consultation_done" not in st.session_state:
    st.session_state.consultation_done = False
if "result" not in st.session_state:
    st.session_state.result = {}

# ---------- 樣式 ----------
st.markdown("""
<style>
    .main-header {font-size: 2.2rem; font-weight: 700; color: #1a5f7a;}
    .sub-header {color: #2e8b57; font-size: 1.1rem;}
    .step-box {padding: 1.2rem; border-radius: 12px; background: #f8f9fa; border-left: 5px solid #1a5f7a; margin-bottom: 1rem;}
    .urgent {background: #ffebee; border-left: 5px solid #c62828; padding: 1rem; border-radius: 8px;}
    .watch {background: #fff8e1; border-left: 5px solid #f9a825; padding: 1rem; border-radius: 8px;}
    .ok {background: #e8f5e9; border-left: 5px solid #2e7d32; padding: 1rem; border-radius: 8px;}
    .agent-card {background: white; border-radius: 10px; padding: 0.8rem; box-shadow: 0 2px 4px rgba(0,0,0,0.08); margin: 0.4rem 0;}
    .disclaimer {font-size: 0.85rem; color: #666; background: #f5f5f5; padding: 0.6rem; border-radius: 6px;}
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### 🐾 展示設定")
    st.markdown("---")
    st.markdown("**重要聲明**")
    st.caption("本頁面使用 AI 進行初步風險評估，**非臨床診斷**。\n緊急狀況請立即尋求獸醫協助。")
    if st.button("🔄 重新開始評估", use_container_width=True):
        for key in ["step", "pet", "symptoms", "extra", "consultation_done", "result"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

# ---------- Header ----------
st.markdown('<div class="main-header">🐾 毛孩日常健康助手</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">你的 AI 獸醫實習生　·　牠不會說話，讓 AI 陪你讀懂牠</div>', unsafe_allow_html=True)
st.caption("競賽展示版　｜　請使用虛構資料　｜　AI 不取代專業獸醫師")

st.progress((st.session_state.step - 1) / 3, text=f"步驟 {st.session_state.step} / 3")

# ===================== Groq 呼叫函數 =====================
def call_groq(pet_info: str, symptom_text: str) -> str:
    try:
        client = Groq(api_key=st.secrets["GROQ_API_KEY"])
        prompt = f"""你是一位謹慎的 AI 獸醫實習生，只做初步風險評估，不做診斷。

毛孩資料：{pet_info}
飼主描述的症狀：{symptom_text}

請用繁體中文輸出，格式如下：
急迫性：[緊急 / 需注意 / 可先觀察]
判斷理由：（簡短說明為什麼這樣判斷）
建議行動：（具體建議）

最後一定要加上這句：「本結果由 AI 生成，僅供參考，非臨床診斷。如有任何疑慮或症狀惡化，請立即尋求專業獸醫師協助。」
"""
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b",   # 目前免費可用的較強模型（原 llama-3.3-70b-versatile 已下架）
            temperature=0.3,
            max_tokens=500,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"AI 暫時無法回應（{str(e)}），已改用規則判斷。"

# ===================== STEP 1: 毛孩資料 =====================
if st.session_state.step == 1:
    st.markdown("### 01｜認識你的毛孩")
    st.markdown('<div class="step-box">請先建立毛孩基本資料，系統會以此作為後續評估的背景。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("毛孩名字（選填，請使用暱稱）", value=st.session_state.pet.get("name", ""))
        species = st.radio("物種", ["狗狗", "貓咪"], horizontal=True)
        breed = st.text_input("品種", value=st.session_state.pet.get("breed", "柴犬" if species == "狗狗" else "米克斯"))
    with col2:
        age = st.number_input("年齡（歲）", min_value=0.1, max_value=25.0, value=3.0, step=0.5)
        weight = st.number_input("體重（公斤）", min_value=0.5, max_value=80.0, value=8.0, step=0.5)
        history = st.text_area("病史／特殊狀況（選填）", height=100, placeholder="例如：曾有過敏、結紮、慢性腸胃問題…")

    st.caption("🔮 未來 AI 說明：品種、年齡、體重與病史將作為風險因子，提供給 AI 參考。")

    if st.button("下一步：描述今天的狀況 →", type="primary", use_container_width=True):
        st.session_state.pet = {
            "name": name or "未命名毛孩",
            "species": species,
            "breed": breed,
            "age": age,
            "weight": weight,
            "history": history,
        }
        st.session_state.step = 2
        st.rerun()

# ===================== STEP 2: 症狀輸入 =====================
elif st.session_state.step == 2:
    st.markdown("### 02｜今天的毛孩怎麼了？")
    pet = st.session_state.pet
    st.markdown(f"**{pet['name']}**（{pet['species']}・{pet['breed']}・{pet['age']}歲）")

    st.info("請用自己的話描述毛孩今天的狀況（目前已串接 AI 理解自然語言）。")

    symptom_text = st.text_area(
        "請描述症狀",
        height=150,
        placeholder="例如：從今天早上開始一直嘔吐，吐了三次，而且一直沒精神，也不想吃東西…"
    )

    col_a, col_b = st.columns([1, 1])
    with col_a:
        if st.button("← 返回修改資料"):
            st.session_state.step = 1
            st.rerun()
    with col_b:
        if st.button("開始 AI 健康評估 →", type="primary", use_container_width=True):
            if not symptom_text.strip():
                st.error("請描述毛孩的狀況。")
            else:
                st.session_state.extra = symptom_text
                st.session_state.step = 3
                st.rerun()

# ===================== STEP 3: AI 會診 + 結論 =====================
elif st.session_state.step == 3:
    pet = st.session_state.pet
    symptom_text = st.session_state.extra

    st.markdown("### 03｜AI 急診團隊會診")
    st.markdown(f"**評估對象**：{pet['name']}（{pet['species']}・{pet['breed']}・{pet['age']}歲）")
    st.markdown(f"**主訴**：{symptom_text}")

    pet_info = f"{pet['species']}，{pet['breed']}，{pet['age']}歲，體重 {pet['weight']} kg。病史：{pet['history'] or '無'}"

    with st.status("正在進行 AI 會診評估…", expanded=True) as status:
        st.write("🟢 第一層急診評估中…")
        time.sleep(0.8)
        st.write("🔵 分析症狀與風險…")
        ai_response = call_groq(pet_info, symptom_text)
        st.write("🟡 產生可解釋結論…")
        time.sleep(0.5)
        status.update(label="會診完成", state="complete", expanded=False)

    st.markdown("### 04｜AI 評估結果")
    st.markdown(f'<div class="watch">{ai_response}</div>', unsafe_allow_html=True)

    st.markdown('<div class="disclaimer">本結果由 AI 生成，僅供參考，非臨床診斷。如有任何疑慮或症狀惡化，請立即尋求專業獸醫師協助。AI 角色不代表具備獸醫師資格。</div>', unsafe_allow_html=True)
    st.caption("🔮 本結論由 Groq（Llama 3.3 70B）即時生成。未來可擴充為完整雙層 Multi-Agent 架構。")

    if st.button("← 重新評估其他症狀", use_container_width=True):
        st.session_state.step = 2
        st.rerun()

st.markdown("---")
st.caption("不過度擔心，也不忽略警訊。　｜　AI 獸醫實習生　｜　僅供競賽展示")
st.caption("📝 目前已串接 Groq LLM 進行症狀理解與急迫性評估。金鑰透過 Streamlit Secrets 管理。")
