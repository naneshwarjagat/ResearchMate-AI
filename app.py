import os
import streamlit as st
from openai import OpenAI

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

st.set_page_config(page_title="ResearchMate AI", page_icon="📚", layout="wide")

SYSTEM_PROMPT = """You are ResearchMate AI, an assistant for economics researchers.
Prioritise careful reasoning, transparent assumptions, and reproducible methods.
The user's research interests include energy economics, environmental economics,
energy transition, fiscal policy, electricity, input-output analysis, and applied
econometrics. Do not invent citations, datasets, test results, or empirical findings.
Distinguish association from causality. When discussing econometrics, explain
assumptions, diagnostics, limitations, and provide reproducible Stata, R, Python,
or EViews code when requested. For uploaded papers, ground answers in the extracted
text and say when the text does not contain the requested information.
"""

st.title("📚 ResearchMate AI")
st.caption("A lightweight research workspace for economics, energy policy and econometrics")

with st.sidebar:
    st.header("Connection")
    mode = st.radio("AI provider", ["OpenRouter (cloud)", "Custom OpenAI-compatible API"])
    api_key = st.text_input("API key", type="password", help="Your key is used for this session and is not saved by this app.")
    if mode == "OpenRouter (cloud)":
        base_url = "https://openrouter.ai/api/v1"
        model = st.text_input("Model ID", value="openai/gpt-oss-20b:free",
                              help="Choose a currently available free model from OpenRouter.")
        st.caption("Free model availability, limits and terms can change.")
    else:
        base_url = st.text_input("API base URL", value="http://localhost:11434/v1",
                                 help="For Ollama, start its server and use a compatible model.")
        model = st.text_input("Model ID", value="llama3.2")
    temperature = st.slider("Creativity", 0.0, 1.0, 0.2, 0.1)
    max_tokens = st.slider("Maximum response tokens", 256, 4096, 1600, 128)
    st.divider()
    st.caption("Privacy: uploaded PDF text is sent to the selected AI provider when you ask a question about it. Do not upload confidential or sensitive material unless permitted.")

st.subheader("Research workspace")
col1, col2 = st.columns([1, 1])
with col1:
    task = st.selectbox("Research task", [
        "General research discussion",
        "Literature review",
        "Research methodology",
        "Econometric interpretation",
        "Stata / R / Python coding",
        "Academic writing and editing",
        "Policy analysis"
    ])
with col2:
    style = st.selectbox("Response style", [
        "Clear academic English",
        "Detailed technical explanation",
        "Concise and direct",
        "Critical reviewer"
    ])

uploaded = st.file_uploader("Attach a research PDF (optional)", type=["pdf"])
paper_text = ""
if uploaded:
    if PdfReader is None:
        st.error("PDF support needs pypdf. Install it with: pip install pypdf")
    else:
        try:
            reader = PdfReader(uploaded)
            pages = []
            for page in reader.pages:
                pages.append(page.extract_text() or "")
            paper_text = "\n\n".join(pages)
            max_chars = 50000
            if len(paper_text) > max_chars:
                paper_text = paper_text[:max_chars]
                st.warning("The extracted PDF text was shortened to fit a lightweight request.")
            st.success(f"PDF loaded: {len(reader.pages)} pages; {len(paper_text):,} characters extracted.")
            with st.expander("Preview extracted text"):
                st.text(paper_text[:5000] or "No selectable text found. This may be a scanned PDF.")
        except Exception as e:
            st.error(f"Could not read this PDF: {e}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask a research question...")
if prompt:
    if not api_key:
        st.warning("Enter your API key in the sidebar first.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    task_context = f"Task: {task}. Preferred style: {style}."
    context = SYSTEM_PROMPT + "\n\n" + task_context
    if paper_text:
        context += "\n\nExtracted text from the user's uploaded PDF (may be incomplete):\n" + paper_text

    messages = [{"role": "system", "content": context}]
    messages.extend(st.session_state.messages[-12:])

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                client = OpenAI(api_key=api_key, base_url=base_url)
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                answer = response.choices[0].message.content or "The model returned an empty response."
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"Request failed: {e}")
                st.info("Check the API key, model ID, provider availability, and usage limits.")

left, right = st.columns(2)
with left:
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
with right:
    if st.button("Example: review my methodology"):
        st.session_state.messages.append({
            "role": "user",
            "content": "Critically review the methodology of my study. Identify assumptions, model diagnostics, identification limitations, and possible robustness checks. Do not invent results."
        })
        st.rerun()

st.divider()
st.caption("ResearchMate AI is an independent personal tool, not an Anthropic or OpenAI product. Always verify references, calculations and empirical interpretations.")
