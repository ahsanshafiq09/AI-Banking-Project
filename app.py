AI
git --version
git config --global user.name "Ahsan Shafiq"
git config --global user.email "ahsanshafiq.86@gmail.com"

Install: pip install streamlit pandas plotly openai
Run:     streamlit run FinAssist_Chatbot_On_Top.py
git init
git add 
git add .
git commit -m 
git push
Save changes
git branch -M main	Set branch name
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="AI", page_icon="", layout="wide")

BALANCE = 8450
EXPENSE_BREAKDOWN = pd.DataFrame({
    "Category": [""],
    "Amount": [],
})

WELCOME = "Hello! I'm AI. Ask me about your  balance, income, spending, or banking services."

st.markdown("""
<style>
.stApp { background: #f0f5fb; color: #132846; }
.block-container { max-width: 1160px; padding-top: 2rem; padding-bottom: 3rem; }
[data-testid="stHeader"] {background: #f0f5fb;}
[data-testid="stSidebar"] {background: #e3ecf8;}
div[data-testid="stVerticalBlockBorderWrapper"] {background: #ffffff; border-radius: 18px; border-color: #dbe5f1;}
div[data-testid="stMetric"] {background: #ffffff; border: 1px solid #dbe5f1; border-radius: 16px; padding: 18px;}
div[data-testid="stMetricLabel"], div[data-testid="stMetricValue"] {color: #15376d;}
div[data-testid="stChatMessage"] {background: #eef4fb; border-radius: 12px; padding: 10px;}
div[data-testid="stChatMessageContent"] {color: #132846;}
h1,h2,h3 {color: #15376d;}
.stButton>button, .stFormSubmitButton>button {border-radius: 10px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

def money(amount):
    return f"£{amount:,.2f}"

def demo_reply(question):
    """Provide deterministic answers using only the demonstration dataset."""
    q = question.lower()
    if any(word in q for word in ("pin", "password", "otp", "fraud", )):
        return ("Never share your PIN, password, or one-time code. For suspected fraud, "
                "contact your bank using its official app or verified phone number. "
                "FinAssist cannot access, freeze, or change a real bank account.")
    if any(word in q for word in ("transfer", "send money", "pay bill", "withdraw", "deposit")):
        return ("This is a demonstration only. I cannot initiate payments, transfer "
                "money or change account balances. Use your bank's official channels.")
    if any(word in q for word in ("balance", "available", "how much money")):
        return f"Your available demo balance is **{money(BALANCE)}**."
    if any(word in q for word in ("cash flow", "surplus", "save", "saving")):
        return (f"Your demo monthly income is {money(INCOME)} and spending is "
                f"{money(EXPENSES)}, leaving a surplus of **{money(INCOME - EXPENSES)}**.")
    if any(word in q for word in ("expense", "spend", "cost", "budget", "housing", "food")):
        details = "\n".join(f"- {row.Category}: {money(row.Amount)} "
                            f"({row.Amount / EXPENSES:.0%})"
                            for row in EXPENSE_BREAKDOWN.itertuples())
        return f"Your demo monthly expenses total **{money(EXPENSES)}**.\n\n{details}"
    if any(word in q for word in ("income", "salary", "earn")):
        return f"Your demo monthly income is **{money(INCOME)}**."
    if any(word in q for word in ("sort code", "account number", "iban", "routing")):
        return "This prototype has no real account identifiers. Check your official banking app for your verified account details."
    if any(word in q for word in ("hello", "hi ", "hey", "help")) or q.strip() == "hi":
        return WELCOME
    return ("I can help with your demo balance, income, expense breakdown, and cash flow. "
            "For broader AI-generated banking explanations, enable the optional OpenAI mode.")

def ai_reply(history):
    """Use the OpenAI Responses API when the developer configures an API key."""
    from openai import OpenAI
    client = OpenAI(timeout=30.0, max_retries=1)
    model = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    facts = (
        f"Sample account balance: {money(BALANCE)}. Monthly income: {money(INCOME)}. "
        f"Monthly expenses: {money(EXPENSES)}. Categories: "
        + ", ".join(f"{r.Category}: {money(r.Amount)}" for r in EXPENSE_BREAKDOWN.itertuples())
    )
    instructions = (
        "You are FinAssist, an educational banking demo assistant. You have no real bank "
        "access and cannot initiate actions, including payments. Use only the sample facts "
        "for account-specific answers. Never ask for passwords, PINs, account numbers, or "
        "one-time codes. Do not give personalized investment, legal or credit recommendations. "
        "Refer users to verified bank channels for account-specific support. Be concise. "
        + facts
    )
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=[{"role": m["role"], "content": m["content"]} for m in history[-12:]],
        store=False,
        max_output_tokens=800,
    )
    return response.output_text or "I couldn't produce a reply. Please try a different question."

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME}]

with st.sidebar:
    st.title("🏦 FinAssist")
    st.caption("Educational banking prototype")
    api_ready = bool(os.getenv("OPENAI_API_KEY"))
    use_ai = st.toggle("OpenAI-powered replies", value=False, disabled=not api_ready)
    if not api_ready:
        st.info("Demo mode works without an API key.")
    else:
        st.caption("AI mode sends recent chat messages to the OpenAI API and may incur API charges.")
    st.caption("Do not enter real banking or personal information.")
    if st.button("Clear conversation", width="stretch"):
        st.session_state.messages = [{"role": "assistant", "content": WELCOME}]
        st.rerun()

st.title("FinAssist AI Banking")
st.caption("Your banking assistant and demo financial overview in one place.")

# CHATBOT FIRST: the chat panel and its input are above the dashboard.
with st.container(border=True):
    st.subheader("🤖 AI Banking Assistant")
    st.caption("OpenAI mode" if use_ai else "Demo mode · sample account")
    prompts = ["Show my balance", "Show my expenses", "Show my cash flow"]
    columns = st.columns(3)
    clicked = None
    for column, prompt in zip(columns, prompts):
        if column.button(prompt, width="stretch", key=prompt):
            clicked = prompt

    # Render chat inside the panel, not as a sticky input at the bottom of the page.
    chat_area = st.container(height=320)
    with st.form("chat_form", clear_on_submit=True):
        question = st.text_input("Your message", placeholder="Ask me a banking question…",
                                 max_chars=1200, label_visibility="collapsed")
        submitted = st.form_submit_button("Send message", type="primary", width="stretch")

    prompt = clicked or (question.strip() if submitted else "")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        if use_ai:
            with st.spinner("FinAssist is thinking…"):
                try:
                    answer = ai_reply(st.session_state.messages)
                except Exception:
                    answer = "The AI service is unavailable. Demo response:\n\n" + demo_reply(prompt)
        else:
            answer = demo_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": answer})

    with chat_area:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

st.divider()

# DASHBOARD SECOND
st.subheader("Account dashboard")
st.markdown(f"""
<div style="background:linear-gradient(115deg,#123d87,#2564be);color:white;
padding:24px;border-radius:18px;margin-bottom:16px">
<div style="font-size:15px;color:#dbeafe">Available balance · demo current account</div>
<div style="font-size:40px;font-weight:700;margin-top:6px">{money(BALANCE)}</div>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
col1.metric("Monthly income", money(INCOME))
col2.metric("Monthly expenses", money(EXPENSES))
col3.metric("Monthly surplus", money(INCOME - EXPENSES))

left, right = st.columns([1.2, 1])
with left:
    with st.container(border=True):
        st.subheader("Cash flow")
        cash_chart = px.bar(
            CASH_FLOW, x="Month", y=["Income", "Expenses"], barmode="group",
            color_discrete_map={"Income": "#176bc2", "Expenses": "#ed9660"},
            labels={"value": "Amount (£)", "variable": "", "Month": ""},
        )
        cash_chart.update_layout(height=340, margin=dict(l=8,r=8,t=30,b=8),
                                 legend=dict(orientation="h", y=1.12), template="plotly_white")
        cash_chart.update_yaxes(tickprefix="£", gridcolor="#e5eef8")
        st.plotly_chart(cash_chart, width="stretch")
with right:
    with st.container(border=True):
        st.subheader("Expense breakdown")
        pie = px.pie(EXPENSE_BREAKDOWN, names="Category", values="Amount", hole=0.50,
                     color_discrete_sequence=["#184c96","#367cca","#38a7ba","#ef9d55","#9faed0"])
        pie.update_traces(textposition="inside", textinfo="percent", hovertemplate="%{label}: £%{value:,.2f}")
        pie.update_layout(height=340, margin=dict(l=8,r=8,t=15,b=8), template="plotly_white")
        st.plotly_chart(pie, width="stretch")

st.caption("Demonstration only. All financial data are fictional; no live bank integration.")
