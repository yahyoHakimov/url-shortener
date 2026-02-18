# URL Shortener - Traditional

Simple URL shortening service with click analytics.

## Features

- ✅ Shorten long URLs
- ✅ Custom short codes (optional)
- ✅ Click tracking
- ✅ Statistics dashboard
- ✅ Modern UI

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Vanilla JS

## Quick Start

### With Docker (Recommended)
```bash
docker-compose up --build
```

Open: http://localhost:8000

### Manual Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start PostgreSQL
docker run --name shortener-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=shortener_db \
  -p 5432:5432 -d postgres

# 3. Create .env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/shortener_db
BASE_URL=http://localhost:8000

# 4. Run
uvicorn app.main:app --port 8000
```

## Usage

1. **Shorten URL**: Enter long URL, get short link
2. **Custom code**: Check "Use custom code" for branded links
3. **Share**: Click short link to redirect
4. **Analytics**: View click statistics

## API Endpoints

- `POST /shorten` - Create short URL
- `GET /urls` - List all URLs
- `GET /stats/{code}` - Get statistics
- `DELETE /urls/{code}` - Delete URL
- `GET /{code}` - Redirect to original URL

## Performance

**Redirect time:** ~25ms (includes database writes)