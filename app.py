import streamlit as st

import vector_store
from rag_pipeline import answer, prepare

st.title("Domain RAG Chatbot")
st.write("Ask questions about your PDF documents.")

# keep data between reruns
if "messages" not in st.session_state:
    st.session_state.messages = []
    index, chunks = vector_store.load()   # reuse saved index if there is one
    st.session_state.index = index
    st.session_state.chunks = chunks
    st.session_state.names = []
    if chunks:
        st.session_state.names = sorted(set(c["source"] for c in chunks))

# ---- sidebar ----
st.sidebar.header("Documents")
files = st.sidebar.file_uploader("Upload PDFs", type=["pdf"], accept_multiple_files=True)

if st.sidebar.button("Process Documents"):
    if not files:
        st.sidebar.warning("Upload at least one PDF first.")
    else:
        with st.spinner("Processing..."):
            index, chunks, errors = prepare(files)
        for e in errors:
            st.sidebar.error(e)
        if index is not None:
            st.session_state.index = index
            st.session_state.chunks = chunks
            st.session_state.names = [f.name for f in files]
            st.session_state.messages = []
            st.sidebar.success("Done. " + str(len(chunks)) + " chunks created.")

if st.session_state.names:
    st.sidebar.write("Loaded files:")
    for name in st.session_state.names:
        st.sidebar.write("- " + name)

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

if st.sidebar.button("Remove Documents"):
    vector_store.delete()
    st.session_state.index = None
    st.session_state.chunks = None
    st.session_state.names = []
    st.session_state.messages = []
    st.rerun()

# ---- chat history ----
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])
        if m["sources"]:
            st.caption("Sources: " + ", ".join(m["sources"]))

# ---- new question ----
question = st.chat_input("Ask a question")

if question:
    st.session_state.messages.append({"role": "user", "content": question, "sources": []})
    with st.chat_message("user"):
        st.write(question)

    sources = []
    if st.session_state.index is None:
        reply = "Please upload and process a PDF first."
    else:
        try:
            reply, sources = answer(question, st.session_state.index, st.session_state.chunks)
        except Exception as e:
            reply = "Something went wrong: " + str(e)

    with st.chat_message("assistant"):
        st.write(reply)
        if sources:
            st.caption("Sources: " + ", ".join(sources))
    st.session_state.messages.append({"role": "assistant", "content": reply, "sources": sources})

st.divider()
st.caption("AI can make mistakes. Please verify important information in the original document.")
