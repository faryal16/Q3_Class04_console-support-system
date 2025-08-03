# 🤖 Console Support System

A CLI-based multi-agent AI support assistant that intelligently routes and handles user support issues (billing, technical, general) using OpenRouter-compatible models like Gemini (via GPT-3.5-turbo).

---

## 🚀 Features

- 🔄 **Triage Agent**: Automatically routes the conversation to the correct specialist agent based on user issue type.
- 💰 **Billing Support Agent**: Handles payment status and refund requests.
- 🛠️ **Technical Support Agent**: Assists with system logs and service restarts.
- 📦 **General Support Agent**: Answers common questions using an FAQ tool.
- 🤝 **Tool Functions**: Each agent uses dedicated tools for specific tasks, e.g. refunds, log checks, and service restarts.
- 🔐 **API via OpenRouter**: Connects to OpenRouter's GPT-compatible API endpoints for response generation.

---

## 🧱 Tech Stack

- Python 3.9+
- [agents](https://pypi.org/project/agents/)
- Pydantic
- python-dotenv
- OpenRouter API (OpenAI-compatible)

---

## 📦 Installation

```bash
git clone https://github.com/faryal16/Q3_Class04_console-support-system.git
cd Q3_Class04_console-support-system
pip install -r requirements.txt
```

## 🔐 Environment Setup
Create a .env file in the root directory with your OpenRouter API key:

```bash
env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```
> Get your API key from https://openrouter.ai

## ▶️ Usage
Run the app via the terminal:

```bash
python main.py
```

Then follow the prompts to:

- Enter your name

- Confirm if you're a premium user

- Select the type of issue (Billing, Technical, General)

- Describe your issue

## 🧠 Agents Overview

| Agent         | Purpose                          | Tools Used                      |
|---------------|----------------------------------|----------------------------------|
| `TriageAgent` | Routes to correct specialist agent | (handoffs only)                 |
| `BillingAgent`| Handles billing/refund issues     | `pay_status`, `refund`          |
| `TechAgent`   | Assists with tech issues          | `check_logs`, `restart_service` |
| `GeneralAgent`| Answers general/FAQ questions     | `faq_response`                  |

## ⚙️ Tooling Logic
- refund() – Only available to premium users.

- restart_service() – Only allowed for technical issues.

- check_logs() – Returns system operational status.

- faq_response() – Directs user to FAQ documentation.

## 🧪 Example Flow
```text
👤 Name: Alice
💎 Are you a premium user? (yes/no): yes
🔢 Choose (1–4): 1

🤖 Entering Billing Support...
📜 Your message: I want a refund

✅ Response:
✅ Refund issued for premium user Alice.
```
## 🛑 Exit
You can exit at any time by entering 4 from the main menu or typing back while chatting with a support agent.

## 📄 License
MIT License — feel free to use, modify, and contribute.






