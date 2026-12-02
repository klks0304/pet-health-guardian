import random
import streamlit as st

LABELS = {1:'日常照護', 2:'持續觀察', 3:'儘速就醫', 4:'立即就醫'}
BREEDS = {'貓':['英國短毛貓','美國短毛貓','布偶貓','暹羅貓','波斯貓','緬因貓','橘貓（毛色）','米克斯'], '狗':['柴犬','貴賓犬','柯基犬','黃金獵犬','拉布拉多','法國鬥牛犬','博美犬','米克斯']}
EMERGENCY = ['呼吸困難','反覆嘗試排尿但無尿','昏倒或失去意識']
# Fictional demonstration scripts, not clinically validated rules.
CASES = {
 '偶爾吐毛球': ('腸胃照護', '是否伴隨反覆乾嘔、食慾下降或精神變差？', [2]*5, '觀察嘔吐頻率、食慾與活動狀況。'),
 '反覆搔癢': ('皮膚照護', '是否出現紅腫、掉毛或抓傷？', [2,3,2,3,2], '記錄搔癢部位、頻率及皮膚變化。'),
 '腹瀉': ('腸胃照護', '是否有血便、反覆嘔吐或精神變差？', [2,3,2,3,2], '記錄排便次數、糞便外觀與飲水狀況。'),
 '嘔吐': ('腸胃照護', '是否反覆嘔吐或無法留住飲水？', [3,2,3,2,3], '記錄嘔吐次數、內容物及精神狀況。'),
 '食慾下降': ('內科照護', '是否完全不進食或伴隨精神變差？', [3,2,3,2,3], '記錄進食量、飲水量與活動變化。'),
 '其他症狀': ('一般內科', '是否有其他明顯異常？', [3]*5, '記錄症狀開始時間及變化，提供獸醫參考。'),
}

def evaluate(symptom, answers):
    if symptom in EMERGENCY or '有' in answers[:1]:
        return {'emergency':True,'votes':[], 'second':None,'result':4}
    specialty, question, votes, observation = CASES[symptom]
    if not answers:
        return {'votes':votes,'second':None,'pending':True,'specialty':specialty}
    if len(answers)==1:
        return {'votes':votes,'second':None,'pending':True,'specialty':specialty}
    if symptom=='偶爾吐毛球' and answers==['沒有','沒有']:
        return {'votes':[2]*5,'second':None,'result':2,'specialty':specialty,'scores':{2:100}}
    if len(answers)==2 and answers[1]=='不確定':
        return {'votes':votes,'second':None,'pending':True,'specialty':specialty}
    second=[3,3]  # conservative fictional referral, not a diagnosis
    scores={k:0 for k in LABELS}
    for v in votes: scores[v]+=6
    scores[second[0]]+=49; scores[second[1]]+=21
    return {'votes':votes,'second':second,'result':max(scores,key=lambda k:(scores[k],k)), 'scores':scores,'specialty':specialty}

def reset():
    st.session_state.pop('assessment',None)
    st.session_state.pop('answers',None)
    for i in range(3): st.session_state.pop(f'answer_{i}',None)

def main():
    st.set_page_config(page_title='毛孩日常健康助手',page_icon='🐾',layout='wide')
    st.markdown('''<style>.stApp {background:#FBF7F1;color:#302A2A;} h1,h2,h3 {color:#A5233D!important;} div.stButton > button[kind="primary"] {background:#B32339;border-color:#B32339;color:white;}</style>''',unsafe_allow_html=True)
    st.title('🐾 毛孩日常健康助手')
    st.subheader('你的 AI 獸醫實習生')
    st.caption('牠不會說話，讓 AI 陪你讀懂牠。')
    st.warning('競賽流程模擬 v0.2｜請使用虛構資料。以下為預設規則及模擬票數，並非 AI 推論或臨床評估，不可用於真實寵物的就醫決策。')
    with st.sidebar:
        st.header('展示設定')
        mode=st.radio('展示模式',['飼主模式','專家會診模式'])
        st.button('重新開始評估',on_click=reset)
        st.caption('不使用 LLM API；不主動儲存或傳送資料至外部 AI。')
    left,right=st.columns([1,1]) if mode=='專家會診模式' else (st.container(),None)
    with left:
        st.header('01｜認識你的毛孩')
        name=st.text_input('毛孩名字（選填，請使用暱稱）',on_change=reset)
        species=st.radio('物種',['貓','狗'],horizontal=True,on_change=reset)
        key='examples_'+species
        if key not in st.session_state: st.session_state[key]=random.sample(BREEDS[species],5)
        if st.button('更換品種範例'):
            st.session_state[key]=random.sample(BREEDS[species],5)
            st.session_state.pop('breed_'+species,None); reset()
        breed=st.selectbox('品種（範例請選此）',['請選擇']+st.session_state[key]+['自行輸入／不確定'],key='breed_'+species,on_change=reset)
        if breed=='自行輸入／不確定': breed=st.text_input('自行輸入品種（選填）',key='custom_'+species,on_change=reset) or '不確定'
        age=st.number_input('年齡（歲）',min_value=0.0,max_value=40.0,value=3.0,step=0.5,on_change=reset)
        st.caption('品種與年齡目前僅供展示及資料紀錄，不參與疾病或急迫性演算法。')
        st.header('02｜今天的毛孩怎麼了？')
        options=['請選擇症狀']+[s for s in CASES if species=='貓' or s!='偶爾吐毛球']+EMERGENCY
        symptom=st.selectbox('觀察到的症狀',options,key='symptom_'+species,on_change=reset)
        st.caption('目前採預設症狀選單；未來將開放自由文字輸入（Key-in），由 AI 理解飼主描述。')
        if st.button('開始模擬健康評估',type='primary',disabled=symptom==options[0]):
            reset(); st.session_state.assessment=symptom; st.session_state.answers=[]
        active=st.session_state.get('assessment')
        result=None
        if active:
            st.header('03｜健康評估')
            st.write(f'{name or "毛孩"}｜{species}｜{breed}｜{age:g} 歲')
            answers=st.session_state.answers
            result=evaluate(active,answers)
            if result.get('pending'):
                questions=['是否有呼吸困難、昏倒或反覆嘗試排尿但無尿？',CASES[active][1],'是否能確認症狀沒有持續惡化？']
                i=len(answers)
                st.info(f'模擬追問 {i+1}／3：{questions[i]}')
                answer=st.radio('請選擇補充資訊',['請選擇','有','沒有','不確定'],key=f'answer_{i}')
                if st.button('提交補充資訊',disabled=answer=='請選擇'):
                    answers.append(answer); st.rerun()
            else:
                level=result['result']
                if level==4:
                    st.error('模擬結果：立即就醫｜緊急警訊優先，跳過投票。')
                    st.write('若真實寵物出現上述緊急警訊，請立即聯絡獸醫急診，不要等待本工具評估。')
                else:
                    (st.info if level==2 else st.warning)('模擬結果：'+LABELS[level])
                    st.write('**觀察重點：** '+CASES[active][3])
                    st.write('**照護提醒：** 不自行使用人用藥物；如有疑慮、症狀持續或惡化，請聯絡獸醫。')
                    st.write('**警訊提醒：** 呼吸困難、昏倒或無法排尿應立即就醫。')
                    if '不確定' in answers: st.caption('資訊不足，模擬流程採保守轉介，不代表疾病診斷。')
                st.caption('此結果僅為競賽假想情境的流程展示，不能作為真實就醫決策。')
    if right is not None:
        with right:
            st.header('AI 專家會診中心')
            if not result: st.info('等待啟動')
            elif result.get('emergency'): st.error('緊急警訊：安全規則優先，跳過投票')
            else:
                st.subheader('Layer 1｜五位急診 Agent')
                for i,v in enumerate(result['votes'],1): st.write(f'A{i}：{LABELS[v]}（規則模擬票）')
                if result.get('pending'):
                    st.info('等待補充資訊；尚未形成最終決策。')
                    if len(set(result['votes']))>1 or active!='偶爾吐毛球': st.write('預計會診：急診把關 ＋ '+result['specialty'])
                elif result.get('second'):
                    st.subheader('Layer 2｜專科會診')
                    st.write('A6 急診把關：'+LABELS[result['second'][0]])
                    st.write('A7 '+result['specialty']+'：'+LABELS[result['second'][1]])
                    st.write('第一層 30%（每位 6%）｜A6 49%｜A7 21%')
                else: st.success('第一層共識，不啟動第二層')
                if 'scores' in result:
                    for k,v in result['scores'].items():
                        if v: st.progress(v/100,text=f'{LABELS[k]}：{v}%')
                st.caption('權重為工程設計參數，非臨床風險機率；所有 Agent 均為規則模擬。')
    st.divider(); st.caption('不過度擔心，也不忽略警訊。｜AI 不取代專業獸醫師。')

if __name__=='__main__': main()
