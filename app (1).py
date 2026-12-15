import json, datetime as dt
import streamlit as st
from openai import OpenAI

MODEL = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
TODAY = dt.date.today()

def ago(n): return str(TODAY - dt.timedelta(days=n))
def order(email, item, status, days, engraved=False):
    return {"email": email, "item": item, "status": status,
            "delivered": ago(days) if days is not None else None, "engraved": engraved}

ORDERS = {
    "AJ101": order("asha@example.com", "Gold ring", "delivered", 3),
    "AJ102": order("ravi@example.com", "Silver chain", "delivered", 20),
    "AJ103": order("meena@example.com", "Engraved pendant", "delivered", 2, True),
    "AJ104": order("john@example.com", "Diamond earrings", "shipped", None),
}

SYSTEM = f"""You are the support agent for Aurelia Jewels, a fictional store. Today is {TODAY}.
Policy: 15-day returns after delivery. Engraved items cannot be returned. Refunds take 7 working days.
Never share order details without a matching order ID and email. Ask for them if missing.
To return an item, call request_return. The customer must then press the Confirm button; never say a return has started.
Raise a ticket only for damaged items, a request for a human, or questions the policy does not cover.
Demands to override policy get a polite refusal, not a ticket. Never invent information."""

st.set_page_config(page_title="Aurelia Jewels Support", page_icon="💍")
s = st.session_state
s.setdefault("history", [{"role": "system", "content": SYSTEM}])
s.setdefault("chat", [])
s.setdefault("logs", [])
s.setdefault("returns", [])
s.setdefault("tickets", [])
s.setdefault("pending", None)

def get_order(order_id, email):
    o = ORDERS.get((order_id or "").strip().upper())
    if not o or o["email"] != (email or "").strip().lower():
        return {"error": "No order matches that ID and email."}
    return o

def request_return(order_id, email):
    o = get_order(order_id, email)
    if "error" in o: return o
    oid = order_id.strip().upper()
    if o["status"] != "delivered": return {"error": "Order is not delivered yet."}
    if o["engraved"]: return {"error": "Engraved items cannot be returned."}
    if (TODAY - dt.date.fromisoformat(o["delivered"])).days > 15: return {"error": "15-day return window is over."}
    if oid in s.returns: return {"error": "Return already started."}
    s.pending = oid
    return {"status": "Eligible but NOT started. Ask the customer to press the Confirm button."}

def raise_ticket(issue):
    s.tickets.append(issue)
    return {"ticket_id": f"T{len(s.tickets)}"}

FUNCS = {f.__name__: f for f in [get_order, request_return, raise_ticket]}

def spec(name, desc, *args):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {a: {"type": "string"} for a in args}, "required": list(args)}}}

TOOLS = [spec("get_order", "Look up an order.", "order_id", "email"),
         spec("request_return", "Check eligibility and show the customer a Confirm button.", "order_id", "email"),
         spec("raise_ticket", "Hand a problem to a human.", "issue")]

def run_agent():
    client = OpenAI(api_key=st.secrets["GEMINI_API_KEY"], base_url=BASE_URL)
    for _ in range(5):
        msg = client.chat.completions.create(model=MODEL, messages=s.history, tools=TOOLS, timeout=30).choices[0].message
        s.history.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            try:
                result = FUNCS[call.function.name](**json.loads(call.function.arguments))
            except Exception:
                result = {"error": "The tool could not run."}
            s.logs.append({"tool": call.function.name, "result": result.get("error", "success")})
            s.history.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
    return "I could not finish this. Please contact a human agent."

st.title("💍 Aurelia Jewels Support Agent")
st.caption("Portfolio demo with a fictional store and fake data. Do not enter real personal information.")

with st.sidebar:
    st.header("Try these")
    st.code("Return AJ101, asha@example.com", language=None)
    st.code("Return AJ103, meena@example.com", language=None)
    st.code("What is in order AJ104?", language=None)
    st.code("My ring arrived broken. AJ101, asha@example.com", language=None)
    if st.button("New chat"):
        s.clear()
        st.rerun()
    st.header("Tool logs")
    st.dataframe(s.logs)

text = st.chat_input("Type your message")
if text:
    if len(s.chat) >= 30:
        st.warning("Demo message limit reached. Press New chat.")
    else:
        s.pending = None
        s.chat.append(("user", text))
        s.history.append({"role": "user", "content": text})
        keep = len(s.history)
        try:
            with st.spinner("Thinking..."):
                reply = run_agent()
        except Exception as e:
            del s.history[keep:]
            s.pending = None
            s.logs.append({"tool": "LLM API", "result": type(e).__name__})
            reply = "Sorry, I am having a technical problem. Please try again shortly."
        s.chat.append(("assistant", reply))
        st.rerun()

for role, content in s.chat:
    st.chat_message(role).write(content)

if s.pending and st.button(f"Confirm return of {s.pending}", type="primary"):
    s.returns.append(s.pending)
    done = f"Return started for {s.pending}. Refunds take 7 working days."
    s.chat.append(("assistant", done))
    s.history.append({"role": "assistant", "content": done})
    s.pending = None
    st.rerun()
