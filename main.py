import os
from dotenv import load_dotenv
from fastapi import FastAPI
import google.generativeai as genai
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)


from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    dom: dict


@app.get("/")
def home():
    return {"message": "Backend is running successfully"}

@app.post("/chat")
def chat(req: ChatRequest):
    user_msg = req.message.lower()
    dom = req.dom

    buttons = dom.get("buttons", [])
    links = dom.get("links", [])
    headings = dom.get("headings", [])

    # RULE-BASED + DOM AWARE
    if "button" in user_msg or "click" in user_msg:
        reply = f"I found these buttons on the page: {', '.join(buttons)}"

    elif "link" in user_msg:
        reply = f"These links are available on this page: {', '.join(links)}"

    elif "navigate" in user_msg or "help" in user_msg:
        reply = (
        "I can help you navigate this page. "
        "Currently, this page contains the following section(s): "
        f"{', '.join(headings)}. "
        "You can type what you want to do next, for example: "
        "'What buttons are here?' or 'What can I click?'"
    )

    elif "page" in user_msg or "section" in user_msg:
        reply = f"This page contains the following section(s): {', '.join(headings)}"


    # LLM FALLBACK (still hybrid)
    else:
        reply = llm_fallback(user_msg)

    return {"reply": reply}

def llm_fallback(user_msg: str):
    try:
        model = genai.GenerativeModel("gemini-pro")

        response = model.generate_content(
            f"You are a helpful website navigation assistant. "
            f"User question: {user_msg}"
        )

        return response.text

    except Exception as e:
        return "Sorry, the AI assistant is currently unavailable."

