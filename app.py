"""
Streamlit chat UI for Bookly customer support agent.
Stores full API-formatted messages (including tool_use / tool_result blocks)
in session state, but only renders user/assistant text in the chat display.
"""

import streamlit as st
from agent import run_agent

st.set_page_config(
    page_title="Bookly Support Agent",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# Custom CSS — dark mode globally, dark sidebar with border
# ------------------------------------------------------------------
st.markdown("""
<style>
    /* ---- Main container ---- */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 1rem;
        max-width: 800px;
    }

    /* ---- Dark header, centered ---- */
    .agent-header {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 14px 20px;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px;
        margin-bottom: 24px;
    }
    .agent-header .title {
        color: #ffffff;
        font-size: 19px;
        font-weight: 600;
        margin: 0;
    }

    /* ---- Clean chat messages ---- */
    [data-testid="stChatMessage"] {
        padding: 12px 16px;
        border-radius: 10px;
    }

    /* ---- Dark sidebar with right border divider ---- */
    [data-testid="stSidebar"] {
        background-color: #121620 !important;
        border-right: 1px solid #3a4050 !important;
    }
    [data-testid="stSidebar"] .block-container {
        padding-top: 1rem;
    }
    /* Force all sidebar text to light colors */
    [data-testid="stSidebar"] * {
        color: #c8cdd7 !important;
        border-color: #2a3040 !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }
    /* Sidebar metric values */
    [data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 24px !important;
    }
    [data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #8892b0 !important;
    }
    /* Sidebar dividers */
    [data-testid="stSidebar"] hr {
        border-color: #2a3040 !important;
    }
    /* Sidebar expanders */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background-color: #1a2030 !important;
        border: 1px solid #2a3040 !important;
        border-radius: 8px !important;
        margin-bottom: 8px;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {
        color: #e0e4ec !important;
        font-size: 13px;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {
        color: #ffffff !important;
    }
    /* Sidebar code blocks */
    [data-testid="stSidebar"] code {
        background-color: #0d1117 !important;
        color: #7ee787 !important;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 12px !important;
    }
    /* Sidebar info/success/warning/error boxes */
    [data-testid="stSidebar"] [data-testid="stAlert"] {
        background-color: #1a2030 !important;
        border: 1px solid #2a3040 !important;
        border-radius: 6px;
    }
    [data-testid="stSidebar"] [data-testid="stAlert"] p {
        color: #c8cdd7 !important;
        font-size: 13px !important;
    }
    /* Sidebar button */
    [data-testid="stSidebar"] button {
        background-color: #1a2030 !important;
        color: #c8cdd7 !important;
        border: 1px solid #2a3040 !important;
    }
    [data-testid="stSidebar"] button:hover {
        background-color: #2a3040 !important;
        color: #ffffff !important;
    }
    /* Sidebar caption */
    [data-testid="stSidebar"] .stCaption {
        color: #6b7280 !important;
    }

    /* ---- Sidebar custom labels ---- */
    .sidebar-section-label {
        color: #6b7280 !important;
        font-size: 10px !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-top: 10px;
        margin-bottom: 4px;
    }
    .sidebar-result-text {
        color: #c8cdd7 !important;
        font-size: 13px;
    }
    .sidebar-result-detail {
        color: #8892b0 !important;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------
# Header — centered title, no logo
# ------------------------------------------------------------------
st.markdown("""
<div class="agent-header">
    <p class="title">📚 Bookly Support Agent</p>
</div>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------
# Session state
# ------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "tool_logs" not in st.session_state:
    st.session_state.tool_logs = []


# ------------------------------------------------------------------
# Sidebar — Dark-mode Audit Log
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🔍 Audit Log")
    st.caption("Real-time trace of agent tool calls")

    # Session metrics
    user_msgs = [m for m in st.session_state.messages
                 if m.get("role") == "user"
                 and not (isinstance(m.get("content"), list)
                          and m["content"]
                          and isinstance(m["content"][0], dict)
                          and m["content"][0].get("type") == "tool_result")]

    col1, col2 = st.columns(2)
    col1.metric("Messages", len(user_msgs))
    col2.metric("Tool Calls", len(st.session_state.tool_logs))

    st.divider()

    if not st.session_state.tool_logs:
        st.info("No tool calls yet. Start a conversation to see the agent in action.", icon="💡")
    else:
        for i, entry in enumerate(reversed(st.session_state.tool_logs)):
            with st.expander(
                f"🔧 {entry['tool']}  ·  {entry['timestamp']}",
                expanded=(i == 0),
            ):
                # Inputs
                st.markdown(
                    '<p class="sidebar-section-label">INPUT</p>',
                    unsafe_allow_html=True,
                )
                for key, value in entry["inputs"].items():
                    st.code(f"{key}: {value}", language=None)

                # Result
                st.markdown(
                    '<p class="sidebar-section-label">RESULT</p>',
                    unsafe_allow_html=True,
                )
                result = entry["result"]
                if isinstance(result, dict):
                    if result.get("error"):
                        st.markdown(
                            f'<p class="sidebar-result-text">❌ {result["error"]}</p>',
                            unsafe_allow_html=True,
                        )
                    elif result.get("success") is True:
                        st.markdown(
                            f'<p class="sidebar-result-text">✅ {result.get("message", "Action completed")}</p>',
                            unsafe_allow_html=True,
                        )
                    elif result.get("success") is False:
                        st.markdown(
                            f'<p class="sidebar-result-text">⚠️ {result.get("reason", "Not completed")}</p>',
                            unsafe_allow_html=True,
                        )
                    elif result.get("policy"):
                        st.markdown(
                            f'<p class="sidebar-result-text"><strong>{result["topic"]}</strong></p>'
                            f'<p class="sidebar-result-detail">{result["policy"][:120]}...</p>',
                            unsafe_allow_html=True,
                        )
                    elif result.get("order_id"):
                        st.markdown(
                            f'<p class="sidebar-result-text"><strong>{result["order_id"]}</strong> · {result["status"].title()}</p>'
                            f'<p class="sidebar-result-detail">{result["customer_name"]} · {len(result["items"])} item(s)</p>',
                            unsafe_allow_html=True,
                        )
                    elif result.get("orders"):
                        st.markdown(
                            f'<p class="sidebar-result-text">Found <strong>{result["count"]}</strong> order(s)</p>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.json(result)
                else:
                    st.json(result)

    # Clear button
    if st.session_state.tool_logs:
        st.divider()
        if st.button("🗑️ Clear Log", key="clear_log"):
            st.session_state.tool_logs = []
            st.rerun()


# ------------------------------------------------------------------
# Display existing messages
# ------------------------------------------------------------------
for msg in st.session_state.messages:
    role = msg.get("role")

    if role == "user":
        content = msg.get("content", "")
        if isinstance(content, list):
            if content and isinstance(content[0], dict) and content[0].get("type") == "tool_result":
                continue
            display_text = str(content)
        else:
            display_text = content
        with st.chat_message("user"):
            st.markdown(display_text)

    elif role == "assistant":
        content = msg.get("content", "")
        if isinstance(content, list):
            text_parts = [block.text for block in content if hasattr(block, "text")]
            display_text = "\n".join(text_parts)
        else:
            display_text = content

        if display_text.strip():
            with st.chat_message("assistant"):
                st.markdown(display_text)


# ------------------------------------------------------------------
# Welcome message + starter chips (when conversation is empty)
# ------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown("""
    <div style="text-align: center; padding: 40px 20px; color: #9ca3af;">
        <p style="font-size: 32px; margin-bottom: 8px;">📚</p>
        <p style="font-size: 16px; font-weight: 500; color: #ffffff;">Welcome to Bookly Support</p>
        <p style="font-size: 14px;">Ask me about your orders, returns, shipping policies, and more.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    cols = st.columns(3)

    with cols[0]:
        if st.button("📦 Where's my order?", key="starter_order", use_container_width=True):
            st.session_state.starter_msg = "Hi, I need to check on my order"
            st.rerun()

    with cols[1]:
        if st.button("↩️ Return a book", key="starter_return", use_container_width=True):
            st.session_state.starter_msg = "I'd like to return a book I ordered"
            st.rerun()

    with cols[2]:
        if st.button("📋 Shipping policy", key="starter_policy", use_container_width=True):
            st.session_state.starter_msg = "What are your shipping options and costs?"
            st.rerun()


# ------------------------------------------------------------------
# Handle new user input
# ------------------------------------------------------------------
prompt = None
if "starter_msg" in st.session_state:
    prompt = st.session_state.starter_msg
    del st.session_state.starter_msg
else:
    prompt = st.chat_input("Type your message...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Looking into that..."):
            response_text, updated_messages, tool_log = run_agent(st.session_state.messages)
            st.session_state.tool_logs.extend(tool_log)
            st.markdown(response_text)

    st.session_state.messages = updated_messages
    st.rerun()
