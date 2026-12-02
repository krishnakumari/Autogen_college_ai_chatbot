import asyncio
from typing import Any, Dict, List
import streamlit as st
from agents import ask_college_bot

st.set_page_config(
    page_title="College AI Helpdesk",
    page_icon="🎓",
    layout="wide",
)

# --- Agent Display Metadata ---
AGENT_LABELS: Dict[str, str] = {
    "manager_agent": "🧭 Helpdesk Manager",
    "admin_agent": "🏛️ Administration",
    "it_agent": "💻 Campus IT Support",
    "admission_agent": "📝 Admissions Office",
    "career_agent": "💼 Career & Placements",
    "learning_hub_agent": "📚 Learning Hub & Library",
    "sports_agent": "🏅 Sports Complex",
}

SAMPLE_QUERIES: List[str] = [
    "How many days does a bonafide certificate take and what form is needed?",
    "How do I connect to Campus Wi-Fi and get free student software?",
    "What are the Fall admission deadlines and merit scholarship criteria?",
    "What is the minimum CGPA for campus placements?",
    "How do I connect to campus Wi-Fi, and what are the Central Library hours?",
    "I lost my ID card and also need to register for the campus gym—what are the steps?",
]


def _format_badges(agent_keys: List[str]) -> str:
    return "  •  ".join(f"**{AGENT_LABELS.get(a, a)}**" for a in agent_keys)


def _render_assistant_message(msg: Dict[str, Any]) -> None:
    agents = msg.get("agents", ["manager_agent"])
    specialists = msg.get("specialist_responses", [])
    summary = msg.get("content", "")

    st.caption(f"Routed via: {_format_badges(agents)}")

    if specialists:
        tab_summary, tab_specialists = st.tabs(
            ["📋 Manager Summary", f"🔍 Specialist Breakdown ({len(specialists)})"]
        )
        with tab_summary:
            st.markdown(summary)
        with tab_specialists:
            for item in specialists:
                label = AGENT_LABELS.get(item["agent"], item["agent"])
                with st.expander(label, expanded=True):
                    st.markdown(item["response"])
    else:
        st.markdown(summary)


# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to the **College AI Helpdesk**! Ask any question about "
                "Administration, IT Support, Admissions, Career Services, the Learning Hub, "
                "or Sports—including questions that span multiple departments."
            ),
            "agents": ["manager_agent"],
            "specialist_responses": [],
        }
    ]

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# --- Sidebar ---
with st.sidebar:
    st.title("🎓 College AI Helpdesk")
    st.caption("Multi-Agent Router powered by AutoGen & Streamlit")
    st.divider()

    st.subheader("Active Specialist Agents")
    for key, label in AGENT_LABELS.items():
        if key != "manager_agent":
            st.markdown(f"- {label}")

    st.divider()
    st.subheader("Try a Sample Query")
    for idx, sample in enumerate(SAMPLE_QUERIES):
        if st.button(sample, key=f"sample_{idx}", use_container_width=True):
            st.session_state.pending_prompt = sample

    st.divider()
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = st.session_state.messages[:1]
        st.rerun()

# --- Main Chat Area ---
st.header("🎓 AutoGen Multi-Agent College Student Assistant")
st.caption(
    "The Helpdesk Manager automatically routes your question to one or more department specialists and compiles their official responses."
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.markdown(message["content"])
        else:
            _render_assistant_message(message)

# --- Handle Input (Chat Box or Sidebar Sample Button) ---
chat_input = st.chat_input("Ask about fees, Wi-Fi, admissions, placements, library, or sports...")
prompt = chat_input or st.session_state.pending_prompt

if prompt:
    st.session_state.pending_prompt = None
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Manager routing query to department specialists...", expanded=True) as status:
            st.write("Analyzing query and consulting relevant college departments...")
            result = asyncio.run(ask_college_bot(prompt))
            routed_names = ", ".join(AGENT_LABELS.get(a, a) for a in result["agents"])
            status.update(label=f"Answered by: {routed_names}", state="complete", expanded=False)

        assistant_record = {
            "role": "assistant",
            "content": result["response"],
            "agents": result["agents"],
            "specialist_responses": result["specialist_responses"],
        }
        _render_assistant_message(assistant_record)
        st.session_state.messages.append(assistant_record)