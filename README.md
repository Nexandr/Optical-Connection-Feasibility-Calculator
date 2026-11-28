# Fiber Link Budget Calculator

A Streamlit web app for evaluating optical fiber link feasibility using Power Budget and Rise-Time Budget analysis. Enter link parameters, hit Calculate, and see whether your link passes or fails — along with a margin-vs-length plot.

---

## Project Structure

```
app.py                  — main Streamlit app (run this)
power_budget.py         — optical power margin calculation
rise_time.py            — rise-time budget calculation (NRZ / RZ)
validation_and_plots.py — input validation + margin-vs-length plot
test_power_budget.py    — unit tests for power_budget.py
test_link_budget.py     — end-to-end link budget test cases
test_cases.py           — parametrized integration tests
```

---

## Requirements

### Python

**Python 3.10 or higher** is required. The project was developed and tested on Python 3.15.2.

Download from: https://www.python.org/downloads/

---

### Python Packages

The only packages the code directly uses are listed below. Everything else in the venv is a dependency pulled in automatically.

| Package | Version used | Purpose |
|---|---|---|
| `streamlit` | 1.67.0 | Web UI framework |
| `matplotlib` | 3.11.2 | Margin-vs-length plot |
| `numpy` | 2.5.5 | Array math for plot generation |
| `pytest` | 9.2.0 | Running the test suite |

---

## Setup

### 1. Clone / download the project

Place all files in the same folder.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install streamlit matplotlib numpy pytest
```

---

## Running the App

```bash
.venv\Scripts\streamlit.exe run app.py
```

Streamlit will open the app in your browser automatically at `http://localhost:8501`.

---

## Running the Tests

```bash
pytest test_power_budget.py test_link_budget.py test_cases.py -v
```

Expected output: **21 passed**.

---

## How It Works

### Power Budget

Checks whether the transmitter has enough power to overcome all losses and still meet receiver sensitivity:

$$\text{Margin} = P_{tx} - P_{rx,\text{sens}} - L_{\text{total}}$$

where total loss = fiber attenuation + splice losses + connector losses + safety margin. Link passes if margin ≥ 0 dB.

### Rise-Time Budget

Checks whether the system is fast enough to support the target bit rate:

$$t_{\text{system}} = \sqrt{t_{tx}^2 + t_{\text{fiber}}^2 + t_{rx}^2}$$

Fiber rise time combines chromatic and modal dispersion (root-sum-square). The system rise time must not exceed:

- **NRZ:** $0.7 \times T_b$
- **RZ:** $0.35 \times T_b$

where $T_b = 1 / \text{bit rate}$.

---

## Demo Presets

The app includes three built-in presets accessible from buttons in the UI:

| Preset | Scenario |
|---|---|
| 1310 nm SMF | Clearly feasible — passes both budgets |
| Long-Haul SMF | Fails power budget (link too long) |
| 850 nm MMF | Fails rise-time budget (modal dispersion too high) |
