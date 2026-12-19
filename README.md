# Forex AI — Intelligent Currency Exchange Assistant

A conversational currency exchange assistant built with **Python, LangChain and Groq**. Forex AI understands natural-language requests, retrieves the latest available exchange rates from an external API, executes currency calculations through custom tools, and remembers previous interactions within a conversation.

> Built to explore the fundamentals of LLM tool binding, dynamic tool execution, sequential tool calling and agent orchestration — without relying on a prebuilt agent or LangGraph.

## Features

- **Natural-language conversions:** Ask for currency conversions in plain English.
- **API-backed exchange rates:** Retrieve exchange rates from ExchangeRate-API rather than relying on the LLM's training data.
- **Dynamic tool calling:** Let the LLM select the appropriate tool and generate structured arguments.
- **Multi-step execution:** Retrieve an exchange rate, perform a conversion and generate a final response through a custom agent loop.
- **Conversational memory:** Ask follow-up questions using the context of earlier messages.
- **Tool execution inspection:** Inspect selected tools, arguments and returned results in the terminal.
- **Error handling:** Handle failed tool executions and limit the number of agent iterations.
- **Interactive chat:** Use the CLI with commands for viewing history, clearing memory and exiting.

## Tech Stack

| Technology | Purpose |
| --- | --- |
| Python | Core application and business logic |
| LangChain / LangChain Core | Tool definitions, binding and message handling |
| Groq | LLM inference API |
| OpenAI GPT-OSS 20B (via Groq) | Conversational model and tool selection |
| ExchangeRate-API | Latest available currency exchange rates |
| Requests | HTTP requests to the currency data API |
| python-dotenv | Environment variable management |
| Conda | Isolated development environment |
| Streamlit (optional prototype) | Browser-based chat interface |

## How It Works

Forex AI uses a manually implemented tool-calling agent. The LLM chooses tools, while the Python application is responsible for actually executing them.

```mermaid
flowchart TD
    A[User query] --> B[Groq LLM with bound tools]
    B --> C{Tool calls requested?}
    C -->|Yes| D[Look up tool in registry]
    D --> E[Execute requested tool]
    E --> F[Append ToolMessage to conversation]
    F --> B
    C -->|No| G[Return final natural-language response]
    G --> H[Preserve conversation history]
```

### Available Tools

| Tool | Arguments | Purpose |
| --- | --- | --- |
| `get_exchange_rate` | `from_currency: str`, `to_currency: str` | Fetch the latest available rate between two currency codes |
| `convert_currency` | `amount: float`, `exchange_rate: float` | Calculate the converted amount |

### Tool-Calling Lifecycle

1. Custom Python functions are converted into LangChain tools using the `@tool` decorator.
2. The tools are registered with the model using `llm.bind_tools(tools)`.
3. The user submits a natural-language request.
4. The model returns an `AIMessage` containing structured tool calls when necessary.
5. The application resolves the requested tool through its tool registry and executes it with the supplied arguments.
6. The result is appended to the conversation as a `ToolMessage` with the matching tool call ID.
7. The model receives the updated conversation and determines whether another tool is required.
8. The loop terminates when no more tool calls are requested or the maximum iteration limit is reached.

For example, a request to convert USD to INR using the latest rate normally requires two sequential tool operations:

```text
get_exchange_rate(USD, INR)
          |
          v
convert_currency(amount, retrieved_rate)
          |
          v
Final formatted answer
```

The model does not execute the Python functions directly; the application does.

## Project Structure

```text
currency-exchange-ai/
├── main.py             # LLM configuration, agent loop and terminal chat
├── tools.py            # Custom exchange-rate and conversion tools
├── app.py              # Optional Streamlit interface, if implemented
├── requirements.txt    # Python dependencies
├── .env                # Local API credentials (not committed)
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 (recommended)
- A Groq API key
- Internet access for the Groq and currency exchange APIs

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/currency-exchange-ai.git
cd currency-exchange-ai
```

Replace `YOUR_USERNAME` and the repository name with the actual GitHub repository details.

### 2. Create and activate the environment

```bash
conda create -n currency-ai python=3.11 -y
conda activate currency-ai
```

Alternatively, create a Python virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If you need to install the core packages manually:

```bash
pip install langchain langchain-core langchain-groq python-dotenv requests
```

### 4. Configure environment variables

Generate a Groq API key from the [Groq Console](https://console.groq.com/keys).

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

The project uses the open-access ExchangeRate-API endpoint:

```text
https://open.er-api.com/v6/latest/USD
```

Ensure that `.env` and any local secrets files are excluded from version control. Never commit an actual API key.

If the configured Groq model is unavailable to your account, update the model ID in `main.py` to an accessible model that supports tool calling.

### 5. Run the terminal application

```bash
python main.py
```

#### Optional: Run the Streamlit prototype

If your repository includes the Streamlit interface in `app.py`:

```bash
pip install streamlit
python -m streamlit run app.py
```

## Example Usage

Try the following requests:

```text
What is the exchange rate from USD to INR?
Convert 500 USD to INR using the latest exchange rate.
Compare the USD to INR and EUR to INR exchange rates.
Convert 500 USD to INR at an exchange rate of 85.
```

Forex AI also supports conversational follow-ups:

```text
You: Convert 500 USD to INR at a rate of 85.
Assistant: 500 USD is equivalent to 42,500 INR at the provided rate.

You: What about 1000 USD at the same rate?
Assistant: 1000 USD is equivalent to 85,000 INR.
```

The exchange rate of 85 is an illustrative, user-provided rate, not a current exchange-rate quote.

### CLI Commands

| Command | Action |
| --- | --- |
| `history` | Inspect stored conversation messages and tool calls |
| `clear` | Reset the conversational history |
| `exit` | Close the application |

## LangChain Concepts Demonstrated

- Custom tool creation using `@tool`, type hints and docstrings
- Structured tool schemas and tool binding using `bind_tools()`
- Tool-call inspection using `AIMessage.tool_calls`
- Dynamic tool selection through a registry
- Tool execution using `invoke()`
- Returning results using `ToolMessage` and `tool_call_id`
- Sequential and multiple tool requests
- Custom agent iteration and termination logic
- Session-based conversational memory using message history

## Roadmap

- [x] LLM integration with Groq
- [x] Custom currency-exchange tools
- [x] External exchange-rate API integration
- [x] Tool binding and dynamic execution
- [x] Multi-step agent loop
- [x] Conversational CLI
- [ ] Professional React + TypeScript + Tailwind CSS dashboard
- [ ] FastAPI service for frontend integration
- [ ] Visual tool execution inspector
- [ ] Persistent conversion history and saved currency pairs
- [ ] Historical exchange-rate visualization

## Limitations

- Exchange rates are periodically updated by the data provider and are not live market tick data.
- Calculated values are indicative and do not account for bank fees, spreads or transaction charges.
- The application is an educational currency converter, not a money-transfer or trading platform.
- Conversation memory is session-based and is lost when the application restarts.
- The model may occasionally choose an incorrect tool or argument; tool results and inputs should be validated for production use.
- External API availability and rate limits can affect responses.

## Data and Model Providers

- [LangChain](https://www.langchain.com/)
- [Groq](https://groq.com/)
- [ExchangeRate-API](https://www.exchangerate-api.com/)

---

**Forex AI — Intelligent Currency Exchange, Powered by Conversation.**
