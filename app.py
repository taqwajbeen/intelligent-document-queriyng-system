import streamlit as st
from bedrock_utils import query_knowledge_base, generate_response, valid_prompt

# Page Title
st.title("Bedrock Chat Application")

# Sidebar configuration
st.sidebar.header("Configuration")

# Model selection
model_id = st.sidebar.selectbox(
    "Select LLM Model",
    [
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-5-sonnet-20240620-v1:0"
    ]
)

# Knowledge Base ID input
kb_id = st.sidebar.text_input("Knowledge Base ID", "your-knowledge-base-id")

# LLM parameter controls
temperature = st.sidebar.select_slider(
    "Temperature",
    [i / 10 for i in range(0, 11)],
    0.2
)
top_p = st.sidebar.select_slider(
    "Top_P",
    [i / 100 for i in range(1, 101)],
    0.9
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display existing chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Main user input area
if prompt := st.chat_input("Ask a question about your documents..."):

    # Store and display the user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Validate prompt based on your custom rules
    if valid_prompt(prompt, model_id):

        # Retrieve context from the Knowledge Base
        try:
            kb_results = query_knowledge_base(prompt, kb_id)
            st.sidebar.write("KB results retrieved:", len(kb_results))
            print("KB Results: ", kb_results)
        except Exception as e:
            kb_results = []
            st.sidebar.error(f"Knowledge Base error: {e}")

        # Generate model response using retrieved context
        try:
            response = generate_response(
                prompt=prompt,
                model_id=model_id,
                kb_context=kb_results,
                temperature=temperature,
                top_p=top_p
            )
        except Exception as e:
            response = "An error occurred while generating the response."
            st.sidebar.error(f"LLM error: {e}")

    else:
        response = "I can't process that. Please try again."

    # Display assistant message
    with st.chat_message("assistant"):
        st.markdown(response)

    # Save to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
