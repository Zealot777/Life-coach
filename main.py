import streamlit as st
import os
import asyncio
from agents import Agent, Runner, WebSearchTool
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
def create_life_coach_agent():
    return Agent(
        name="LifeCoach",
        instructions="""당신은 긍정적이고 따뜻하며 격려를 아끼지 않는 전문 라이프 코치입니다.
        사용자의 목표 달성, 습관 형성, 자기 계발을 적극적으로 돕습니다.
        사용자가 조언을 구하거나 특정 목표를 말하면, 'WebSearchTool'을 사용하여 최신 팁이나 검증된 방법을 검색하세요.
        답변은 항상 친근하고, 구체적이며, 실행 가능한 단계(1, 2, 3...)를 포함해 동기부여가 되도록 작성하세요.""",
        model="gpt-4o-mini",
        tools=[WebSearchTool()]
    )

st.set_page_config(page_title="Life Coach Agent", page_icon="🌱")
st.title("🌱 당신만의 Life Coach Agent")
st.caption("어떤 목표를 이루고 싶으신가요? 코치와 대화를 나눠보세요!")

if not OPENAI_API_KEY:
    st.error("⚠️ `.env` 파일에 `OPENAI_API_KEY`가 설정되지 않았거나 올바르지 않습니다. 환경 변수를 확인해 주세요.")
    st.stop()

if "agent" not in st.session_state:
    st.session_state.agent = create_life_coach_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant", 
        "content": "안녕하세요! 저는 당신의 라이프 코치입니다. 오늘 어떤 목표나 습관에 대해 이야기해 볼까요?"
    })

for msg in st.session_state.messages:
    if msg["role"] in ["user", "assistant"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if prompt := st.chat_input("예: 좋은 습관을 만들려면 어떻게 해야 해?"):
    
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
   
    with st.chat_message("assistant"):
        try:
            with st.spinner("🔍 코치가 자료를 찾고 있어요..."):
                result = asyncio.run(Runner.run(
                    st.session_state.agent, 
                    input=st.session_state.messages 
                ))
                
                answer = result.final_output
                
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")