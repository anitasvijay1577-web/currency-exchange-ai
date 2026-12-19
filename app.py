
import streamlit as st

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage
)

from main import run_agent, SYSTEM_PROMPT


# 1. Page configuration
st.set_page_config(
    page_title="Currency Exchange AI",
    page_icon="💱",
    layout="wide"
)


# 2. Initialize LangChain conversation history
if "messages" not in st.session_state:

    st.session_state.messages = [
        SystemMessage(content=SYSTEM_PROMPT)
    ]


# 3. Initialize frontend chat history
if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


# 4. Sidebar
with st.sidebar:

    st.title("💱 Currency AI")

    st.markdown("### Technology Stack")

    st.markdown("""
    - LangChain
    - Groq
    - GPT OSS 20B
    - ExchangeRate API
    - Streamlit
    """)

    st.divider()

    st.markdown("### Available Tools")

    st.code("get_exchange_rate")
    st.code("convert_currency")

    st.divider()

    st.metric(
        "Messages",
        len(st.session_state.chat_history)
    )

    if st.button(
        "Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = [
            SystemMessage(content=SYSTEM_PROMPT)
        ]

        st.session_state.chat_history = []

        st.rerun()

    st.caption(
        "Exchange rates are indicative and "
        "may differ from bank or transaction rates."
    )


# 5. Main heading
st.title("💱 AI Currency Exchange Assistant")

st.caption(
    "Currency conversions powered by "
    "LangChain tool calling and Groq."
)


# 6. Dashboard metrics
col1, col2, col3 = st.columns(3)

col1.metric("Available Tools", 2)
col2.metric("Memory", "Enabled")
col3.metric("AI Engine", "Groq")

st.divider()


# 7. Function to display tool execution logs
def display_tool_logs(logs):

    if not logs:
        return

    with st.expander(
        f"🔧 Tool Execution ({len(logs)} events)"
    ):

        for log in logs:

            if log["type"] == "call":

                st.markdown(
                    f"**Tool:** `{log['name']}`"
                )

                st.json(log["args"])

            elif log["type"] == "result":

                if log.get("status") == "error":
                    st.error(log["content"])
                else:
                    st.success(
                        f"Result: {log['content']}"
                    )


# 8. Display previous conversations
for chat in st.session_state.chat_history:

    with st.chat_message(chat["role"]):

        st.markdown(chat["content"])

        display_tool_logs(
            chat.get("logs", [])
        )


# 9. Welcome message
if not st.session_state.chat_history:

    st.info("""
    Welcome! Ask me anything about currency exchange.

    Example queries:

    - What is the USD to INR exchange rate?
    - Convert 500 USD to INR.
    - Compare EUR and GBP exchange rates against INR.
    - Convert 1000 INR to USD.
    """)


# 10. Accept user input
query = st.chat_input(
    "Ask about currency conversions..."
)


if query:

    # Display user message
    with st.chat_message("user"):

        st.markdown(query)

    # Store frontend user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": query
    })

    # Save previous history length
    previous_length = len(
        st.session_state.messages
    )

    # Append HumanMessage
    st.session_state.messages.append(
        HumanMessage(content=query)
    )

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner(
            "Processing your request..."
        ):

            try:

                # Execute existing agent
                answer = run_agent(
                    st.session_state.messages
                )

                # Extract messages generated in this turn
                new_messages = (
                    st.session_state.messages[
                        previous_length:
                    ]
                )

                tool_logs = []

                # Extract tool calls and results
                for message in new_messages:

                    if isinstance(message, AIMessage):

                        for call in message.tool_calls:

                            tool_logs.append({
                                "type": "call",
                                "name": call["name"],
                                "args": call["args"]
                            })

                    elif isinstance(message, ToolMessage):

                        tool_logs.append({
                            "type": "result",
                            "content": message.content,
                            "status": getattr(
                                message,
                                "status",
                                "success"
                            )
                        })

                # Display final response
                st.markdown(answer)

                # Display tool execution logs
                display_tool_logs(tool_logs)

                # Save assistant response
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "logs": tool_logs
                })

            except Exception as e:

                # Roll back incomplete conversation
                del st.session_state.messages[
                    previous_length:
                ]

                error_message = (
                    f"Unable to process request: {str(e)}"
                )

                st.error(error_message)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_message,
                    "logs": []
                })
