# INITIAL.md - AI Assignment Roaster Product Definition

> A web app where students submit their GitHub assignment link and receive an instant AI-powered ROAST-style evaluation delivered directly to their email.

---

## PRODUCT

### Name
AI Assignment Roaster

### Description
Students paste their GitHub assignment repo URL and their email address. The system fetches the code, runs it through an AI model to generate a humorous yet insightful "roast" of their code quality, style, and logic — then sends that roast straight to their inbox.

### Target User
Students (college CS students, bootcamp learners, self-taught developers)

### Type
- [x] SaaS (Software as a Service)

---

## TECH STACK

### Backend
- [x] FastAPI + Python 3.11+

### Frontend
- [x] React + Vite + TypeScript

### Database
- [x] PostgreSQL + SQLAlchemy

### Authentication
- [x] Email/Password + Google OAuth

### UI Framework
- [x] Tailwind CSS + shadcn/ui

### Payments
- [ ] None (free tool)

---

## MODULES

### Module 1: Authentication (Required)

**Description:** User authentication and authorization

**Models:**
- User: id, email, hashed_password, full_name, is_active, is_verified, oauth_provider, created_at
- RefreshToken: id, user_id, token, expires_at, revoked

**API Endpoints:**
- POST /auth/register - Create new account
- POST /auth/login - Login with email/password
- POST /auth/refresh - Refresh access token
- POST /auth/logout - Revoke refresh token
- GET /auth/me - Get current user profile
- PUT /auth/me - Update profile
- GET /auth/google - Initiate Google OAuth flow
- GET /auth/google/callback - Handle Google OAuth callback

**Frontend Pages:**
- /login - Login page
- /register - Registration page
- /forgot-password - Forgot password page
- /profile - User profile page (protected)

---

### Module 2: Submissions

**Description:** Students submit their GitHub assignment URL and email to receive a roast

**Models:**
- Submission: id, user_id (nullable), github_url, submitter_email, status (pending/processing/completed/failed), created_at, completed_at
- UploadedFile: id, submission_id, filename, file_path, file_size, created_at

**API Endpoints:**
- POST /submissions - Create new submission (GitHub URL + email)
- GET /submissions - List submissions (authenticated users see own, admins see all)
- GET /submissions/{id} - Get submission details
- DELETE /submissions/{id} - Delete a submission
- POST /submissions/{id}/upload - Upload code file as alternative to GitHub link

**Frontend Pages:**
- / (home) - Landing page with submission form
- /submissions - List of user's past submissions (protected)
- /submissions/{id} - Submission detail with roast result

---

### Module 3: Roast Engine

**Description:** Fetches code from GitHub and uses AI to generate a roast-style code evaluation

**Models:**
- Roast: id, submission_id, content (the roast text), model_used, tokens_used, generated_at

**API Endpoints:**
- POST /roast/generate/{submission_id} - Trigger roast generation (internal/admin)
- GET /roast/{submission_id} - Get roast result for a submission

**Services:**
- GitHubService: fetch repo contents via GitHub API
- RoastGeneratorService: call Claude AI to generate roast
- Background task triggered on submission creation

---

### Module 4: Email Delivery

**Description:** Sends the AI-generated roast to the student's email

**Models:**
- EmailLog: id, submission_id, recipient_email, status (sent/failed), sent_at, error_message

**API Endpoints:**
- POST /email/resend/{submission_id} - Resend roast email (admin only)

**Services:**
- EmailService: send roast via Resend
- Templates: roast_delivery.html, welcome.html, password_reset.html

---

### Module 5: Dashboard

**Description:** Overview of submissions, roast history, and analytics

**Frontend Pages:**
- /dashboard - Main dashboard with recent submissions and stats
- /settings - User settings and preferences

---

### Module 6: Admin Panel

**Description:** Admin-only management interface

**API Endpoints:**
- GET /admin/users - List all users
- PUT /admin/users/{id} - Update user status
- GET /admin/stats - Platform statistics
- GET /admin/submissions - List all submissions with filters

**Frontend Pages:**
- /admin - Admin dashboard with platform-wide stats
- /admin/users - User management table
- /admin/submissions - All submissions view with filters

---

## MVP SCOPE

### Must Have (MVP)
- [x] Student submits GitHub repo URL + email (no account required)
- [x] AI reads the code and generates a roast
- [x] Roast is sent to student's email
- [x] Basic submission history on dashboard

### Nice to Have (Post-MVP)
- [ ] File upload as alternative to GitHub link
- [ ] Analytics dashboard with charts
- [ ] Admin panel
- [ ] Roast severity levels (mild / savage / destroy)
- [ ] Social sharing of roasts

---

## ACCEPTANCE CRITERIA

### Authentication
- [ ] User can register with email/password
- [ ] User can login with email/password
- [ ] Google OAuth login works
- [ ] JWT tokens work correctly with refresh
- [ ] Protected routes redirect to login

### Submissions
- [ ] Student can submit GitHub URL + email without an account
- [ ] Student can upload a code file as alternative
- [ ] Submission status updates in real time (pending → processing → completed)
- [ ] Rate limiting prevents spam (max 3 per email per hour)

### Roast Engine
- [ ] System fetches GitHub repo contents via GitHub API
- [ ] AI generates a roast-style evaluation of the code
- [ ] Roast is stored and linked to the submission

### Email Delivery
- [ ] Roast is delivered to student's email within 2 minutes
- [ ] Email contains well-formatted roast content
- [ ] Failed emails are logged and retryable

### Quality
- [ ] All API endpoints documented in OpenAPI
- [ ] Backend test coverage 80%+
- [ ] Frontend TypeScript strict mode passes
- [ ] Docker builds and runs successfully

---

## SPECIAL REQUIREMENTS

### Security
- [x] Rate limiting on submission endpoints (prevent spam)
- [x] Input validation on all endpoints
- [x] GitHub URL validation (must be valid github.com repo)
- [x] SQL injection prevention
- [x] XSS prevention
- [x] CSRF protection for OAuth

### Integrations
- [x] GitHub API (fetch repo contents)
- [x] Claude AI / Anthropic API (generate roast)
- [x] Resend (email delivery)
- [x] File upload (local storage or S3)

---

## AGENTS

> These 6 agents will build your product in parallel:

| Agent | Role | Works On |
|-------|------|----------|
| DATABASE-AGENT | Creates all models and migrations | All database models |
| BACKEND-AGENT | Builds API endpoints and services | All modules' backends |
| FRONTEND-AGENT | Creates UI pages and components | All modules' frontends |
| DEVOPS-AGENT | Sets up Docker, CI/CD, environments | Infrastructure |
| TEST-AGENT | Writes unit and integration tests | All code |
| REVIEW-AGENT | Security and code quality audit | All code |

---

# READY?

```bash
/generate-prp INITIAL.md
```

Then:

```bash
/execute-prp PRPs/ai-assignment-roaster-prp.md
```
