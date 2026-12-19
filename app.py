import streamlit as st
import time
from datetime import datetime

st.set_page_config(
    page_title="毛孩日常健康助手 · AI 獸醫實習生",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Session State ----------
if "step" not in st.session_state:
    st.session_state.step = 1
if "pet" not in st.session_state:
    st.session_state.pet = {}
if "symptoms" not in st.session_state:
    st.session_state.symptoms = []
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
    mode = st.radio("展示模式", ["飼主模式", "專家會診模式"], index=0)
    st.markdown("---")
    st.markdown("**重要聲明**")
    st.caption("本頁面為競賽流程模擬，不使用真實 LLM API。\n所有判斷均為預設規則示範，**不可用於真實寵物就醫決策**。")
    if st.button("🔄 重新開始評估", use_container_width=True):
        st.session_state.step = 1
        st.session_state.pet = {}
        st.session_state.symptoms = []
        st.session_state.consultation_done = False
        st.session_state.result = {}
        st.rerun()

# ---------- Header ----------
st.markdown('<div class="main-header">🐾 毛孩日常健康助手</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">你的 AI 獸醫實習生　·　牠不會說話，讓 AI 陪你讀懂牠</div>', unsafe_allow_html=True)
st.caption("競賽流程模擬 v0.3　｜　請使用虛構資料　｜　AI 不取代專業獸醫師")

st.progress((st.session_state.step - 1) / 3, text=f"步驟 {st.session_state.step} / 3")

# ===================== STEP 1: 毛孩資料 =====================
# [未來 AI 整合點] 品種、年齡、體重、病史將作為 prompt 背景與風險因子，
# 送給各 Agent 參考（例如高齡、特定品種易感疾病）。
if st.session_state.step == 1:
    st.markdown("### 01｜認識你的毛孩")
    st.markdown('<div class="step-box">請先建立毛孩基本資料，系統會以此作為後續評估的背景。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("毛孩名字（選填，請使用暱稱）", value=st.session_state.pet.get("name", ""))
        species = st.radio("物種", ["狗狗", "貓咪"], horizontal=True, index=0 if st.session_state.pet.get("species") != "貓咪" else 1)
        breed = st.text_input("品種", value=st.session_state.pet.get("breed", "柴犬" if species == "狗狗" else "米克斯"))
    with col2:
        age = st.number_input("年齡（歲）", min_value=0.1, max_value=25.0, value=float(st.session_state.pet.get("age", 3.0)), step=0.5)
        weight = st.number_input("體重（公斤）", min_value=0.5, max_value=80.0, value=float(st.session_state.pet.get("weight", 8.0)), step=0.5)
        history = st.text_area("病史／特殊狀況（選填）", value=st.session_state.pet.get("history", ""), height=100, placeholder="例如：曾有過敏、結紮、慢性腸胃問題…")

    st.info("品種與年齡目前主要作為展示與紀錄。**未來**將作為 AI 風險評估的輸入特徵（例如高齡寵物或特定品種易感疾病）。")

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

# ===================== STEP 2: 症狀選擇 =====================
# [未來 AI 整合點] 這裡將改為自由文字輸入 + 多模態（照片/影片）。
# AI（NLU）會解析飼主自然語言描述，抽取症狀、時間、嚴重度、伴隨現象，
# 再轉成結構化資料送給會診 Agent。
elif st.session_state.step == 2:
    st.markdown("### 02｜今天的毛孩怎麼了？")
    pet = st.session_state.pet
    st.markdown(f"**{pet['name']}**（{pet['species']}・{pet['breed']}・{pet['age']}歲）")

    st.warning("⚠️ **目前示範版採用預設症狀選單**。\n**未來正式版本**將改為「自由文字輸入（+ 照片/影片）」，由 AI 理解飼主的自然語言描述並抽取結構化症狀。")

    symptom_options = [
        "偶爾吐毛球／嘔吐",
        "腹瀉（軟便或水便）",
        "食慾下降或拒食",
        "活動力明顯下降",
        "頻繁抓癢／皮膚異常",
        "排尿異常（用力卻沒尿、頻尿）",
        "呼吸急促或張口呼吸",
        "突然跛行或疼痛",
        "其他異常行為（請在下方補充）",
    ]

    selected = st.multiselect(
        "觀察到的症狀（可複選）",
        symptom_options,
        default=st.session_state.symptoms,
        help="這是目前的選單示範，未來會開放自由輸入"
    )

    extra = st.text_area("補充描述（選填）", placeholder="例如：從今天早上開始、頻率比平常高、有沒有血絲…")

    col_a, col_b = st.columns([1, 1])
    with col_a:
        if st.button("← 返回修改資料"):
            st.session_state.step = 1
            st.rerun()
    with col_b:
        if st.button("開始模擬健康評估 →", type="primary", use_container_width=True):
            if not selected and not extra:
                st.error("請至少選擇一項症狀或補充描述。")
            else:
                st.session_state.symptoms = selected
                st.session_state.extra = extra
                st.session_state.step = 3
                st.rerun()

# ===================== STEP 3: 會診模擬 + 結論 =====================
# [未來 AI 整合點] 整個會診流程將由真實 Multi-Agent 系統驅動：
# - 第一層：5 個獨立急診評估 Agent（可並行呼叫 LLM）
# - 緊急警訊優先覆寫機制
# - 第二層：固定急診/重症 Agent + 動態專科 Agent（依症狀路由）
# - 加權決策 + 可解釋理由生成
# 目前僅用規則模擬視覺效果與結論。
elif st.session_state.step == 3:
    pet = st.session_state.pet
    symptoms = st.session_state.symptoms
    extra = st.session_state.get("extra", "")

    st.markdown("### 03｜AI 急診團隊會診模擬")
    st.markdown(f"**評估對象**：{pet['name']}（{pet['species']}・{pet['breed']}・{pet['age']}歲）")
    st.markdown(f"**主訴症狀**：{', '.join(symptoms) if symptoms else '無'}　{extra if extra else ''}")

    # 模擬會診過程（視覺化）
    if not st.session_state.consultation_done:
        with st.status("正在進行多層會診評估…", expanded=True) as status:
            st.write("🟢 第一層：5 位平等急診評估 Agent 獨立分析中…")
            time.sleep(1.2)
            st.write("🟡 檢查意見是否一致、是否有緊急警訊…")
            time.sleep(0.8)
            st.write("🔵 必要時啟動第二層：急診與重症 + 動態專科會診")
            time.sleep(1.0)
            status.update(label="會診完成", state="complete", expanded=False)
        st.session_state.consultation_done = True

    # 簡單規則判斷（示範用，未來將由 AI Agent 推論取代）
    urgent_keywords = ["排尿異常", "呼吸急促", "張口呼吸", "突然跛行"]
    is_urgent = any(k in " ".join(symptoms) for k in urgent_keywords) or "血" in extra or "昏迷" in extra or "抽搐" in extra

    if is_urgent:
        urgency = "緊急"
        color_class = "urgent"
        reason = "偵測到可能危及生命的警訊（如排尿異常、呼吸困難等）。依安全優先原則，立即建議尋求獸醫急診，不等待完整會診流程。"
        action = "請立即前往獸醫急診。"
    elif len(symptoms) >= 3 or "活動力明顯下降" in symptoms:
        urgency = "需注意／建議就醫"
        color_class = "watch"
        reason = "症狀數量較多或出現活動力下降，第一層意見有分歧，啟動第二層腸胃／皮膚等專科評估後，建議盡快安排門診評估。"
        action = "建議 24 小時內就醫評估，並持續觀察。"
    else:
        urgency = "低急迫性（可先觀察）"
        color_class = "ok"
        reason = "五位急診 Agent 一致評估為低急迫性，資訊充分且無緊急警訊，因此不啟動第二層。建議持續觀察並注意升級警訊。"
        action = "可先在家觀察，若症狀持續、加重或出現新警訊，再尋求獸醫評估。"

    st.session_state.result = {
        "urgency": urgency,
        "reason": reason,
        "action": action,
        "color": color_class,
    }

    # 顯示會診視覺
    st.markdown("#### 會診過程摘要")
    cols = st.columns(5)
    agents = ["A1 急診", "A2 急診", "A3 急診", "A4 急診", "A5 急診"]
    for i, a in enumerate(agents):
        with cols[i]:
            st.markdown(f'<div class="agent-card"><b>{a}</b><br>低～中急迫</div>', unsafe_allow_html=True)

    if is_urgent or len(symptoms) >= 3:
        st.markdown("**第二層啟動**")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="agent-card"><b>A6 急診與重症</b><br>安全把關優先</div>', unsafe_allow_html=True)
        with c2:
            specialty = "泌尿內科" if "排尿" in " ".join(symptoms) else "腸胃內科" if any(s in " ".join(symptoms) for s in ["腹瀉", "嘔吐"]) else "皮膚科"
            st.markdown(f'<div class="agent-card"><b>A7 動態專科</b><br>{specialty}</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 04｜行動建議")
    res = st.session_state.result
    st.markdown(f'<div class="{res["color"]}"><h3>急迫性：{res["urgency"]}</h3><p><b>判斷理由：</b>{res["reason"]}</p><p><b>建議行動：</b>{res["action"]}</p></div>', unsafe_allow_html=True)

    with st.expander("可觀察事項與升級警訊"):
        st.markdown("""
        - 食慾、飲水、活動力是否持續下降
        - 症狀頻率或嚴重程度是否加重
        - 出現血便、血尿、呼吸困難、無法站立等立即就醫
        """)

    st.markdown('<div class="disclaimer">本結果為競賽展示用的模擬流程與預設規則，非真實 AI 推論，亦非臨床診斷。如有任何疑慮或症狀惡化，請立即尋求專業獸醫師協助。AI 角色不代表具備獸醫師資格。</div>', unsafe_allow_html=True)

    st.caption("🔮 **未來 AI 說明**：本步驟的會診視覺、急迫性判斷與理由，將由真實 Multi-Agent（第一層 5 位急診 + 第二層急診/專科）透過 LLM 推論產生，並保留緊急警訊優先覆寫機制。")

    if st.button("← 重新評估其他症狀", use_container_width=True):
        st.session_state.step = 2
        st.session_state.consultation_done = False
        st.rerun()

st.markdown("---")
st.caption("不過度擔心，也不忽略警訊。　｜　AI 獸醫實習生　｜　僅供競賽展示")
st.caption("📝 **程式說明**：目前為無 AI 串接的介面示範版。標記「未來 AI」的步驟，將改為呼叫 LLM / Multi-Agent 進行自然語言理解、會診推論與可解釋結論生成。")
