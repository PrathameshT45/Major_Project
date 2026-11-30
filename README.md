# CropSense AI — KrishiTrust‑AI

> **AI‑powered agricultural decision support for Indian farmers**

CropSense AI (also branded **KrishiTrust‑AI**) is an open‑source platform that delivers real‑time, ML‑driven agricultural guidance in four Indian languages. It helps small‑holder farmers make confident decisions about crop selection, disease identification, irrigation scheduling, fertilizer application, and yield forecasting.

---

## 1. Project Overview
- **Purpose** – Bridge the gap between modern agricultural science and rural Indian farmers by providing multilingual, on‑device recommendations.
- **Core Modules** – FastAPI backend, React + Vite frontend, six pre‑trained ML models, rule‑based multilingual NLP assistant, live weather integration.
- **Supported Languages** – English, Hindi, Kannada, Marathi (full UI translation and NLP keyword detection).

---

## 2. Technology Stack
### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| React | ^19.2.8 | UI components |
| TypeScript | ~6.0.2 | Type safety |
| Vite | ^8.2.2 | Dev server & bundler |
| Tailwind CSS | ^4.3.3 | Styling |
| Recharts | ^3.10.1 | Charts |
| Lucide React | ^1.33.0 | Icons |
| concurrently | ^10.0.6 | Run backend & frontend together |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11.9 | Runtime |
| FastAPI | >=0.115.0 | API framework |
| Uvicorn | >=0.34.0 | ASGI server |
| Pydantic | >=2.10.0 | Validation |
| httpx | >=0.27.0 | Async HTTP client (Open‑Meteo) |

### Machine‑Learning Libraries
| Library | Version | Purpose |
|---------|---------|---------|
| XGBoost | 3.4.1 | Crop recommendation |
| LightGBM | 4.6.0 | Fertilizer & irrigation |
| scikit‑learn | 1.6.1 | Pre‑processing |
| PyTorch | 2.6.0 | Disease & soil image models |
| torchvision | 0.21.0 | EfficientNet loading |
| joblib | >=1.4.0 | Model artifact loading |

---

## 3. Project Structure
```
CropSense_AI/
├── Cropsense_ai_backend/          # FastAPI backend
│   ├── app/
│   │   ├── main.py                # Application entry point
│   │   ├── routes/                 # API routers
│   │   ├── services/               # Business logic & model wrappers
│   │   └── ml/                     # Pre‑trained model artifacts (read‑only)
│   ├── scripts/                  # Helper scripts (model check, startup test)
│   ├── requirements.txt
│   └── .env (create manually)
│
├── Cropsense_ai_frontend/         # React + Vite UI
│   ├── src/
│   │   ├── components/           # UI components (assistant, navbar, etc.)
│   │   ├── contexts/             # Language context (localStorage persistence)
│   │   ├── i18n/                 # Translation dictionaries (en, hi, kn, mr)
│   │   ├── lib/api/              # Typed API client modules
│   │   └── pages/                # Route pages (Dashboard, Disease, …)
│   ├── tests/                    # Frontend unit tests (node --test)
│   ├── package.json
│   └── vite.config.ts
│
├── IMPLEMENTATION_AUDIT.md
├── PROJECT_PROGRESS.md
├── DEVELOPMENT_CHECKLIST.md
└── README.md                     # **This file**
```
---

## 4. Installation & Setup
### Prerequisites
| Requirement | Version |
|------------|---------|
| Python | 3.11.x |
| Node.js | >=20.x |
| npm | >=10.x |
| PowerShell | 5.1+ (Windows) |

### Backend
```powershell
cd D:\CropSense_AI\Cropsense_ai_backend
# Create virtual environment (once)
python -m venv .venv
# Activate
.\.venv\Scripts\Activate.ps1
# Install dependencies
pip install -r requirements.txt
# Create .env (see section 5) and start the server
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```
Backend URL: `http://127.0.0.1:8001`

### Frontend
```powershell
cd D:\CropSense_AI\Cropsense_ai_frontend
npm install
npm run dev   # Vite dev server at http://127.0.0.1:5173
```

### Run Both Together
```powershell
cd D:\CropSense_AI\Cropsense_ai_frontend
npm run dev:full   # launches backend and frontend concurrently
```
---

## 5. Environment Variables
Create a file named `.env` inside `Cropsense_ai_backend/`:
```env
# Optional: Google Gemini API for richer NLP responses
# GOOGLE_AI_API_KEY=your_key_here

# Optional: custom CORS origins (comma‑separated)
# CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```
> **Security:** `.env` is listed in `.gitignore`. Never commit it.
---

## 6. Multilingual Support
| Language | Code | Script | Translation file |
|----------|------|--------|------------------|
| English  | en   | Latin   | `src/i18n/en.ts` |
| Hindi    | hi   | Devanagari | `src/i18n/hi.ts` |
| Kannada  | kn   | Kannada | `src/i18n/kn.ts` |
| Marathi  | mr   | Devanagari | `src/i18n/mr.ts` |

The UI stores the selected language in React state and persists it to `localStorage` (`cropsense_language`). All UI strings are covered (299 keys per language).
---

## 7. NLP Chatbot Architecture
- **Rule‑based intent detection** (keywords per intent & language).
- **Optional Gemini enhancement** – if `GOOGLE_AI_API_KEY` is set, queries are forwarded to Gemini 1.5 Flash; otherwise curated templates are used.
- **Privacy‑first** – no external calls without an explicit API key.

### Request / Response Example
```http
POST /api/nlp/query
Content-Type: application/json

{ "message": "ಯಾವ ಬೆಳೆ ಹಾಕಲಿ?", "language": "kn" }
```
```json
{ "success": true, "response": "ಬೆಳೆ ಶಿಫಾರಸು ಪಡೆಯಲು …", "intent": "crop_recommendation", "language": "kn", "source": "template" }
```
---

## 8. Live Weather Integration
- **Provider:** Open‑Meteo (free, no key).
- **Features:** current weather, 7‑day forecast, geocoding, agronomic insights (rain, heat, wind alerts).
- **Caching:** TTLs minimise external calls.
---

## 9. Machine‑Learning Model Inventory
| Model file | Size | Algorithm | Purpose |
|------------|------|-----------|---------|
| `crop_xgboost_model.joblib` | 79.6 MB | XGBoost | Crop recommendation |
| `plant_disease_efficientnet_b0.pth` | 16.5 MB | EfficientNet‑B0 (PyTorch) | Disease detection |
| `fertilizer_xgboost.json` | 2.5 MB | XGBoost | Fertilizer recommendation |
| `krishitrust_lightgbm_11_features.joblab` | 4.3 MB | LightGBM | Irrigation scheduling |
| `efficientnet_b2_soil_best.pth` | 93.2 MB | EfficientNet‑B2 (PyTorch) | Soil classification |
| `cropsense_yield_tuned_deployment.joblab` | 17.2 MB | Ensemble | Yield prediction |
> **Do not modify, retrain, or rename these artifacts.**
---

## 10. API Endpoints (Swagger at `/docs`)
### Core endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/model-status` | ML model load status |
| POST | `/api/crop/recommend` | Crop recommendation |
| POST | `/api/disease/detect` | Disease detection (image upload) |
| POST | `/api/fertilizer/recommend` | Fertilizer recommendation |
| POST | `/api/soil/classify` | Soil classification (image upload) |
| POST | `/api/irrigation/predict` | Irrigation recommendation |
| POST | `/api/yield/predict` | Yield prediction |
| GET | `/api/live-weather/*` | Weather data (geocode, current, forecast, insights) |
| POST | `/api/nlp/query` | Multilingual NLP query |
### History endpoints (SQLite‑backed)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/history/disease` | List disease prediction history |
| DELETE | `/api/history/disease` | Clear disease history |
| GET | `/api/history/irrigation` | List irrigation history |
| DELETE | `/api/history/irrigation` | Clear irrigation history |
| GET | `/api/history/crop-recommendation` | List crop‑recommendation history |
| DELETE | `/api/history/crop-recommendation` | Clear crop history |
| GET | `/api/history/chat` | List chat messages |
| POST | `/api/history/chat` | Append a chat message |
| DELETE | `/api/history/chat` | Clear chat history |
> **Note:** The history endpoints are registered but are **non‑functional** until the SQLite persistence layer is added (pending task).
---

## 11. Testing
### Frontend
```powershell
cd D:\CropSense_AI\Cropsense_ai_frontend
# Type checking (0 errors expected)
npx tsc --noEmit
# Unit tests (64 passed)
npm test
# Production build verification
npm run build
```
### Backend (existing unit tests)
```powershell
cd D:\CropSense_AI\Cropsense_ai_backend
.\.venv\Scripts\Activate.ps1
# Verify model loading
python scripts\check_models.py
# Run startup test suite
python scripts\test_unified_startup.py
```
> **Note:** A formal pytest suite for the backend (including history, pagination, and authentication‑agnostic filters) has **not yet been added**.
---

## 12. Current Project Status
### ✅ Completed
- All six ML models integrated and verified.
- FastAPI backend with full feature routes.
- React + Vite frontend (TypeScript, Tailwind, Recharts).
- Full UI translation (English, Hindi, Kannada, Marathi).
- Dynamic translation of crop, disease, and fertilizer names.
- Live weather integration (Open‑Meteo) with caching and agronomic insights.
- Multilingual NLP assistant (rule‑based intent detection, optional Gemini).
- Backend health, model‑status, and core prediction endpoints.
- Frontend unit tests (64 / 64) and production build succeed.
- Documentation of model inventory and architecture.

### ⚠️ Partially Completed
- **Dashboard cards** (crop health, irrigation, recommendation) show static placeholders; not yet bound to persisted history.
- **Hindi NLP response templates** – intent detection works, but Hindi replies still fall back to English.
- **Voice input** – UI button present but only a mock 3‑second timer; Web Speech API not wired.

### ❌ Not Completed
- **Backend data persistence** – no SQLite database; all endpoints are currently stateless.
- **History API implementation** – endpoints exist but are non‑functional without a database.
- **Formal pytest test suite** for backend endpoints (including pagination, filtering, authentication‑agnostic checks).
- **Full offline fallback for history** – localStorage caching only for UI, not synced.
---

## 13. Future Improvements (Roadmap)
1. **Add SQLite persistence** (SQLAlchemy) for disease, irrigation, crop‑recommendation, and chat history.
2. **Activate history endpoints** once the database layer is in place.
3. **Write a comprehensive pytest suite** covering all backend routes, pagination, and auth‑agnostic filters.
4. **Complete Hindi NLP response templates** for all intent domains.
5. **Implement real voice input** using the Web Speech API for all supported languages.
6. **Connect dashboard cards** to real persisted history data.
7. **Expand multilingual keyword lists** and add synonym coverage.
8. **Improve error handling** for external weather failures and optional Gemini integration.
9. **Add backend authentication** (JWT/Session) – currently deferred to another team.
---

## 14. License
This project is released under the **MIT License**. See `LICENSE` for details.
#   M a j o r _ P r o j e c t  
 #   M a j o r _ P r o j e c t  
 #   M a j o r _ P r o j e c t  
 