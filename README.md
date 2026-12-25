# 🧠 Quizly Backend

**Quizly** is a Django REST Framework (DRF) backend that automatically generates interactive 10-question multiple-choice quizzes from YouTube videos. Simply submit a YouTube link, and the backend extracts the audio, transcribes the speech using **OpenAI Whisper**, and generates structured quiz questions using **Google Gemini**.

---

## ✨ Features

- 🔐 **Cookie-Based JWT Authentication:** Secure registration, login, logout (with token blacklisting), and token refresh using `HttpOnly` cookies (`djangorestframework-simplejwt`).
- 🎬 **Smart YouTube URL Parsing:** Automatically normalizes standard browser links (`watch?v=...`), share links (`youtu.be/...`), and Shorts URLs.
- 🎙️ **Automated Speech-to-Text:** Downloads audio streams via `yt-dlp` + `FFmpeg` and transcribes them locally with `Whisper`.
- 🤖 **AI Quiz Generation:** Uses `Gemini` (`gemini-3.5-flash-lite`) to generate 10 multiple-choice questions (4 options, 1 correct answer) in clean JSON format.
- 🛡️ **Owner-Based Permissions:** Users can view, update, and delete only their own quizzes.
- 🧪 **Automated Test Suite & Postman Collection:** Full unit/integration test coverage (with mocked external services) plus an exported Postman collection & environment.

---

## 🛠️ Tech Stack

- **Backend:** Python 3.12+, Django 6.1, Django REST Framework
- **Authentication:** `djangorestframework-simplejwt` (`HttpOnly` cookies + token blacklist)
- **Audio & AI Pipeline:** `yt-dlp`, `FFmpeg`, `Deno` (JS runtime for YouTube extraction), `openai-whisper`, `google-genai`
- **Database:** SQLite (default for local development)

---

## 📋 Prerequisites

Before setting up the project, make sure the following system tools are installed and available in your system `PATH`:

1. **Python 3.12+**
2. **FFmpeg** (required for audio extraction and Whisper processing)
   - *Windows:* `winget install --id Gyan.FFmpeg -e --source winget`
   - *macOS:* `brew install ffmpeg`
   - *Linux (Ubuntu/Debian):* `sudo apt update && sudo apt install ffmpeg`
3. **Deno** (required by `yt-dlp` to solve YouTube JS challenges)
   - *Windows:* `winget install --id DenoLand.Deno -e --source winget`
   - *macOS / Linux:* `curl -fsSL https://deno.land | sh`

*(Restart your terminal after installing `FFmpeg` and `Deno` so the updated `PATH` variables are loaded.)*

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/XbatzoX/Quizly.git
cd Quizly
```

### 2. Create and Activate a Virtual Environment
- **Windows:**
  ```bash
  python -m venv venv
  .\venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
Create a `.env` file in the root directory (next to `manage.py`) by copying `.env.example`:
```bash
cp .env.example .env
```
Open `.env` and fill in your values:
```env
SECRET_KEY=your-random-django-secret-key
DEBUG=True
GEMINI_API_KEY=your-google-gemini-api-key
```
> ⚠️ **Important:** `SECRET_KEY` and `GEMINI_API_KEY` are required for the application to start and generate quizzes.

### 5. Run Database Migrations
```bash
python manage.py migrate
```

### 6. (Optional) Create an Admin Superuser
To inspect users, quizzes, and questions in the Django Admin panel (`/admin/`):
```bash
python manage.py createsuperuser
```

### 7. Start the Development Server
```bash
python manage.py runserver
```
The API will be available at `http://127.0.0`.

---

## 🧪 Running Automated Tests

All endpoints, permissions, status codes, and URL normalizations are covered by automated DRF tests (external downloads and AI calls are mocked for fast execution):

```bash
python manage.py test
```

---

## 📮 Testing with Postman

Ready-to-use Postman files are included in the `/Postman` directory:
1. Open **Postman** and import both the **Collection** and the **Environment** from the `Postman/` folder.
2. Select the imported environment (`QuizlyEnv`) in the top-right corner of Postman.
3. Run `POST Register` followed by `POST Login` to automatically store the `HttpOnly` authentication cookies for all protected requests.

---

## 📡 API Endpoints Overview

### Authentication (`user_auth_app`)

| Method | Endpoint | Permission | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/register/` | `AllowAny` | Register a new user account |
| `POST` | `/api/login/` | `AllowAny` | Log in and receive `HttpOnly` JWT cookies |
| `POST` | `/api/logout/` | `IsAuthenticated` | Blacklist refresh token and clear cookies |
| `POST` | `/api/token/refresh/` | `AllowAny` | Refresh `access_token` using `refresh_token` cookie |

### Quizzes (`quiz_app`)

| Method | Endpoint | Permission | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/quizzes/` | `IsAuthenticated` | List all quizzes of the logged-in user |
| `POST` | `/api/quizzes/` | `IsAuthenticated` | Generate a new quiz from a YouTube URL |
| `GET` | `/api/quizzes/{id}/` | `IsAuthenticated` + Owner | Retrieve details of a specific quiz |
| `PATCH` | `/api/quizzes/{id}/` | `IsAuthenticated` + Owner | Partially update quiz title or description |
| `DELETE` | `/api/quizzes/{id}/` | `IsAuthenticated` + Owner | Delete a specific quiz |

---

## 📁 Project Structure

```text
Quizly/
├── core/                  # Django project settings & root URL configuration
├── user_auth_app/         # JWT cookie authentication, registration & tests
├── quiz_app/              # Quiz models, AI/audio services, API views & tests
│   ├── api/               # Serializers, views, permissions & URL routes
│   ├── services/          # YouTube download, Whisper transcription & Gemini generation
│   └── tests/             # Automated API & permission tests
├── Postman/               # Exported Postman collection & environment
├── .env.example           # Template for required environment variables
├── requirements.txt       # Python dependencies
└── manage.py
```
