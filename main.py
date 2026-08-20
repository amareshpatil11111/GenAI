import os  # For accessing system environment variables (like API keys)
import sys  # For stdout encoding configuration
import warnings  # For managing and suppressing warning messages
from datetime import datetime
from dotenv import load_dotenv  # For loading environment variables from a .env file
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage  # For message classes
from langchain_core.tools import tool  # Decorator to define custom tools that the agent can use
from langchain_groq import ChatGroq  # For interacting with the Groq LLM API
from langgraph.prebuilt import create_react_agent  # For creating a ReAct agent with tools

# Suppress deprecation warnings for a clean user interface
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# Ensure stdout uses UTF-8 to handle emojis and special symbols on Windows consoles
sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables from .env file
load_dotenv()

# ----------------- Tools Definition -----------------

@tool
def calculator(a: float, b: float) -> str:
    """Useful for performing basic arithmetic calculations with numbers"""
    print("\n[Tool Call: calculator]")
    return f"The sum of {a} and {b} is {a + b}"

@tool
def say_hello(name: str) -> str:
    """Useful for greeting a user"""
    print("\n[Tool Call: say_hello]")
    return f"Hello {name}, I hope you are well today"

@tool
def get_current_time() -> str:
    """Useful for checking the current date and time."""
    print("\n[Tool Call: get_current_time]")
    return f"The current date and time is {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

tools = [calculator, say_hello, get_current_time]

# ----------------- Streamlit UI Detection & Run -----------------

# Safely check if the script is being executed by Streamlit
try:
    import streamlit as st
    is_streamlit = st.runtime.exists()
except ImportError:
    is_streamlit = False

if is_streamlit:
    # ----------------- Simplified Streamlit Application -----------------
    st.set_page_config(
        page_title="Jarvis AI",
        page_icon="🤖",
        layout="centered"
    )
    
    st.title("🤖 Jarvis AI Assistant")
    st.caption("A simple, tool-augmented conversational assistant powered by Groq.")
    
    # Model Selection & History Management Sidebar
    with st.sidebar:
        st.subheader("Settings")
        default_model = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")
        selected_model = st.selectbox(
            "Select Model",
            ["qwen/qwen3.6-27b", "llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"],
            index=0
        )
        st.write("Current Default:", default_model)
        
        st.markdown("---")
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display past chat history messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User Input Chat Box
    if user_input := st.chat_input("Ask Jarvis anything..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""

            # Reconstruct conversation history for LangGraph ReAct agent
            history_messages = [SystemMessage(content="You are Jarvis, an intelligent, polite, and helpful AI assistant.")]
            for msg in st.session_state.messages[:-1]:
                if msg["role"] == "user":
                    history_messages.append(HumanMessage(content=msg["content"]))
                else:
                    history_messages.append(AIMessage(content=msg["content"]))
            
            # Append the latest user message
            history_messages.append(HumanMessage(content=user_input))

            try:
                groq_key = os.getenv("GROQ_API_KEY")
                if not groq_key:
                    st.error("GROQ_API_KEY is not set in the environment or `.env` file.")
                    st.stop()

                model = ChatGroq(model=selected_model, temperature=0)
                agent_executor = create_react_agent(model, tools, prompt="You are Jarvis, an intelligent, polite, and helpful AI assistant.")
                
                # Stream the response back in real-time
                for chunk, metadata in agent_executor.stream(
                    {"messages": history_messages},
                    stream_mode="messages"
                ):
                    node = metadata.get("langgraph_node")
                    if node == "agent" and chunk.content:
                        full_response += chunk.content
                        response_placeholder.markdown(full_response)
                    elif node == "agent" and hasattr(chunk, "tool_calls") and chunk.tool_calls:
                        for tool_call in chunk.tool_calls:
                            st.toast(f"🔧 Running tool `{tool_call['name']}`...", icon="⚙️")
                    elif node == "tools":
                        tool_name = getattr(chunk, "name", "unknown")
                        tool_output = chunk.content
                        st.caption(f"⚙️ **Tool `{tool_name}` output:**\n{tool_output}")

                # Save assistant response
                st.session_state.messages.append({"role": "assistant", "content": full_response})

            except Exception as e:
                st.error(f"Error running agent: {e}")

else:
    # ----------------- Command Line Interface (CLI) -----------------
    def main():
        groq_key = os.getenv("GROQ_API_KEY")
        model_name = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")
        
        print(f"Initializing Groq model: {model_name}...")
        if not groq_key:
            print("Warning: GROQ_API_KEY is not set in environment.")
            
        model = ChatGroq(model=model_name, temperature=0)
        prompt = "You are Jarvis, an intelligent, polite, and helpful AI assistant."
        agent_executor = create_react_agent(model, tools, prompt=prompt)
        
        print("Welcome! I'm Jarvis, your AI assistant. Type 'quit' to exit.")
        print("You can ask me to perform calculations or chat with me.")
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
            except KeyboardInterrupt:
                print("\nExiting...")
                break
                
            if user_input.lower() == "quit":
                break
            
            print("\nJarvis: ", end="", flush=True)
            
            # Stream the agent's response in real-time
            for chunk, metadata in agent_executor.stream(
                {"messages": [HumanMessage(content=user_input)]},
                stream_mode="messages"
            ):
                if metadata.get("langgraph_node") == "agent" and chunk.content:
                    print(chunk.content, end="", flush=True)
            print()

    if __name__ == "__main__":
        main()