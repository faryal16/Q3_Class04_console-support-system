import os
from agents import (
    Agent, Runner, RunConfig, AsyncOpenAI, OpenAIChatCompletionsModel,
    function_tool, set_tracing_disabled
)
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
set_tracing_disabled(disabled=True)

api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    raise ValueError("Missing OPENROUTER_API_KEY in .env")

# OpenAI-compatible Gemini via OpenRouter
provider = AsyncOpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

model = OpenAIChatCompletionsModel(
    model="openai/gpt-3.5-turbo",  # Updated to Gemini
    openai_client=provider
)

config = RunConfig(model=model, model_provider=provider)

# ------------------------- User Context -------------------------
class UserContext(BaseModel):
    name: str
    is_premium_user: bool
    issue_type: str  # billing, technical, general


# ------------------------- Tools -------------------------
@function_tool(name_override="pay_status", description_override="Check user payment status")
def pay_status(ctx: UserContext):
    return f"🗓️ Payment for {ctx.name} was received on July 28, 2025."


@function_tool(name_override="refund", description_override="Use this tool when a user wants a refund")
def refund(ctx: UserContext):
    if ctx.is_premium_user:
        return f"✅ Refund issued for premium user {ctx.name}."
    return "❌ Refund not allowed. You are not a premium user."


@function_tool(name_override="check_logs", description_override="Check system logs")
def check_logs(ctx: UserContext):
    return f"📊 All systems are operational for {ctx.name}."


@function_tool(name_override="restart_service", description_override="Restart the user service")
def restart_service(ctx: UserContext):
    if ctx.issue_type == "technical":
        return f"🔧 Restarted service for {ctx.name}."
    return "❌ Service restart is only allowed for technical issues."


@function_tool(name_override="faq_response", description_override="Provide FAQ help")
def faq_response(ctx: UserContext):
    return "ℹ️ Visit help.example.com for our FAQ."


# ------------------------- Specialized Agents -------------------------
billing_agent = Agent(
    name="BillingAgent",
    instructions=(
        "You are a billing support assistant. Help users with billing-related questions. "
        "You are always given full context, including the user's name, premium status, and issue type — you never need to ask the user for this. "
        "Use the tools provided to check payment status or process refunds. "
        "Always use the `refund` tool when a user asks for a refund. "
        "Only respond directly if none of the tools are appropriate."
    ),
    tools=[pay_status, refund]
)


technical_agent = Agent(
    name="TechAgent",
    instructions=(
        "You are a technical support agent. Help users with service issues. "
        "Use tools such as `check_logs` and `restart_service` if appropriate. "
        "Refer to `issue_type` in context to validate whether actions are allowed."
    ),
    tools=[check_logs, restart_service]
)


general_agent = Agent(
    name="GeneralAgent",
    instructions=(
        "You are a general support assistant. Use the `faq_response` tool to help answer general questions. "
        "You are not allowed to handle billing or technical issues."
    ),
    tools=[faq_response]
)


# ------------------------- Triage Agent -------------------------
def triage_logic(user_input: str, context: UserContext):
    if context.issue_type == "billing":
        return billing_agent
    elif context.issue_type == "technical":
        return technical_agent
    else:
        return general_agent


triage_agent = Agent(
    name="TriageAgent",
    instructions=(
        "You are the triage support agent. Your job is to read the user message and route the conversation "
        "to the appropriate agent based on the user's issue_type in context. "
        "The issue_type will be one of: 'billing', 'technical', or 'general'. "
        "Do not try to solve the issue yourself. Just hand off to the correct agent."
    ),
    handoffs=[
        (triage_logic, [billing_agent, technical_agent, general_agent])
    ]
)


# ------------------------- CLI App -------------------------
def main():
    print("\n🎓 Welcome to Console Support System")
    print("========================================")

    user_name = input("\n👤Enter Your Name: ").strip()
    premium = input("💎 Are you a premium user? (yes/no): ").strip().lower() == "yes"

    while True:
        print("\n📂 What type of issue are you facing?")
        print("1. 💰 Billing")
        print("2. 🛠️ Technical")
        print("3. 📦 General")
        print("4. 🚪 Exit")

        choice = input("🔢 Choose (1–4): ").strip()

        if choice == "4":
            print("\n👋 Exiting. Thank you for using the support system!")
            break

        issue_map = {
            "1": "billing",
            "2": "technical",
            "3": "general"
        }

        issue = issue_map.get(choice)
        if not issue:
            print("❌ Invalid choice. Please try again.")
            continue

        context = UserContext(name=user_name, is_premium_user=premium, issue_type=issue)

        print(f"\n🤖 Entering {issue.capitalize()} Support. Type 'back' to return to main menu.")

        # Start sub-loop for this issue type
        while True:
            print("\n✍️ Please describe your issue:")
            user_input = input("📜 Your message: ").strip()

            if user_input.lower() in ["back", "menu", "exit"]:
                break

            result = Runner.run_sync(
                input=user_input,
                starting_agent=triage_agent,  # Use triage agent
                run_config=config,
                context=context
            )

            print("\n✅ Response from Support Agent")
            print("----------------------------------------")
            print(result.final_output)
            print("----------------------------------------")


# Entry point
if __name__ == "__main__":
    main()
