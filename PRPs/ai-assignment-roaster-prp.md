# PRP: AI Assignment Roaster

> Implementation blueprint for parallel agent execution

---

## METADATA

| Field | Value |
|-------|-------|
| **Product** | AI Assignment Roaster |
| **Type** | SaaS (Software as a Service) |
| **Version** | 1.0 |
| **Created** | 2026-06-20 |
| **Complexity** | Medium |

---

## PRODUCT OVERVIEW

**Description:** A web app where students submit their GitHub assignment link and receive an instant AI-powered ROAST-style evaluation delivered directly to their email. The AI reads the code, generates a humorous yet insightful critique, and emails it to the student within 2 minutes.

**Value Proposition:** Instant, entertaining, and actionable AI code feedback — no sign-up required. Students get a real assessment of their code quality wrapped in humor, making learning more engaging.

**MVP Scope:**
- [ ] Student submits GitHub repo URL + email (no account required)
- [ ] AI reads the code and generates a roast via Claude API
- [ ] Roast is sent to student's email within 2 minutes
- [ ] Basic submission history visible on dashboard (authenticated users)

---

## TECH STACK

| Layer | Technology | Skill Reference |
|-------|------------|-----------------|
| Backend | FastAPI + Python 3.11+ | skills/BACKEND.md |
| Frontend | React + Vite + TypeScript | skills/FRONTEND.md |
| Database | PostgreSQL + SQLAlchemy | skills/DATABASE.md |
| Auth | JWT + bcrypt + Google OAuth | skills/BACKEND.md |
| UI | Tailwind CSS + shadcn/ui | skills/FRONTEND.md |
| AI | Claude API (Anthropic) | — |
| Email | Resend | — |
| GitHub | GitHub REST API | — |
| Testing | pytest + React Testing Library | skills/TESTING.md |
| Deployment | Docker + GitHub Actions | skills/DEPLOYMENT.md |

---

## DATABASE MODELS

### User
```
id, email, hashed_password, full_name, is_active, is_verified,
oauth_provider (nullable), created_at
```

### RefreshToken
```
id, user_id (FK → User), token (unique), expires_at, revoked, created_at
```

### Submission
```
id, user_id (FK → User, nullable), github_url, submitter_email,
status (pending|processing|completed|failed), created_at, completed_at
```

### UploadedFile
```
id, submission_id (FK → Submission), filename, file_path, file_size, created_at
```

### Roast
```
id, submission_id (FK → Submission, unique), content (TEXT),
model_used, tokens_used, generated_at
```

### EmailLog
```
id, submission_id (FK → Submission), recipient_email,
status (sent|failed), sent_at, error_message (nullable)
```

**Relationships:**
- User → Submission (one-to-many, optional)
- Submission → Roast (one-to-one)
- Submission → UploadedFile (one-to-many)
- Submission → EmailLog (one-to-many)
- User → RefreshToken (one-to-many)

---

## MODULES

### Module 1: Authentication
**Agents:** DATABASE-AGENT + BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | /api/v1/auth/register | No | Create new account |
| POST | /api/v1/auth/login | No | Login, get JWT tokens |
| POST | /api/v1/auth/refresh | No | Refresh access token |
| POST | /api/v1/auth/logout | Yes | Revoke refresh token |
| GET | /api/v1/auth/me | Yes | Get current user profile |
| PUT | /api/v1/auth/me | Yes | Update profile |
| GET | /api/v1/auth/google | No | Initiate Google OAuth |
| GET | /api/v1/auth/google/callback | No | Handle OAuth callback |

**Frontend Pages:**
| Route | Page | Key Components |
|-------|------|----------------|
| /login | LoginPage | LoginForm, GoogleOAuthButton |
| /register | RegisterPage | RegisterForm, GoogleOAuthButton |
| /forgot-password | ForgotPasswordPage | ForgotPasswordForm |
| /profile | ProfilePage (protected) | ProfileForm, AvatarUpload |

**Files:**
```
backend/app/routers/auth.py
backend/app/services/auth_service.py
backend/app/auth/jwt.py
backend/app/auth/google_oauth.py
backend/app/schemas/auth.py
frontend/src/pages/LoginPage.tsx
frontend/src/pages/RegisterPage.tsx
frontend/src/pages/ForgotPasswordPage.tsx
frontend/src/pages/ProfilePage.tsx
frontend/src/context/AuthContext.tsx
frontend/src/hooks/useAuth.ts
```

---

### Module 2: Submissions
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | /api/v1/submissions | No | Submit GitHub URL + email |
| GET | /api/v1/submissions | Yes | List own submissions |
| GET | /api/v1/submissions/{id} | No | Get submission + roast |
| DELETE | /api/v1/submissions/{id} | Yes | Delete own submission |
| POST | /api/v1/submissions/{id}/upload | No | Upload code file |

**Validation Rules:**
- `github_url` must match `^https://github\.com/[\w-]+/[\w.-]+$`
- `submitter_email` must be valid email format
- Rate limit: 3 submissions per email per hour (use Redis or DB counter)

**Frontend Pages:**
| Route | Page | Key Components |
|-------|------|----------------|
| / | HomePage | SubmissionForm, StatusBadge, HeroSection |
| /submissions | SubmissionsPage (protected) | SubmissionList, SubmissionCard |
| /submissions/:id | SubmissionDetailPage | RoastDisplay, StatusTimeline |

**Files:**
```
backend/app/routers/submissions.py
backend/app/services/submission_service.py
backend/app/schemas/submission.py
frontend/src/pages/HomePage.tsx
frontend/src/pages/SubmissionsPage.tsx
frontend/src/pages/SubmissionDetailPage.tsx
frontend/src/components/SubmissionForm.tsx
frontend/src/components/SubmissionCard.tsx
frontend/src/components/RoastDisplay.tsx
```

---

### Module 3: Roast Engine
**Agents:** BACKEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | /api/v1/roast/{submission_id} | No | Get roast for submission |
| POST | /api/v1/roast/generate/{submission_id} | Admin | Manually trigger generation |

**Roast Generation Flow:**
1. Submission created → background task triggered
2. `GitHubService.fetch_repo()` — fetch up to 10 files, max 500KB
3. `RoastGeneratorService.generate()` — call Claude API with code + prompt
4. Store `Roast` record with content, model, tokens
5. Trigger email delivery

**Claude Prompt Structure:**
```
System: You are a savage but brilliant code reviewer who roasts student code 
with humor. Be specific, mention actual code issues, but end with one 
genuine piece of advice.

User: Roast this GitHub assignment: [repo_url]
Files:
[file contents...]

Roast it. Be funny but accurate.
```

**Files:**
```
backend/app/services/github_service.py
backend/app/services/roast_service.py
backend/app/routers/roast.py
backend/app/schemas/roast.py
backend/app/tasks/roast_task.py
```

---

### Module 4: Email Delivery
**Agents:** BACKEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | /api/v1/email/resend/{submission_id} | Admin | Resend roast email |

**Email Flow:**
1. Roast generated → `EmailService.send_roast()`
2. Render HTML template with roast content
3. Send via Resend API
4. Log result in `EmailLog` (status: sent | failed)
5. Retry up to 3 times with exponential backoff on failure

**Email Templates:**
- `roast_delivery.html` — main roast email with formatting
- `welcome.html` — sent on user registration
- `password_reset.html` — password reset link

**Files:**
```
backend/app/services/email_service.py
backend/app/routers/email.py
backend/app/templates/roast_delivery.html
backend/app/templates/welcome.html
backend/app/templates/password_reset.html
```

---

### Module 5: Dashboard
**Agents:** FRONTEND-AGENT + BACKEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | /api/v1/dashboard/stats | Yes | User's personal submission stats |

**Frontend Pages:**
| Route | Page | Key Components |
|-------|------|----------------|
| /dashboard | DashboardPage (protected) | StatsCards, RecentSubmissions, ActivityChart |
| /settings | SettingsPage (protected) | ProfileSettings, NotificationSettings |

**Files:**
```
backend/app/routers/dashboard.py
frontend/src/pages/DashboardPage.tsx
frontend/src/pages/SettingsPage.tsx
frontend/src/components/StatsCard.tsx
frontend/src/components/RecentSubmissions.tsx
```

---

### Module 6: Admin Panel
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | /api/v1/admin/users | Admin | List all users with pagination |
| PUT | /api/v1/admin/users/{id} | Admin | Update user status/role |
| GET | /api/v1/admin/stats | Admin | Platform-wide statistics |
| GET | /api/v1/admin/submissions | Admin | All submissions with filters |

**Frontend Pages:**
| Route | Page | Key Components |
|-------|------|----------------|
| /admin | AdminDashboardPage | PlatformStats, SubmissionsChart |
| /admin/users | AdminUsersPage | UsersTable, UserStatusBadge |
| /admin/submissions | AdminSubmissionsPage | SubmissionsTable, StatusFilter |

**Files:**
```
backend/app/routers/admin.py
backend/app/services/admin_service.py
frontend/src/pages/admin/AdminDashboardPage.tsx
frontend/src/pages/admin/AdminUsersPage.tsx
frontend/src/pages/admin/AdminSubmissionsPage.tsx
```

---

## PHASE EXECUTION PLAN

### Phase 1: Foundation (4 agents in parallel)

**DATABASE-AGENT:**
- Create all 6 models (User, RefreshToken, Submission, UploadedFile, Roast, EmailLog)
- Set up Alembic migrations
- Write `database.py` with session management
- Skill: `skills/DATABASE.md`

**BACKEND-AGENT:**
- Scaffold FastAPI app: `main.py`, `config.py`, `dependencies.py`
- Set up CORS, middleware, health check endpoint
- Create project folder structure
- Skill: `skills/BACKEND.md`

**FRONTEND-AGENT:**
- Vite + React + TypeScript + Tailwind + shadcn/ui setup
- Create base layout, routing (React Router), theme config
- Set up Axios client with interceptors for JWT
- Skill: `skills/FRONTEND.md`

**DEVOPS-AGENT:**
- `Dockerfile` for backend + frontend
- `docker-compose.yml` (backend, frontend, postgres)
- `.env.example` with all required variables
- `GitHub Actions` CI pipeline
- Skill: `skills/DEPLOYMENT.md`

**Validation Gate 1:**
```bash
pip install -r backend/requirements.txt
alembic upgrade head
npm install --prefix frontend
docker-compose config
```

---

### Phase 2: Core Modules (backend + frontend in parallel)

**BACKEND-AGENT handles (sequential within agent):**
1. Auth module: JWT, bcrypt, Google OAuth, all auth endpoints
2. Submissions module: CRUD endpoints, GitHub URL validation, rate limiting
3. Roast Engine: `GitHubService`, `RoastGeneratorService` (Claude API), background tasks
4. Email Delivery: `EmailService` (Resend), HTML templates, retry logic
5. Dashboard stats endpoint
6. Admin endpoints with role-based access control

**FRONTEND-AGENT handles (sequential within agent):**
1. AuthContext + useAuth hook + protected route wrapper
2. HomePage with SubmissionForm (the core UX)
3. Login, Register, ForgotPassword pages
4. SubmissionsPage + SubmissionDetailPage with RoastDisplay
5. DashboardPage with stats
6. Admin pages (AdminDashboard, AdminUsers, AdminSubmissions)

**Validation Gate 2:**
```bash
ruff check backend/
mypy backend/app --ignore-missing-imports
npm run lint --prefix frontend
npm run type-check --prefix frontend
```

---

### Phase 3: Quality (3 agents in parallel)

**TEST-AGENT:**
- pytest: Auth endpoints, submission creation, roast generation, email logging
- Mock: GitHub API, Claude API, Resend API
- React Testing Library: SubmissionForm, RoastDisplay, LoginForm
- Target: 80%+ backend coverage
- Skill: `skills/TESTING.md`

**REVIEW-AGENT:**
- Security audit: rate limiting, input validation, JWT handling, OAuth state
- Performance: query optimization (check N+1), index on submission.status
- Code quality: error handling completeness, logging coverage

**DEVOPS-AGENT:**
- Finalize `docker-compose.yml` with healthchecks
- Add `alembic upgrade head` to container startup
- Verify all env vars are documented in `.env.example`

**Validation Gate 3:**
```bash
pytest backend/tests -v --cov=app --cov-fail-under=80
npm test --prefix frontend -- --watchAll=false
```

---

### Final Validation:
```bash
docker-compose up -d
curl http://localhost:8000/health
curl http://localhost:5173
docker-compose down
```

---

## VALIDATION GATES

| Gate | Commands | Pass Criteria |
|------|----------|---------------|
| 1 — Foundation | `alembic upgrade head` + `npm install` + `docker-compose config` | No errors |
| 2 — Modules | `ruff check backend/` + `npm run type-check` | Zero lint/type errors |
| 3 — Quality | `pytest --cov --cov-fail-under=80` + `npm test` | All tests pass, 80%+ coverage |
| Final | `docker-compose up -d` + health check | App reachable on ports 8000 + 5173 |

---

## CRITICAL IMPLEMENTATION NOTES

### GitHub Code Fetching
- Use GitHub REST API: `GET /repos/{owner}/{repo}/git/trees/{branch}?recursive=1`
- Filter to code files only: `.py`, `.js`, `.ts`, `.java`, `.cpp`, `.c`, `.go`, `.rs`
- Limit: 10 files max, 500KB total content
- Always require `GITHUB_TOKEN` env var (avoids 60 req/hr rate limit)

### Claude AI Roast Generation
- Model: `claude-sonnet-4-6` (fast + capable)
- Max output tokens: 1000 (enough for a punchy roast)
- Store `model_used` and `tokens_used` for cost tracking
- Handle `anthropic.APIError` gracefully — set submission status to `failed`

### Rate Limiting on Submissions
- Track by `submitter_email` + 1-hour window using DB query
- Return HTTP 429 with `Retry-After` header when limit exceeded
- Limit: 3 submissions per email per hour

### Anonymous Submissions
- `user_id` is nullable on `Submission` model
- Authenticated users can see their own submissions in `/submissions`
- Anonymous users can check status via `/submissions/{id}` with the UUID

---

## ENVIRONMENT VARIABLES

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
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback

# AI
ANTHROPIC_API_KEY=your-anthropic-api-key

# Email
RESEND_API_KEY=your-resend-api-key
FROM_EMAIL=roaster@yourdomain.com

# GitHub API
GITHUB_TOKEN=your-github-personal-access-token

# Frontend
VITE_API_URL=http://localhost:8000
```

---

## FILE TREE (Expected Output)

```
ai-assignment-roaster/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── submission.py
│   │   │   ├── roast.py
│   │   │   ├── email_log.py
│   │   │   └── uploaded_file.py
│   │   ├── schemas/
│   │   │   ├── auth.py
│   │   │   ├── submission.py
│   │   │   └── roast.py
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── submissions.py
│   │   │   ├── roast.py
│   │   │   ├── email.py
│   │   │   ├── dashboard.py
│   │   │   └── admin.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── submission_service.py
│   │   │   ├── github_service.py
│   │   │   ├── roast_service.py
│   │   │   ├── email_service.py
│   │   │   └── admin_service.py
│   │   ├── auth/
│   │   │   ├── jwt.py
│   │   │   └── google_oauth.py
│   │   ├── tasks/
│   │   │   └── roast_task.py
│   │   └── templates/
│   │       ├── roast_delivery.html
│   │       ├── welcome.html
│   │       └── password_reset.html
│   ├── alembic/
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_submissions.py
│   │   ├── test_roast.py
│   │   └── test_email.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SubmissionForm.tsx
│   │   │   ├── SubmissionCard.tsx
│   │   │   ├── RoastDisplay.tsx
│   │   │   ├── StatsCard.tsx
│   │   │   └── ProtectedRoute.tsx
│   │   ├── pages/
│   │   │   ├── HomePage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── ForgotPasswordPage.tsx
│   │   │   ├── ProfilePage.tsx
│   │   │   ├── SubmissionsPage.tsx
│   │   │   ├── SubmissionDetailPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── SettingsPage.tsx
│   │   │   └── admin/
│   │   │       ├── AdminDashboardPage.tsx
│   │   │       ├── AdminUsersPage.tsx
│   │   │       └── AdminSubmissionsPage.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   └── useSubmissions.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── context/
│   │   │   └── AuthContext.tsx
│   │   └── types/
│   │       └── index.ts
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── .github/
    └── workflows/
        └── ci.yml
```

---

## AGENT DISPATCH SUMMARY

```yaml
Phase 1 (Parallel — all 4 start simultaneously):
  DATABASE-AGENT: 6 models + alembic migrations
  BACKEND-AGENT:  FastAPI scaffold + config + health check
  FRONTEND-AGENT: Vite + Tailwind + shadcn/ui + routing
  DEVOPS-AGENT:   Docker + docker-compose + CI + .env.example

Phase 2 (Parallel — backend and frontend simultaneously):
  BACKEND-AGENT:  Auth → Submissions → Roast → Email → Dashboard → Admin
  FRONTEND-AGENT: AuthContext → HomePage → Auth Pages → Submission Pages → Dashboard → Admin

Phase 3 (Parallel — all 3 start after Phase 2):
  TEST-AGENT:    pytest (80%+ coverage) + RTL component tests
  REVIEW-AGENT:  Security + performance audit
  DEVOPS-AGENT:  Docker healthchecks + startup scripts finalization
```

---

## NEXT STEP

Execute with parallel agents:

```bash
/execute-prp PRPs/ai-assignment-roaster-prp.md
```
