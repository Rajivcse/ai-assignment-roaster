# CLAUDE.md - AI Assignment Roaster Project Rules

> Project-specific rules for Claude Code. This file is read automatically.

---

## Project Overview

**Project Name:** AI Assignment Roaster
**Description:** Students submit their GitHub assignment link and receive an instant AI-powered ROAST-style evaluation delivered directly to their email.
**Tech Stack:**
- Backend: FastAPI + Python 3.11+
- Frontend: React + Vite + TypeScript
- Database: PostgreSQL + SQLAlchemy
- Auth: Email/Password + Google OAuth
- UI: Tailwind CSS + shadcn/ui

---

## Project Structure

```
ai-assignment-roaster/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── submission.py
│   │   │   ├── roast.py
│   │   │   ├── email_log.py
│   │   │   └── uploaded_file.py
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   │   ├── github_service.py
│   │   │   ├── roast_service.py
│   │   │   └── email_service.py
│   │   └── auth/
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── context/
│   │   └── types/
│   └── package.json
├── .claude/
│   └── commands/
├── skills/
├── agents/
└── PRPs/
```

---

## Code Standards

### Python (Backend)
```python
# ALWAYS use type hints
def get_submission(db: Session, submission_id: int) -> Submission:
    pass

# Async endpoints required
@router.post("/submissions")
async def create_submission(data: SubmissionCreate, db: Session = Depends(get_db)):
    pass
```

### TypeScript (Frontend)
```typescript
// ALWAYS define interfaces — NO any types
interface Submission {
  id: number;
  github_url: string;
  submitter_email: string;
  status: "pending" | "processing" | "completed" | "failed";
  created_at: string;
}

const fetchSubmission = async (id: number): Promise<Submission> => {
  // ...
};
```

---

## Forbidden Patterns

### Backend
- `print()` → use `logging` module
- Plain passwords → use bcrypt
- Hardcoded secrets → use env vars
- `SELECT *` → specify columns
- Raw AI error messages exposed to users
- Skipping GitHub URL validation

### Frontend
- `any` type in TypeScript
- `console.log` in production
- Missing error handling on async operations
- Inline styles → use Tailwind classes

---

## Module-Specific Rules

### Submissions Module
- GitHub URLs must match `github.com/{owner}/{repo}` pattern
- `user_id` is nullable — anonymous submissions are allowed
- Rate limit: max 3 submissions per email per hour
- Status flow: `pending` → `processing` → `completed` | `failed`

### Roast Engine Module
- Use Claude AI (Anthropic API) for roast generation
- Roast prompt must produce: humor + specific code critique + actionable feedback
- Max GitHub repo fetch: 10 files or 500KB total
- Always store `model_used` and `tokens_used` in the Roast model

### Email Delivery Module
- Use Resend for transactional email
- Roast must be delivered within 2 minutes of submission
- Log every send attempt in `EmailLog`
- Retry failed emails up to 3 times with exponential backoff

---

## API Conventions

- All endpoints prefixed with `/api/v1/`
- Use plural nouns: `/submissions`, `/roasts`
- HTTP status codes:
  - 200: Success
  - 201: Created
  - 400: Bad Request (invalid GitHub URL, etc.)
  - 401: Unauthorized
  - 404: Not Found
  - 409: Conflict
  - 429: Too Many Requests (rate limit hit)

---

## Authentication

### JWT Configuration
- Access token expires: 30 minutes
- Refresh token expires: 7 days
- Algorithm: HS256

### OAuth
- Google OAuth 2.0 enabled
- Always verify `state` parameter (CSRF protection)

---

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_assignment_roaster

# Auth
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret

# AI
ANTHROPIC_API_KEY=your-anthropic-api-key

# Email
RESEND_API_KEY=your-resend-api-key
FROM_EMAIL=roaster@yourdomain.com

# GitHub API
GITHUB_TOKEN=your-github-token

# Frontend
VITE_API_URL=http://localhost:8000
```

---

## Development Commands

```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev

# Docker
docker-compose up -d

# Tests
pytest backend/tests -v
cd frontend && npm test

# Linting
ruff check backend/ && pytest
npm run lint && npm run type-check
docker-compose build
```

---

## Commit Message Format

```
feat(submissions): add GitHub URL validation
fix(roast): handle empty repository edge case
refactor(email): switch to Resend provider
test(submissions): add rate limit tests
docs: update environment variable docs
```

---

## Skills Reference

| Task | Skill to Read |
|------|---------------|
| Database models | skills/DATABASE.md |
| API + Auth | skills/BACKEND.md |
| React + UI | skills/FRONTEND.md |
| Testing | skills/TESTING.md |
| Deployment | skills/DEPLOYMENT.md |

---

## Workflow

```
1. Edit INITIAL.md (done)
2. /generate-prp INITIAL.md
3. /execute-prp PRPs/ai-assignment-roaster-prp.md
```

---

## Agent Coordination

| Agent | Role |
|-------|------|
| DATABASE-AGENT | Models + migrations |
| BACKEND-AGENT | API + auth + services |
| FRONTEND-AGENT | UI + pages |
| DEVOPS-AGENT | Docker + CI/CD |
| TEST-AGENT | Unit + integration tests |
| REVIEW-AGENT | Security + code quality |

Read agent definitions in `/agents/` folder.
