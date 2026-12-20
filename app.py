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

# ===================== Groq 呼叫函數（雙層 Multi-Agent） =====================
def call_single_agent(role: str, pet_info: str, symptom_text: str, extra_instruction: str = "") -> str:
    try:
        client = Groq(api_key=st.secrets["GROQ_API_KEY"])
        prompt = f"""你是{role}，只做初步風險評估，不做診斷。
毛孩資料：{pet_info}
飼主描述：{symptom_text}
{extra_instruction}

請用繁體中文簡短回答：
急迫性建議：[緊急 / 需注意 / 可先觀察]
簡短理由：（1～2句）
"""
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b",
            temperature=0.4,
            max_tokens=250,
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        return f"暫時無法回應（{str(e)[:80]}）"

def run_multi_agent_consultation(pet_info: str, symptom_text: str):
    # 第一層：改為 3 位急診評估 Agent（降低呼叫次數，避免免費額度超額）
    first_layer_roles = [
        "第一層急診評估 Agent A1（保守型）",
        "第一層急診評估 Agent A2（平衡型）",
        "第一層急診評估 Agent A3（安全優先型）",
    ]
    first_layer_results = []
    for role in first_layer_roles:
        result = call_single_agent(role, pet_info, symptom_text)
        first_layer_results.append({"role": role, "result": result})

    # 簡單判斷是否需要啟動第二層
    urgent_count = sum(1 for r in first_layer_results if "緊急" in r["result"])
    watch_count = sum(1 for r in first_layer_results if "需注意" in r["result"])
    need_second_layer = urgent_count >= 1 or watch_count >= 2

    second_layer_results = []
    if need_second_layer:
        # 第二層：只呼叫急診與重症（動態專科合併進最終整合，減少一次呼叫）
        er_result = call_single_agent(
            "第二層急診與重症 Agent（安全把關優先）",
            pet_info, symptom_text,
            "請特別注意是否有立即危及生命的風險，並簡要建議適合的專科方向。"
        )
        second_layer_results.append({"role": "急診與重症 Agent", "result": er_result})

    # 最終整合（仍保留）
    final_prompt_context = "\n".join([f"{r['role']}：{r['result']}" for r in first_layer_results + second_layer_results])
    final_result = call_single_agent(
        "最終整合決策 Agent",
        pet_info, symptom_text,
        f"以下是其他 Agent 的意見，請整合後給出最終結論：\n{final_prompt_context}\n\n最終輸出格式：\n急迫性：[緊急 / 需注意 / 可先觀察]\n判斷理由：（綜合說明）\n建議行動：（具體建議）\n並加上免責聲明。"
    )

    return {
        "first_layer": first_layer_results,
        "second_layer": second_layer_results,
        "need_second": need_second_layer,
        "final": final_result
    }

# ===================== STEP 1: 毛孩資料 =====================
if st.session_state.step == 1:
    st.markdown("### 01｜認識你的毛孩")
    st.markdown('<div class="step-box">請先建立毛孩基本資料，系統會以此作為後續評估的背景。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("毛孩名字（選填，請使用暱稱）", value=st.session_state.pet.get("name", "Audi"))
        species = st.radio("物種", ["狗狗", "貓咪"], horizontal=True, index=0 if st.session_state.pet.get("species", "狗狗") != "貓咪" else 1)
        breed = st.text_input("品種", value=st.session_state.pet.get("breed", "柴犬"))
    with col2:
        age = st.number_input("年齡（歲）", min_value=0.1, max_value=25.0, value=float(st.session_state.pet.get("age", 5.0)), step=0.5)
        weight = st.number_input("體重（公斤）", min_value=0.1, max_value=80.0, value=float(st.session_state.pet.get("weight", 9.3)), step=0.1, format="%.1f")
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
    st.markdown(f"**{pet['name']}**（{pet['species']}・{pet['breed']}・{pet['age']}歲・{pet['weight']}公斤）")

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
    st.markdown(f"**評估對象**：{pet['name']}（{pet['species']}・{pet['breed']}・{pet['age']}歲・{pet['weight']}公斤）")
    st.markdown(f"**主訴**：{symptom_text}")

    pet_info = f"{pet['species']}，{pet['breed']}，{pet['age']}歲，體重 {pet['weight']} 公斤。病史：{pet['history'] or '無'}"

    with st.status("正在進行雙層 Multi-Agent 會診…", expanded=True) as status:
        st.write("🟢 第一層：5 位急診評估 Agent 獨立分析中…")
        consultation = run_multi_agent_consultation(pet_info, symptom_text)
        st.write("🟡 檢查意見一致性與緊急警訊…")
        if consultation["need_second"]:
            st.write("🔵 啟動第二層：急診與重症 + 動態專科會診")
        else:
            st.write("🟢 第一層意見一致且無緊急警訊，不啟動第二層")
        st.write("🟣 最終整合決策中…")
        status.update(label="會診完成", state="complete", expanded=False)

    # 顯示會診過程
    st.markdown("#### 會診過程摘要")
    cols = st.columns(3)
    for i, agent in enumerate(consultation["first_layer"]):
        with cols[i]:
            short = agent["result"][:50] + "..." if len(agent["result"]) > 50 else agent["result"]
            st.markdown(f'<div class="agent-card"><b>A{i+1} 急診</b><br><small>{short}</small></div>', unsafe_allow_html=True)

    if consultation["need_second"]:
        st.markdown("**第二層啟動**")
        c1, c2 = st.columns(2)
        for i, agent in enumerate(consultation["second_layer"]):
            with [c1, c2][i]:
                short = agent["result"][:60] + "..." if len(agent["result"]) > 60 else agent["result"]
                st.markdown(f'<div class="agent-card"><b>{agent["role"]}</b><br><small>{short}</small></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 04｜最終整合結論")
    st.markdown(f'<div class="watch">{consultation["final"]}</div>', unsafe_allow_html=True)

    st.markdown('<div class="disclaimer">本結果由雙層 Multi-Agent（第一層 5 位急診 + 第二層急診/專科）透過 Groq 生成，僅供參考，非臨床診斷。如有任何疑慮或症狀惡化，請立即尋求專業獸醫師協助。AI 角色不代表具備獸醫師資格。</div>', unsafe_allow_html=True)
    st.caption("🔮 目前已實作精簡雙層架構（第一層 3 位急診 + 條件式第二層），降低 API 呼叫次數以符合免費額度。最終由整合 Agent 產出結論。")

    if st.button("← 重新評估其他症狀", use_container_width=True):
        st.session_state.step = 2
        st.rerun()

st.markdown("---")
st.caption("不過度擔心，也不忽略警訊。　｜　AI 獸醫實習生　｜　僅供競賽展示")
st.caption("📝 目前為避免超額的精簡雙層版本（最多約 4～5 次呼叫）。年齡與體重已改回數字輸入，體重精度至小數點後一位。")
