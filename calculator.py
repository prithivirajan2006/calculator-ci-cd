from typing import Literal

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Simple Calculator API", version="1.0.0")


# --- Core Calculator Functions (kept compatible with test_calculator.py) ---

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        return "Error: Cannot divide by zero"
    return a / b


OPERATIONS = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide,
}


class CalculationRequest(BaseModel):
    operation: Literal["add", "subtract", "multiply", "divide"]
    a: float
    b: float


# --- Interactive Web UI ---

CALCULATOR_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Simple Calculator • FastAPI</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #e0e7ff 0%, #f1f5f9 55%, #d1fae5 100%);
      padding: 20px;
      color: #0f172a;
    }
    .calculator {
      width: 100%;
      max-width: 350px;
      background: #ffffff;
      border-radius: 20px;
      box-shadow: 0 20px 50px rgba(15, 23, 42, 0.14);
      padding: 22px;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
    }
    .title { font-size: 1.05rem; font-weight: 700; margin: 0; }
    .badge {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      background: #dbeafe;
      color: #1d4ed8;
    }
    .display {
      background: #0f172a;
      color: #f8fafc;
      border-radius: 14px;
      padding: 16px;
      text-align: right;
      margin-bottom: 16px;
      min-height: 92px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow-wrap: anywhere;
    }
    .expression { font-size: 0.9rem; color: #94a3b8; min-height: 1.2em; }
    .value { font-size: 2rem; font-weight: 700; }
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
    button {
      border: none;
      border-radius: 12px;
      padding: 16px 0;
      font-size: 1.15rem;
      font-weight: 600;
      cursor: pointer;
      background: #e2e8f0;
      color: #0f172a;
      transition: transform 0.06s ease, background 0.15s ease;
    }
    button:hover { background: #cbd5e1; }
    button:active { transform: scale(0.96); }
    .op { background: #2563eb; color: #fff; }
    .op:hover { background: #1d4ed8; }
    .eq { background: #059669; color: #fff; grid-row: span 2; }
    .eq:hover { background: #047857; }
    .clear { background: #dc2626; color: #fff; }
    .clear:hover { background: #b91c1c; }
    .zero { grid-column: span 2; }
    .status { margin-top: 14px; font-size: 0.78rem; color: #64748b; text-align: center; }
    .status.error { color: #dc2626; font-weight: 600; }
    .docs-link { display: block; text-align: center; margin-top: 6px; font-size: 0.78rem; color: #2563eb; text-decoration: none; }
    .docs-link:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <main class="calculator">
    <div class="header">
      <h1 class="title">Simple Calculator</h1>
      <span class="badge">v1.0 • FastAPI</span>
    </div>

    <div class="display" aria-live="polite">
      <div class="expression" id="expression"></div>
      <div class="value" id="display">0</div>
    </div>

    <div class="grid">
      <button class="clear" onclick="clearAll()">C</button>
      <button onclick="backspace()">⌫</button>
      <button class="op" onclick="chooseOp('divide', '÷')">÷</button>
      <button class="op" onclick="chooseOp('multiply', '×')">×</button>

      <button onclick="appendDigit('7')">7</button>
      <button onclick="appendDigit('8')">8</button>
      <button onclick="appendDigit('9')">9</button>
      <button class="op" onclick="chooseOp('subtract', '−')">−</button>

      <button onclick="appendDigit('4')">4</button>
      <button onclick="appendDigit('5')">5</button>
      <button onclick="appendDigit('6')">6</button>
      <button class="op" onclick="chooseOp('add', '+')">+</button>

      <button onclick="appendDigit('1')">1</button>
      <button onclick="appendDigit('2')">2</button>
      <button onclick="appendDigit('3')">3</button>
      <button class="eq" onclick="compute()">=</button>

      <button class="zero" onclick="appendDigit('0')">0</button>
      <button onclick="appendDigit('.')">.</button>
    </div>

    <div class="status" id="status">Connected to FastAPI backend</div>
    <a class="docs-link" href="/docs" target="_blank">Open API Docs (/docs)</a>
  </main>

  <script>
    let current = "0";
    let firstNum = null;
    let operation = null;
    let opSymbol = "";
    let resetNext = false;

    const displayEl = document.getElementById("display");
    const exprEl = document.getElementById("expression");
    const statusEl = document.getElementById("status");

    function updateDisplay() {
      displayEl.textContent = current;
      exprEl.textContent = firstNum !== null && operation ? `${firstNum} ${opSymbol}` : "";
    }

    function setStatus(msg, isError = false) {
      statusEl.textContent = msg;
      statusEl.className = isError ? "status error" : "status";
    }

    function appendDigit(digit) {
      if (resetNext) {
        current = digit === "." ? "0." : digit;
        resetNext = false;
      } else if (digit === "." && current.includes(".")) {
        return;
      } else {
        current = current === "0" && digit !== "." ? digit : current + digit;
      }
      setStatus("Ready");
      updateDisplay();
    }

    function chooseOp(op, symbol) {
      firstNum = parseFloat(current);
      operation = op;
      opSymbol = symbol;
      resetNext = true;
      updateDisplay();
    }

    function clearAll() {
      current = "0";
      firstNum = null;
      operation = null;
      opSymbol = "";
      resetNext = false;
      setStatus("Cleared");
      updateDisplay();
    }

    function backspace() {
      if (resetNext) return;
      current = current.length > 1 ? current.slice(0, -1) : "0";
      updateDisplay();
    }

    async function compute() {
      if (firstNum === null || operation === null) return;
      const secondNum = parseFloat(current);

      try {
        const res = await fetch("/calculate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ operation, a: firstNum, b: secondNum }),
        });

        const data = await res.json();
        if (typeof data.result === "string") {
          setStatus(data.result, true);
          displayEl.textContent = "Error";
          firstNum = null;
          operation = null;
          opSymbol = "";
          resetNext = true;
          return;
        }

        exprEl.textContent = `${firstNum} ${opSymbol} ${secondNum} =`;
        current = String(Number.isInteger(data.result) ? data.result : parseFloat(data.result.toFixed(10)));
        firstNum = null;
        operation = null;
        opSymbol = "";
        resetNext = true;
        displayEl.textContent = current;
        setStatus("Calculated via POST /calculate");
      } catch (err) {
        setStatus("Backend unreachable", true);
      }
    }

    updateDisplay();
  </script>
</body>
</html>
"""


# --- FastAPI Routes ---

@app.get("/", response_class=HTMLResponse)
def serve_ui():
    return CALCULATOR_HTML


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/add")
def api_add(a: float, b: float):
    return {"operation": "add", "a": a, "b": b, "result": add(a, b)}


@app.get("/subtract")
def api_subtract(a: float, b: float):
    return {"operation": "subtract", "a": a, "b": b, "result": subtract(a, b)}


@app.get("/multiply")
def api_multiply(a: float, b: float):
    return {"operation": "multiply", "a": a, "b": b, "result": multiply(a, b)}


@app.get("/divide")
def api_divide(a: float, b: float):
    return {"operation": "divide", "a": a, "b": b, "result": divide(a, b)}


@app.post("/calculate")
def calculate(request: CalculationRequest):
    result = OPERATIONS[request.operation](request.a, request.b)
    return {
        "operation": request.operation,
        "a": request.a,
        "b": request.b,
        "result": result,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)
