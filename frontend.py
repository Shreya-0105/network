# frontend.py - Next-Level UI ✨ + Chat History + PDF Upload
import streamlit as st
from backend import answer, index_pdfs, load_pdfs
import os

# ---- Page Config ---- #
st.set_page_config(
    page_title="Network Security Assistant",
    page_icon="🛡️",
    layout="wide"
)

# ---- Custom CSS Styling ---- #
st.markdown("""
<style>

body {
    background-color: #0e1117;
}

.sidebar .sidebar-content {
    background: #111827 !important;
    border-right: 1px solid #1f2937;
    color: white;
}

.block-container {
    padding-top: 2rem;
}

/* Message Bubbles */
.user-bubble {
    background: linear-gradient(135deg, #1f2937, #111827);
    padding: 15px;
    border-radius: 12px;
    margin: 10px 0;
    color: #e2e8f0;
    border: 1px solid #374151;
    animation: fadeIn 0.5s ease-in-out;
}

.bot-bubble {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    padding: 15px;
    border-radius: 12px;
    margin: 10px 0;
    color: #93c5fd;
    border: 1px solid #1e40af;
    animation: fadeInUp 0.6s ease-in-out;
}

@keyframes fadeIn {
    from {opacity: 0;}
    to {opacity: 1;}
}

@keyframes fadeInUp {
    from {opacity: 0; transform: translateY(6px);}
    to {opacity: 1; transform: translateY(0);}
}

/* Text Input */
input {
    color: white !important;
}

/* Buttons */
button {
    transition: 0.2s ease-in-out;
}
button:hover {
    transform: scale(1.05);
}

</style>
""", unsafe_allow_html=True)


# ---- Title ---- #
st.markdown("<h1 style='text-align:center; color:#60a5fa;'>🛡️ Network Security Assistant (RAG Chatbot)</h1>", unsafe_allow_html=True)
st.write("---")


# ---- Sidebar ---- #
with st.sidebar:
    st.markdown("### 📚 Knowledge Base")

    uploaded_files = st.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

    if uploaded_files:
        for f in uploaded_files:
            path = os.path.join("pdfs", f.name)
            with open(path, "wb") as out:
                out.write(f.read())
        st.success("📄 PDFs uploaded!")

    if st.button("📌 Build Knowledge Base"):
        msg = index_pdfs()
        st.success(msg)

    st.info(f"📑 Current PDFs: {len(load_pdfs())}")


# ---- Chat History ---- #
if "messages" not in st.session_state:
    st.session_state["messages"] = []


# ---- Display Chat Messages ---- #
for role, msg in st.session_state["messages"]:
    if role == "user":
        st.markdown(f"<div class='user-bubble'>🧑‍💻 {msg}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-bubble'>🤖 {msg}</div>", unsafe_allow_html=True)


# ---- Input Box ---- #
prompt = st.chat_input("Ask a network security question...")

if prompt:
    st.session_state["messages"].append(("user", prompt))
    st.markdown(f"<div class='user-bubble'>🧑‍💻 {prompt}</div>", unsafe_allow_html=True)

    with st.spinner("Analysing security context... 🔍"):
        response = answer(prompt)

    st.session_state["messages"].append(("assistant", response))
    st.markdown(f"<div class='bot-bubble'>🤖 {response}</div>", unsafe_allow_html=True)


# ---- Reset Chat ---- #
if st.button("🧹 Clear Chat"):
    st.session_state["messages"] = []
    st.experimental_rerun()
