# 🤖 Jarvis - AI Assistant

Jarvis is an intelligent, tool-augmented conversational AI assistant built in Python using **LangGraph**, **LangChain Core**, and **Groq**'s ultra-fast LLM inference engine. It utilizes the **ReAct** (Reasoning and Acting) agent architecture to understand user queries, dynamically invoke specialized tools when needed, and stream real-time responses directly to the terminal.

---

## 📑 Table of Contents
- [Features](#-features)
- [Architecture](#-architecture)
- [Workflow](#-workflow)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Getting Started & Installation](#-getting-started--installation)
- [Configuration](#-configuration)
- [Running the Project](#-running-the-project)
- [Usage Examples](#-usage-examples)
- [Extending Jarvis (Adding Custom Tools)](#-extending-jarvis-adding-custom-tools)

---

## ✨ Features

- **⚡ Blazing-Fast LLM Inference**: Powered by Groq's LPUs using models like `qwen/qwen3.6-27b`.
- **🧠 ReAct Agent Paradigm**: Employs LangGraph's prebuilt ReAct architecture for structured reasoning, tool selection, and execution.
- **🛠️ Extensible Tool System**: Easily define and attach custom tools using LangChain's `@tool` decorator.
- **🌊 Real-Time Streaming**: Streams tokens directly to the console for a fluid conversational experience.
- **🔒 Environment Configuration**: Safely manages API credentials and model configurations using `.env` files.

---

## 🏛️ Architecture

The project is structured around the modular LangGraph agent framework and Groq's chat model integration, supporting both CLI and Web browser interfaces:

```mermaid
graph TD
    UserCLI([👤 User / CLI]) -->|python main.py| MainCLI[main.py: CLI Interaction Loop]
    UserWeb([🌐 User / Browser]) -->|streamlit run main.py| MainWeb[main.py: Streamlit Web UI]
    
    MainCLI -->|HumanMessage| Agent[LangGraph ReAct Agent]
    MainWeb -->|HumanMessage| Agent
    
    subgraph Core Agent Reasoning Loop
        Agent <-->|Inference & Function Calling| Groq[ChatGroq LLM Engine]
        Agent -->|Decide Action| Decision{Needs Tool?}
        Decision -- Yes --> ToolExec[Execute Tool Node]
        ToolExec --> Calculator[🧮 Calculator Tool]
        ToolExec --> SayHello[👋 Say Hello Tool]
        ToolExec --> CurrentTime[📅 Get Current Time Tool]
        ToolExec --> CustomTools[🧩 Future Tools...]
        Calculator -->|Result| Agent
        SayHello -->|Result| Agent
        CurrentTime -->|Result| Agent
        CustomTools -->|Result| Agent
        Decision -- No --> Generate[Formulate Final Answer]
    end

    Generate -->|Token Stream| MainCLI
    Generate -->|Token Stream| MainWeb
```

### Key Components

1. **Unified Application Entrypoint (`main.py`)**:
   - **CLI Interface**: Standard terminal interactive prompt when executed directly.
   - **Streamlit Web UI**: Simple, clean chat interface when executed with `streamlit run main.py`.
2. **ReAct Agent (`create_react_agent`)**: Coordinates reasoning steps, tool calling, and response synthesis. Configured with a system persona identifying the agent as *Jarvis*.
3. **LLM Provider (`ChatGroq`)**: Interacts with the Groq API endpoint to produce deterministic responses (`temperature=0`).
4. **Tools Layer (`@tool`)**:
   - `calculator(a, b)`: Evaluates basic arithmetic operations.
   - `say_hello(name)`: Generates personalized greetings.
   - `get_current_time()`: Retrieves the current system date and time.

---

## 🔄 Workflow

```
[User Input] 
     │
     ▼
[HumanMessage Created] 
     │
     ▼
[LLM Evaluates Query] 
     │
     ├─► Case A: General Chat / Knowledge Question
     │      └─► Direct response synthesized
     │
     └─► Case B: Action Required (e.g., "Add 45 and 55")
            ├─► Tool call requested: `calculator(45, 55)`
            ├─► Tool executed -> Output: `The sum of 45.0 and 55.0 is 100.0`
            └─► Observation fed back to LLM to construct final answer
     │
     ▼
[Real-Time Token Streaming to Console]
```

---

## 📁 Project Structure

```text
Jarvis/
├── .env                # Environment variables (API keys, model selection)
├── .gitignore          # Files and directories ignored by Git
├── main.py             # Application entry point, tools, and interaction loop
├── requirements.txt    # Python package dependencies
└── README.md           # Project documentation
```

---

## 📋 Prerequisites

- **Python**: Version `3.10` or higher
- **Groq API Key**: A valid API key from [Groq Console](https://console.groq.com/)

---

## 🚀 Getting Started & Installation

### 1. Clone or Open the Repository
```bash
cd /path/to/Jarvis
```

### 2. Create and Activate a Virtual Environment
- **Windows (Command Prompt / PowerShell)**:
  ```powershell
  python -m venv .venv
  .venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

Create or update the `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=qwen/qwen3.6-27b
```

| Variable | Description | Default |
| :--- | :--- | :--- |
| `GROQ_API_KEY` | Your Groq API authentication key | *Required* |
| `GROQ_MODEL` | Groq model identifier | `qwen/qwen3.6-27b` |

> *Tip: You can also use other Groq supported models such as `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `gemma2-9b-it`, etc.*

---

## 💻 Running the Project

### 1. Command Line Interface (CLI)
Start Jarvis in the terminal by running:

```bash
python main.py
```

Once running, you will be greeted with:
```text
Initializing Groq model: qwen/qwen3.6-27b...
Welcome! I'm Jarvis, your AI assistant. Type 'quit' to exit.
You can ask me to perform calculations or chat with me.

You: 
```

### 2. Streamlit Web UI (Simple Interface)
Start Jarvis in your web browser by running:

```bash
streamlit run main.py
```

This launches a simple, clean native Streamlit chat interface in your browser featuring:
*   **Active Chat Stream**: Seamless real-time token streaming using Groq's fast inference.
*   **Model Selection**: Easily switch Groq models directly from the sidebar.
*   **Interactive Tool Notifications**: Toast alerts and execution output displays for tools (`calculator`, `say_hello`, `get_current_time`).

---

## 💬 Usage Examples

### 1. Basic Conversation
```text
You: Who are you?
Jarvis: I am Jarvis, your intelligent and polite AI assistant. How may I assist you today?
```

### 2. Tool Invocation - Calculator
```text
You: What is 128 plus 512?
Tool has been called.
Jarvis: The sum of 128.0 and 512.0 is 640.0.
```

### 3. Tool Invocation - Greeting
```text
You: Greet John
Tool has been called.
Jarvis: Hello John, I hope you are well today!
```

### 4. Exit
```text
You: quit
```

---

## 🧩 Extending Jarvis (Adding Custom Tools)

To equip Jarvis with new capabilities, define a new function using the `@tool` decorator in [main.py](file:///c:/Users/Adars/OneDrive/Desktop/Jarvis/main.py) and add it to the `tools` list:

```python
@tool
def get_weather(location: str) -> str:
    """Useful for checking the current weather in a given location."""
    # This is a mock implementation
    return f"The weather in {location} is currently sunny and 22°C."

# Add to tools array inside main.py:
tools = [calculator, say_hello, get_current_time, get_weather]
```

---

## ☁️ Deploying to Streamlit Community Cloud

You can deploy this application for free on [Streamlit Community Cloud](https://share.streamlit.io/).

### 1. Push to GitHub
Make sure your project repository is pushed to a public or private GitHub repository.

### 2. Configure Secrets on Streamlit Cloud
Since `.env` is ignored by Git, you must configure your API keys in the Streamlit Cloud Dashboard:
1. Log in to [Streamlit Community Cloud](https://share.streamlit.io/) and click **New App**.
2. Select your repository, branch, and set the **Main file path** to `main.py`.
3. Click on **Advanced settings** (or the gear icon next to your app).
4. In the **Secrets** text area, paste your environment variables in TOML format (see [.streamlit/secrets.toml.example](file:///.streamlit/secrets.toml.example) for reference):
   ```toml
   GROQ_API_KEY = "your-actual-groq-api-key"
   GROQ_MODEL = "qwen/qwen3.6-27b"
   ```
5. Click **Save** and click **Deploy**.

---

This project is licensed under the MIT License.

*Note: The README.md will be kept updated with any changes made to the codebase.*