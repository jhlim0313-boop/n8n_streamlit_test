import streamlit as st
import requests
import time

# n8n Webhook URL
N8N_URL = "https://jhlim0313.app.n8n.cloud/webhook/8900998e-6f74-49b5-920b-acee0ca1c70f"

st.set_page_config(page_title="n8n 챗봇", page_icon="🤖")
st.title("🤖 n8n Webhook 기반 챗봇")

# 세션 저장소 초기화
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# 스트리밍 응답 생성 함수
def stream_response(text: str, delay: float = 0.02):
    """텍스트를 문자 단위로 스트리밍하는 제너레이터"""
    for char in text:
        yield char
        time.sleep(delay)

# 이전 채팅 히스토리 렌더링 (스트리밍 없이)
for role, msg in st.session_state.chat_history:
    if role == "user":
        with st.chat_message("user"):
            st.write(msg)
    else:
        with st.chat_message("assistant"):
            st.write(msg)

# 채팅 입력창
user_input = st.chat_input("메시지를 입력하세요")

if user_input:
    # 사용자 질문을 화면에 표시
    with st.chat_message("user"):
        st.write(user_input)
    
    # 사용자 메시지를 히스토리에 추가
    st.session_state.chat_history.append(("user", user_input))

    # 챗봇 응답 가져오기
    try:
        params = {"chatInput": user_input, "sessionId": "abc"}
        r = requests.get(N8N_URL, params=params, timeout=60)
        data = r.json()

        # output 필드 체크
        if "output" in data:
            bot_reply = data["output"]
        else:
            bot_reply = f"⚠️ 응답에 'output' 키가 없습니다.\n\n받은 데이터: {data}"

    except Exception as e:
        bot_reply = f"❌ 오류 발생: {e}"

    # 스트리밍으로 챗봇 응답 표시
    with st.chat_message("assistant"):
        # st.write_stream을 사용하여 스트리밍 출력
        st.write_stream(stream_response(bot_reply))
    
    # 전체 응답을 채팅 히스토리에 저장
    st.session_state.chat_history.append(("bot", bot_reply))
