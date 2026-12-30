"""A tiny chat that can count customers, using tool calling."""

import csv
import json
import urllib.request

INTERNET_TYPES = ["DSL", "Fiber optic", "No"]
PAYMENT_METHODS = ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"]


# THE TOOLS: ordinary Python functions. Your code does the counting.
def load_rows():
    with open("customers.csv", newline="") as file:
        return list(csv.DictReader(file))


def count_customers(internet_service, only_left):
    rows = [r for r in load_rows() if r["InternetService"] == internet_service]
    if str(only_left).lower() == "true":  # the model may send true or "true"
        rows = [r for r in rows if r["Churn"] == "Yes"]
    return len(rows)


def count_by_payment(method):
    return len([r for r in load_rows() if r["PaymentMethod"] == method])


# THE DESCRIPTIONS: this is all the model knows about your functions.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "count_customers",
            "description": "Count customers by internet type, either all of them or only those who left.",
            "parameters": {
                "type": "object",
                "properties": {
                    "internet_service": {"type": "string", "enum": INTERNET_TYPES},
                    "only_left": {"type": "boolean", "description": "true to count only customers who left"},
                },
                "required": ["internet_service", "only_left"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "count_by_payment",
            "description": "Count customers by how they pay.",
            "parameters": {
                "type": "object",
                "properties": {"method": {"type": "string", "enum": PAYMENT_METHODS}},
                "required": ["method"],
            },
        },
    },
]


def ask_model(messages, tools):
    body = {"model": "llama3.2", "messages": messages, "tools": tools, "stream": False, "options": {"temperature": 0}}
    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)["message"]


# THE ANSWER: the model chooses the tool, Python writes the sentence.
def run_tool(name, args):
    if name == "count_by_payment":
        method = args.get("method")
        if method not in PAYMENT_METHODS:  # validation
            return "I can't answer that."
        return f"There are {count_by_payment(method)} customers who pay by {method.lower()}."

    if name == "count_customers":
        service = args.get("internet_service")
        if service not in INTERNET_TYPES:  # validation
            return "I can't answer that."
        only_left = str(args.get("only_left")).lower() == "true"
        count = count_customers(service, only_left)
        group = "no internet" if service == "No" else f"{service} internet"
        if only_left:
            return f"{count} customers with {group} have left."
        return f"There are {count} customers with {group}."

    return "I can't answer that."


def answer(question):
    messages = [
        {"role": "system", "content": "You answer questions about our company customer file. Use a tool to count. If no tool can answer, say you cannot."},
        {"role": "user", "content": question},
    ]
    reply = ask_model(messages, TOOLS)

    if not reply.get("tool_calls"):
        return reply["content"]  # the model answered without using a tool

    call = reply["tool_calls"][0]["function"]
    return run_tool(call["name"], call["arguments"])


if __name__ == "__main__":
    print("Ask about customers. Type quit to stop.")
    while True:
        question = input("You: ")
        if question == "quit":
            break
        print("Bot:", answer(question))