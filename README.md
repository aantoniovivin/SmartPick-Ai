# AI Smart Shop Assistant

A scalable no-typing shopping assistant for Tirunelveli shops. Users select a shop, choose a fixed budget, and receive automatic combo recommendations.

## Project Structure

```text
Project_v/
  backend/
    app.py
    requirements.txt
    .env.example
    data/
      shops.json
    services/
      ai.py
      recommendations.py
      shops.py
  frontend/
    package.json
    index.html
    src/
      App.jsx
      main.jsx
      styles.css
```

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
.\.venv\Scripts\python app.py
```

Optional Gemini setup:

```text
GEMINI_API_KEY=your_key_here
```

The backend runs at `http://127.0.0.1:5000`.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

## REST APIs

- `GET /api/shops` - Tirunelveli shops only
- `GET /api/shops/<shop_id>` - one Tirunelveli shop with resolved menu
- `POST /api/recommendations` - body: `{ "shopId": "nellai-bakes", "budget": 100 }`

Budgets supported by the UI: `50`, `100`, `500`.
