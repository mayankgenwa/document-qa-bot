import streamlit as st
import os
import subprocess
from query import query_rag_pipeline

st.set_page_config(page_title="Document Q&A Bot", page_icon="📚", layout="centered")

st.title("📚 Document Q&A Assistant")
st.markdown("Ask questions about your proprietary documents. All answers are grounded strictly in your local data.")

with st.sidebar:
    st.header("Settings")
    top_k = st.slider("Number of reference chunks to retrieve", min_value=1, max_value=5, value=3)
    
    st.divider()
    st.markdown("**Admin Panel**")
    if st.button("Re-Index Documents"):
        with st.spinner("Parsing and indexing data..."):
            try:
                result = subprocess.run(["python", "-m", "src.ingest"], capture_output=True, text=True)
                if result.returncode == 0:
                    st.success("Database successfully updated!")
                else:
                    st.error(f"Error during indexing:\n{result.stderr}")
            except Exception as e:
                st.error(f"Failed to run ingestion: {str(e)}")

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question about your files..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            response_data = query_rag_pipeline(prompt, k=top_k)
            
            if "error" in response_data:
                st.error(response_data["error"])
            else:
                answer = response_data["answer"]
                citations = response_data["citations"]
                
                st.markdown(answer)
                
                if citations:
                    st.divider()
                    st.markdown("**Sources used:**")
                    for cite in citations:
                        st.caption(f"📄 {cite}")
                        
                st.session_state.messages.append({"role": "assistant", "content": answer})