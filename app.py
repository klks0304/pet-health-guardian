import streamlit as st

st.set_page_config(page_title='毛孩日常健康助手', page_icon='🐾', layout='wide')
st.title('🐾 毛孩日常健康助手')
st.subheader('你的 AI 獸醫實習生')
st.caption('牠不會說話，讓 AI 陪你讀懂牠。')
st.warning('競賽流程模擬：以下為固定虛構案例，不是 AI 推論或醫療評估。請勿用於真實寵物的就醫決策。')
CASES = {
 'A｜低急迫性共識': dict(species='貓', symptom='偶爾吐毛球，案例設定無其他異常', votes=[2]*5, specialty=None, question=None, second=None),
 'B｜意見分歧與專科會診': dict(species='狗', symptom='反覆搔癢，皮膚狀況尚不清楚', votes=[2,3,2,3,2], specialty='皮膚疾病', question='是否出現紅腫、掉毛或抓傷？', second=[3,3]),
 'C｜明確緊急警訊': dict(species='貓', symptom='公貓反覆嘗試排尿但無尿', votes=[], specialty=None, question=None, second=None),
}
labels={1:'日常照護',2:'持續觀察',3:'儘速就醫',4:'立即就醫'}
with st.sidebar:
 st.header('展示設定')
 case=st.selectbox('選擇固定案例',list(CASES))
 mode=st.radio('展示模式',['飼主模式','專家會診模式'])
 st.caption('初版不使用 API、不收集真實寵物資料。')
 if st.button('重新開始'):
  st.session_state.pop('run_case',None); st.session_state.pop('answered',None)
if st.session_state.get('selected') != case:
 st.session_state.selected=case; st.session_state.run_case=False; st.session_state.answered=False
c=CASES[case]
left,right=st.columns([1,1]) if mode=='專家會診模式' else (st.container(),None)
with left:
 st.header('健康諮詢室')
 st.write('物種：'+c['species']); st.info(c['symptom'])
 if st.button('啟動模擬評估',type='primary'):
  st.session_state.run_case=True; st.session_state.answered=False
 if st.session_state.get('run_case'):
  if not c['votes']:
   st.error('模擬結果：立即就醫｜緊急警訊優先，跳過投票。')
  elif c['question'] and not st.session_state.get('answered'):
   st.write('模擬追問 1／3：'+c['question'])
   st.caption('此案例的預設補充資訊：有明顯抓傷。')
   if st.button('提交預設補充資訊'):
    st.session_state.answered=True; st.rerun()
  else:
   scores={k:0.0 for k in labels}
   for v in c['votes']: scores[v]+=(.30 if c['second'] else 1)/5
   if c['second']:
    scores[c['second'][0]]+=.49; scores[c['second'][1]]+=.21
   result=max(scores,key=lambda k:(scores[k],k))
   st.success('模擬決策：'+labels[result])
   st.write('展示目的：'+('分層加權與專科會診' if c['second'] else '第一層共識與提前結束'))
   st.caption('此結果僅反映固定測試資料及程式規則，並非臨床建議。')
if right is not None:
 with right:
  st.header('AI 專家會診中心')
  if not st.session_state.get('run_case'): st.info('等待啟動')
  elif not c['votes']: st.error('緊急警訊：跳過兩層會診')
  else:
   st.subheader('Layer 1｜五位急診 Agent')
   for i,v in enumerate(c['votes'],1): st.write(f'A{i}：{labels[v]}（固定模擬票）')
   if c['second']:
    st.subheader('Layer 2｜專科會診')
    st.write('A6：急診把關；A7：'+c['specialty'])
    if st.session_state.get('answered'):
     st.write('A6：'+labels[c['second'][0]]+'；A7：'+labels[c['second'][1]])
     st.bar_chart({'權重':[30,49,21]},x_label='群組索引：0 第一層、1 A6、2 A7',y_label='百分比')
    else: st.info('等待補充資訊')
   else: st.success('第一層共識，不啟動第二層')
   st.caption('權重是工程設計參數，不是臨床風險機率。')
st.divider()
st.caption('不過度擔心，也不忽略警訊。｜AI 不取代專業獸醫師。')
