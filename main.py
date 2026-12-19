
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage
)
from tools import get_exchange_rate, convert_currency

load_dotenv()

# 1. Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

# 2. Define tools
tools = [
    get_exchange_rate,
    convert_currency
]

# 3. Create tool registry
tool_map = {
    tool.name: tool for tool in tools
}

# 4. Bind tools
llm_with_tools = llm.bind_tools(tools)

MAX_ITERATIONS = 10

SYSTEM_PROMPT = """
You are an intelligent currency exchange assistant.

Rules:
1. Never invent exchange rates.
2. Use get_exchange_rate to retrieve exchange rates.
3. Use convert_currency for currency calculations.
4. Use the exchange rate provided by the user when available.
5. Ask for clarification if required information is missing.
6. Understand follow-up questions using conversation history.
7. Retrieve exchange rates before conversion when necessary.
8. Never present failed tool results as successful.
9. Provide clear and concise answers.
"""


# 5. Agent execution function
def run_agent(messages):

    for iteration in range(MAX_ITERATIONS):

        response = llm_with_tools.invoke(messages)

        messages.append(response)

        # No additional tools required
        if not response.tool_calls:
            return response.content

        # Execute requested tools
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            print(f"\n[Tool] {tool_name}")
            print(f"[Arguments] {tool_args}")

            try:

                selected_tool = tool_map[tool_name]

                result = selected_tool.invoke(tool_args)

                print(f"[Result] {result}")

                tool_message = ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id,
                    name=tool_name
                )

            except Exception as e:

                tool_message = ToolMessage(
                    content=f"Tool execution failed: {str(e)}",
                    tool_call_id=tool_id,
                    name=tool_name,
                    status="error"
                )

            messages.append(tool_message)

    return "Maximum iterations reached. Please try again."


# 6. Main chatbot function
def main():

    messages = [
        SystemMessage(content=SYSTEM_PROMPT)
    ]

    print("=" * 50)
    print("       AI CURRENCY EXCHANGE ASSISTANT")
    print("=" * 50)

    print("Type 'exit' to quit.")
    print("Type 'clear' to reset conversation.")
    print("Type 'history' to view conversation history.")

    while True:

        query = input("\nYou: ").strip()

        # Exit chatbot
        if query.lower() == "exit":
            print("\nAssistant: Goodbye!")
            break

        # Clear conversation
        if query.lower() == "clear":

            messages = [
                SystemMessage(content=SYSTEM_PROMPT)
            ]

            print("Conversation history cleared.")
            continue

        # Display conversation history
        if query.lower() == "history":

            for message in messages:

                print(f"\n{type(message).__name__}:")

                print(message.content)

                if getattr(message, "tool_calls", None):
                    print("Tool calls:", message.tool_calls)

            continue

        # Ignore empty input
        if not query:
            continue

        # Save history length before this turn
        previous_length = len(messages)

        # Append user message
        messages.append(
            HumanMessage(content=query)
        )

        try:

            answer = run_agent(messages)

            print(f"\nAssistant: {answer}")

        except Exception as e:

            # Remove incomplete turn from history
            del messages[previous_length:]

            print(f"\nError: {str(e)}")


# 7. Entry point
if __name__ == "__main__":
    main()
