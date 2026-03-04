from googlesearch import search
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import os

# ================== ENV ==================
env_vars = dotenv_values(".env")

Username = env_vars.get("Username", "User")
AssistantName = env_vars.get("AssistantName", "Jarvis")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

# ================== SYSTEM PROMPT ==================
SystemPrompt = f"""
Hello, I am {Username}.
You are a very accurate and advanced AI chatbot named {AssistantName} with access to real-time internet information.

• Provide answers professionally.
• Use proper grammar, punctuation, and formatting.
• Answer ONLY using the provided data when available.
• Give SHORT and DIRECT answers.
• No explanations unless asked.
• No disclaimers or knowledge cutoff statements.
• Answer in 1–2 sentences maximum.
• Be confident and professional.
"""

# ================== CHAT LOG ==================
CHATLOG_PATH = r"Data\ChatLog.json"

if not os.path.exists("Data"):
    os.mkdir("Data")

if not os.path.exists(CHATLOG_PATH):
    with open(CHATLOG_PATH, "w") as f:
        dump([], f)

# ================== GOOGLE SEARCH ==================
def GoogleSearch(query):
    results = list(search(query, advanced=True, num_results=5))
    answer = f"Search results for '{query}':\n[start]\n"

    for r in results:
        answer += f"Title: {r.title}\nDescription: {r.description}\n\n"

    answer += "[end]"
    return answer

# ================== ANSWER CLEANER ==================
def AnswerModifier(answer):
    lines = answer.split("\n")
    lines = [line for line in lines if line.strip()]
    return "\n".join(lines)

# ================== REAL-TIME INFO ==================
def Information():
    now = datetime.datetime.now()
    return (
        "Real-time system information:\n"
        f"Day: {now.strftime('%A')}\n"
        f"Date: {now.strftime('%d')}\n"
        f"Month: {now.strftime('%B')}\n"
        f"Year: {now.strftime('%Y')}\n"
        f"Time: {now.strftime('%H:%M:%S')}\n"
    )

# ================== CORE ENGINE ==================
def RealtimeSearchEngine(prompt):
    # Load chat history
    with open(CHATLOG_PATH, "r") as f:
        messages = load(f)

    # Append user message
    messages.append({"role": "user", "content": prompt})

    # Build conversation
    conversation = [
        {"role": "system", "content": SystemPrompt},
        {"role": "system", "content": GoogleSearch(prompt)},
        {"role": "system", "content": Information()},
    ] + messages

    # Call Groq
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=conversation,
        temperature=0.7,
        max_tokens=2048,
        top_p=1,
        stream=True,
    )

    answer = ""

    for chunk in completion:
        if chunk.choices and chunk.choices[0].delta.content:
            answer += chunk.choices[0].delta.content

    answer = answer.strip()

    # Save assistant reply
    messages.append({"role": "assistant", "content": answer})

    with open(CHATLOG_PATH, "w") as f:
        dump(messages, f, indent=4)

    return AnswerModifier(answer)

# ================== MAIN LOOP ==================
if __name__ == "__main__":
    while True:
        prompt = input("Enter your query: ")
        if prompt.lower() in ["exit", "quit"]:
            break

        response = RealtimeSearchEngine(prompt)
        print(f"\n{AssistantName}: {response}\n")
