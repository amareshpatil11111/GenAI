import os  # For accessing system environment variables (like API keys)
import sys  # For stdout encoding configuration
import warnings  # For managing and suppressing warning messages
from dotenv import load_dotenv  # For loading environment variables from a .env file
from langchain_core.messages import HumanMessage  # For representing messages sent by the user to the model
from langchain_core.tools import tool  # Decorator to define custom tools that the agent can use
from langchain_groq import ChatGroq  # For interacting with the Groq LLM API
from langgraph.prebuilt import create_react_agent  # For creating a ReAct (Reasoning and Acting) agent with tools

# Suppress deprecation warnings for a clean user interface
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# Ensure stdout uses UTF-8 to handle emojis and special symbols on Windows consoles
sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables from .env file
load_dotenv()

@tool
def calculator(a: float, b: float) -> str:
    """Useful for performing basic arithmetic calculations with numbers"""
    print("\n[Tool Call: calculator]")
    return f"The sum of {a} and {b} is {a + b}"
# A simple calculator tool that takes two numbers as input and returns their sum. The @tool decorator indicates that this function can be used as a tool by the agent.
    
@tool
def say_hello(name: str) -> str:
    """Useful for greeting a user"""
    print("\n[Tool Call: say_hello]")
    return f"Hello {name}, I hope you are well today"
# A simple greeting tool that takes a name as input and returns a greeting message. The @tool decorator indicates that this function can be used as a tool by the agent.

def main():
    groq_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")
    
    print(f"Initializing Groq model: {model_name}...")
    if not groq_key:
        print("Warning: GROQ_API_KEY is not set in environment.")
        
    model = ChatGroq(model=model_name, temperature=0)

    tools = [calculator, say_hello]
    prompt = "You are Jarvis, an intelligent, polite, and helpful AI assistant."
    agent_executor = create_react_agent(model, tools, prompt=prompt)
    # Create an agent executor using the REACT framework, which allows the agent to use the defined tools (calculator and say_hello) to perform tasks based on user input.
    
    print("Welcome! I'm Jarvis, your AI assistant. Type 'quit' to exit.")
    print("You can ask me to perform calculations or chat with me.")
    # Print a welcome message to the user, informing them about the capabilities of the assistant and how to exit the program.
    
    while True:  # Start an infinite loop to continuously accept user input until the user decides to quit.
        try:
            user_input = input("\nYou: ").strip()
        except KeyboardInterrupt:
            print("\nExiting...")
            break
            
        if user_input.lower() == "quit":
            break
        
        # Display a thinking indicator to show Jarvis is processing the reasoning tokens
        thinking_indicator_active = True
        print("\nJarvis: (thinking...) ", end="", flush=True)
        
        def print_response(text):
            nonlocal thinking_indicator_active
            if thinking_indicator_active:
                # Erase "(thinking...) " (14 characters)
                print("\b \b" * 14, end="", flush=True)
                thinking_indicator_active = False
            print(text, end="", flush=True)
        
        in_think = False
        buffer = ""
        
        # Stream the agent's response in real-time token-by-token.
        for chunk, metadata in agent_executor.stream(
            {"messages": [HumanMessage(content=user_input)]},
            stream_mode="messages"
        ):
            if metadata.get("langgraph_node") == "agent" and chunk.content:
                text = chunk.content
                buffer += text
                
                # Process the buffer to remove <think>...</think>
                while True:
                    if not in_think:
                        think_start = buffer.find("<think>")
                        if think_start != -1:
                            if think_start > 0:
                                print_response(buffer[:think_start])
                            in_think = True
                            buffer = buffer[think_start + 7:]
                        else:
                            possible_start = -1
                            for i in range(1, 7):
                                if buffer.endswith("<think"[:i]):
                                    possible_start = len(buffer) - i
                                    break
                            if possible_start != -1:
                                if possible_start > 0:
                                    print_response(buffer[:possible_start])
                                buffer = buffer[possible_start:]
                                break
                            else:
                                print_response(buffer)
                                buffer = ""
                                break
                    else:
                        think_end = buffer.find("</think>")
                        if think_end != -1:
                            in_think = False
                            buffer = buffer[think_end + 8:]
                        else:
                            possible_end = -1
                            for i in range(1, 8):
                                if buffer.endswith("</think"[:i]):
                                    possible_end = len(buffer) - i
                                    break
                            if possible_end != -1:
                                buffer = buffer[possible_end:]
                            else:
                                buffer = ""
                            break

        if buffer and not in_think:
            print_response(buffer)
            
        if thinking_indicator_active:
            # If the response ended but we never printed anything, clear the indicator
            print("\b \b" * 14, end="", flush=True)
            
        print()  # Print a newline after the response is complete to separate it from the next user input.
              
# The main function initializes the chatbot, defines the tools it can use, and handles the interaction loop with the user. The agent can perform calculations and greet users based on their input, and it streams responses in real-time.       
if __name__ == "__main__":
    main()