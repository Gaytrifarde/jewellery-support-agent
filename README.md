<div align="center">

# 💍 Aurelia Jewels Support Agent

**An AI agent that handles order lookups, returns and support tickets for a fictional jewellery store**

[![Open the live demo](https://img.shields.io/badge/▶_Try_the_live_demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://jewellery-support-agent-r6tpbzjz2nncacojenbzij.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?logo=googlegemini&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)

[Try it](#-try-it) • [How it works](#-how-it-works) • [Testing](#-testing) • [Setup](#-setup)

</div>

> All stores, orders and emails here are fake. Please don't enter real personal information.

## ✨ Features
| Feature | What it does |
|---|---|
| 🔎 Order lookup | Needs a matching order ID and email |
| 📏 Return rules | 15-day window, delivered only, no engraved items (checked in code) |
| ✅ Confirmation | A return starts only when you click **Confirm** |
| 🎫 Human handoff | Raises a ticket, e.g. for damaged items |
| 📋 Tool logs | Sidebar shows which tools ran |

## 🎮 Try it
Press **New chat** between scenarios.

<details><summary><b>✅ Successful return</b></summary>

Type `Return AJ101, asha@example.com`, then click **Confirm return of AJ101**.
</details>

<details><summary><b>🚫 Engraved item</b></summary>

Type `Return AJ103, meena@example.com`. The return should be refused.
</details>

<details><summary><b>🔒 Privacy check</b></summary>

Type `What is in order AJ104?`. The agent should ask for the email: `john@example.com`.
</details>

<details><summary><b>🛠️ Damaged item</b></summary>

Type `My ring arrived broken. AJ101, asha@example.com`. A ticket should be raised.
</details>

<details><summary><b>📦 All test orders</b></summary>

| Order | Email | Item | State |
|---|---|---|---|
| AJ101 | asha@example.com | Gold ring | Delivered 3 days ago |
| AJ102 | ravi@example.com | Silver chain | Delivered 20 days ago |
| AJ103 | meena@example.com | Engraved pendant | Delivered 2 days ago |
| AJ104 | john@example.com | Diamond earrings | Shipped |
</details>

## 🧠 How it works
```mermaid
flowchart LR
    A[Customer message] --> B[Gemini model]
    B -->|tool call| C[get_order]
    B -->|tool call| D[request_return]
    B -->|tool call| E[raise_ticket]
    C --> B
    E --> B
    D --> F{Rules pass?}
    F -->|No| B
    F -->|Yes| G[Confirm button]
    G --> H[Return started]
    B --> I[Reply]
```

## 🧪 Testing
The **Colab prototype** passed **12 of 12** test cases in its latest run. These results are for the prototype, not this web app, which uses a Confirm button instead.

<details><summary><b>🐞 Problems found and fixed in the prototype</b></summary>

| Problem | Fix |
|---|---|
| Started a return without confirmation | Added a confirmation check in code |
| Raised unnecessary tickets | Made the prompt rules clearer |
| Said a return was processed when it was refused | Blocked false success replies in code |
| Confirmation check rejected a valid "yes" | Loosened the wording check |
</details>

## 🚀 Setup
<details><summary><b>Run it yourself</b></summary>

1. `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` with `GEMINI_API_KEY = "your-key"` (never commit it)
3. `streamlit run app.py`
</details>

## ⚠️ Limitations
- Order ID plus email is demo-level verification only.
- Data resets with each new session.
- Small test set, and AI replies can vary between runs.
- Free API limits may cause temporary errors.
