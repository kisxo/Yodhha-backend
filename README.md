##  Run Backend (FastAPI)

###  1) Setup Virtual Environment

#### **Windows (PowerShell)**

```powershell
cd yodha-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### **Linux / macOS**

```bash
cd yodha-backend
python3 -m venv .venv
source .venv/bin/activate
```

---

###  2) Install Dependencies

```bash
pip install -r requirements.txt
```

---

###  3) Run FastAPI Server

```bash
uvicorn app.main:app --reload
```

Backend will be available at:

```
http://localhost:8000
```

---

#  Alternative(easy) Setup  (Using `uv`)

###  1) Create Virtual Environment

```bash
cd yodha-backend
uv venv
```

###  2) Activate Environment

#### Linux / macOS

```bash
source .venv/bin/activate
```

#### Windows (PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

---

###  3) Install Dependencies

```bash
uv sync
```

---

###  4) Run Backend

```bash
uvicorn app.main:app --reload
```

---

 **Tip:** Make sure your `.env` is configured before running the backend (e.g. `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`).
