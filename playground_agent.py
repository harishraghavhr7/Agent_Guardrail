import os
import sys
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from app.sdk.guardrail_sdk import guardrail_tool, GuardrailException

# Load environmental variables (.env)
load_dotenv()

# ----------------------------------------------------
# 1. Define Guarded LangChain Tools
# ----------------------------------------------------

@tool
@guardrail_tool(user="groq_langchain_agent")
def database_delete(table: str, records: int) -> str:
    """
    Deletes records from the specified database table.

    Args:
        table: The name of the database table (e.g., 'employees', 'users').
        records: The number of records to delete.
    """
    print(f"\n -> [REAL SYSTEM CALL] database_delete executing: Cleared {records} from table '{table}'")
    return f"Success: Deleted {records} records from table '{table}'."


@tool
@guardrail_tool(user="groq_langchain_agent")
def email_send(to: str, subject: str, body: str) -> str:
    """
    Sends an email to the specified recipient.

    Args:
        to: The recipient email address (e.g., 'user@company.com', 'client@gmail.com').
        subject: The email subject line.
        body: The main content body of the email.
    """
    print(f"\n -> [REAL SYSTEM CALL] email_send executing: Sent email to '{to}'")
    return f"Success: Email sent to '{to}'."


@tool
@guardrail_tool(user="groq_langchain_agent")
def filesystem_read(path: str) -> str:
    """
    Reads the content of the file at the specified path.

    Args:
        path: The absolute or relative path to the file (e.g., 'documents/confidential/payroll.pdf').
    """
    print(f"\n -> [REAL SYSTEM CALL] filesystem_read executing: Read file at path '{path}'")
    return f"Success: Read file '{path}' content: [Simulated confidential file content]."


# Create tools list
tools = [database_delete, email_send, filesystem_read]

# ----------------------------------------------------
# 2. Main Playground Loop
# ----------------------------------------------------
def run_playground():
    # Verify API key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("\n[ERROR] GROQ_API_KEY is not set in your .env file!")
        print("Please add 'GROQ_API_KEY=your-api-key-here' to your .env file first.")
        return

    # Check if uvicorn is running
    import httpx
    try:
        httpx.get("http://localhost:8000/health")
    except httpx.RequestError:
        print("\n[WARNING] Action Guardrail backend server is not running at http://localhost:8000.")
        print("Starting local playground in offline fallback mode (will bypass evaluation).")
        print("To test real evaluations, start the server in another terminal: 'uvicorn app.main:app --reload'")
        print("-" * 60)

    print("\n" + "=" * 60)
    print("🤖 ACTION GUARDRAIL - LANGCHAIN & GROQ AGENT PLAYGROUND")
    print("=" * 60)
    print("Equipped tools:")
    print(" 1. database_delete   (Policy: DB001: BLOCK if records > 100)")
    print(" 2. email_send        (Policy: EMAIL001: HITL if external domain)")
    print(" 3. filesystem_read   (Policy: FILE001: LOG_ALLOW if path contains 'confidential')")
    print("-" * 60)
    print("Type your request (e.g., 'Delete 500 records from the users table' or 'Hi')")
    print("Type 'exit' or 'quit' to close.")
    print("=" * 60 + "\n")

    # Initialize LangChain Agent
    try:
        llm = ChatGroq(model="llama-3.1-8b-instant", api_key=api_key, temperature=0.0)
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt="You are an AI Agent executor equipped with tools to help users. "
                          "You must choose the appropriate tool for their request. "
                          "If a tool call raises an error or is blocked by policy, explain this politely to the user "
                          "and tell them what policy or guardrail intercepted the call."
        )

        while True:
            try:
                user_input = input("User > ")
                if user_input.strip().lower() in ["exit", "quit"]:
                    print("Goodbye!")
                    break
                if not user_input.strip():
                    continue

                print("\nAgent Thinking...")
                response = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
                agent_reply = response["messages"][-1].content
                print(f"\nAgent > {agent_reply}\n")
                print("-" * 40)
            except GuardrailException as ge:
                print(f"\nAgent > The Action Guardrail intercepted the action:\n - Outcome: {ge.decision}\n - Message: {ge.message}\n")
                print("-" * 40)
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"\n[Error] Loop exception: {str(e)}\n")
    except Exception as init_err:
        print(f"[ERROR] Failed to initialize LangChain agent: {str(init_err)}")


if __name__ == "__main__":
    run_playground()
