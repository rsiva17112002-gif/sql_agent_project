
import streamlit as st
import json

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from db_connection import engine
from sqlalchemy import text


# Page configuration
st.set_page_config(
    page_title="AI SQL Assistant",
    page_icon="🤖",
    layout="wide"
)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.title("🤖 AI SQL Agent")

    st.write("MySQL Database Assistant")

    st.divider()

    st.subheader("Database Status")

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        st.success("Database Connected")

    except Exception as e:
        st.error("Database Connection Failed")
        st.caption(str(e))

    st.divider()

    st.subheader("Features")

    st.markdown("""
    - Natural Language to SQL
    - Read-only SQL execution
    - Database schema inspection
    - AI-powered query explanations
    - Conversation history
    """)

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Main UI
st.title("💬 AI SQL Assistant")

st.caption(
    "Ask questions about your MySQL employees database "
    "using natural language."
)


# Welcome message
if not st.session_state.messages:
    st.info(
        "Welcome! Ask me anything about your employees database."
    )

    st.markdown("### Example Questions")

    st.markdown("""
    - Show all employees.
    - How many employees are there?
    - Find employees in Chennai.
    - Show employees with salary greater than 50000.
    - What is the highest employee salary?
    """)


# Display conversation history
for message in st.session_state.messages:

    if isinstance(message, HumanMessage):

        with st.chat_message("user"):
            st.write(message.content)

    elif isinstance(message, AIMessage):

        if message.tool_calls:

            with st.expander("🔍 SQL Agent Tool Calls"):

                for tool_call in message.tool_calls:

                    st.write(
                        f"Tool: {tool_call['name']}"
                    )

                    args = tool_call.get("args", {})

                    if tool_call["name"] == "execute_readonly_sql":
                        st.code(
                            args.get("query", ""),
                            language="sql"
                        )
                    else:
                        st.json(args)

        if message.content:

            with st.chat_message("assistant"):
                st.markdown(message.content)

    elif isinstance(message, ToolMessage):

        with st.expander(
            f"📊 Tool Result: {message.name}"
        ):

            try:
                result = json.loads(message.content)

                if isinstance(result, list):
                    st.dataframe(
                        result,
                        use_container_width=True
                    )
                else:
                    st.json(result)

            except (json.JSONDecodeError, TypeError):
                st.write(message.content)


# Chat input
user_question = st.chat_input(
    "Ask your database question..."
)


if user_question:

    # Display user question
    st.chat_message("user").write(user_question)

    # Add question to conversation history
    st.session_state.messages.append(
        HumanMessage(content=user_question)
    )

    try:

        with st.chat_message("assistant"):

            with st.spinner(
                "AI is analyzing your database..."
            ):

                response = agent.invoke({
                    "messages": st.session_state.messages
                })

                # Save conversation history
                st.session_state.messages = (
                    response["messages"]
                )

            # Display final AI response
            final_message = response["messages"][-1]

            st.markdown(final_message.content)

        # Refresh UI to display SQL calls and results
        st.rerun()

    except Exception as e:

        st.error(f"Agent Error: {str(e)}")
