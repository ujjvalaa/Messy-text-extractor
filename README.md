# Customer Chat

Ask questions about a customer file in plain English. A language model running on your own laptop works out what you are asking, and Python does the counting.

```
You:  How many customers pay by mailed check?
Bot:  There are 1612 customers who pay by mailed check.
```

This is a learning project about **tool calling**: letting a model choose which function to run, instead of trusting it to know the answer.

## How it works

```mermaid
flowchart LR
    A[Your question] --> B[Model picks a tool]
    B --> C[Python checks the input]
    C --> D[Python counts rows]
    D --> E[Python writes the answer]
```

The model never reads the customer file and never writes the numbers. It only chooses a function and its inputs.

## What you can ask

| Kind of question | Example |
|---|---|
| Customers by internet type | How many DSL customers? |
| Customers who left, by internet type | How many fibre customers left? |
| Customers by payment method | How many pay by mailed check? |

## Getting started

You need:

- [Python 3](https://www.python.org/downloads/)
- [Ollama](https://ollama.com), running
- `customers.csv` in the project folder

No Python packages to install.

```bash
ollama pull llama3.2
```

**Web app:**

```bash
py app.py
```

Then open <http://localhost:8000>. Press `Ctrl+C` to stop.

**Terminal chat:**

```bash
py tool_chat.py
```

Type `quit` to stop.

On macOS or Linux, use `python3` instead of `py`.

## Project files

| File | What it does |
|---|---|
| `tool_chat.py` | The tools, their descriptions, and the chat logic |
| `app.py` | A small web page on top of `tool_chat.py` |
| `step2.py` | The simplest possible request to the model |
| `customers.csv` | The data being counted |

## Limitations

- The model can pick the **wrong tool or input**, so check answers that matter.
- When it uses no tool, the reply is the model's own text and may be **made up**.
- Each question stands alone. The chat does not remember earlier ones.
- It only counts. Averages, totals and single-customer lookups are not supported.

## What I learned

- A confident answer is not necessarily a correct one.
- Instructions in a prompt guide a model but do not guarantee anything.
- Facts that must be right are better produced and checked by code.

## Next steps

- [ ] A test script that scores a list of questions with known answers
- [ ] An average monthly bill tool
- [ ] Extract structured records from messy support notes
