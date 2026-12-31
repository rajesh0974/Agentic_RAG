# Frontend Specification: Login + Complete Web/Android UI
### Hallucination-Resistant Agentic RAG Chatbot (Batch B-4)
**Visual style reference:** SkyAgent template by Magic UI, https://agent-magicui.vercel.app/
**Use this file as:** the single source of truth for building the full frontend (paste it into Claude Code / Cursor / Lovable / v0, or follow it by hand).

> The product name is a placeholder: **VeriCampus**. Change it once in `lib/site-config.ts` and it updates everywhere.

---

## 0. Table of Contents

1. Project summary (what the UI must serve)
2. Style reference: what "SkyAgent look" means
3. Tech stack and setup commands
4. Design tokens (colors, type, radius, motion)
5. Magic UI components to install and where each is used
6. Folder structure
7. Route map and role access (RBAC)
8. Public landing page (SkyAgent sections adapted to this project)
9. **Authentication: Login and all auth pages (complete)**
10. App shell (sidebar, topbar, theme, language, notifications)
11. Student and Faculty screens: Chat, Voice, History, Calendar, Notifications, Profile
12. Class Coordinator module
13. Admin dashboard (all modules)
14. Shared components catalog
15. API contract the frontend expects (FastAPI)
16. i18n: English + Telugu
17. Android: PWA / responsive / push
18. States, accessibility, performance, security
19. Build order and acceptance checklist
20. Master prompt (paste into an AI coding tool)

---

## 1. Project Summary

A web application and an Android application (same backend) for a **hallucination-resistant agentic RAG chatbot** that answers college questions only from validated documents, with a citation on every claim, and abstains when evidence is missing.

**Users and logins (RBAC):** Admin, Student, Class Coordinator, Faculty (HOD = Faculty with `is_hod = true`).

**Features the UI must expose:**

| # | Feature | Main screen |
|---|---|---|
| 1 | Source-grounded chat with citations, grounding badge, abstention | `/chat` |
| 2 | Voice chat, English + Telugu, follow-up conversations | `/chat` (voice mode) |
| 3 | Smart source verification (doc name, page, section, date, open original PDF) | Citation cards |
| 4 | Chat history, memory, search previous conversations | `/history` |
| 5 | Academic calendar (exams, deadlines, workshops, seminars) | `/calendar` |
| 6 | Real-time push notifications (timetables, deadlines, circulars) | Bell + `/notifications` |
| 7 | Feedback and query analytics (ratings, incorrect-answer reports, missing docs) | Chat actions + `/admin/analytics` |
| 8 | Class Coordinator module (class notices, assignments, events) | `/coordinator/*` |
| 9 | Admin dashboard (users, documents, notices, queries, feedback, agent trace) | `/admin/*` |
| 10 | Login, JWT sessions, role-based redirect | `/login` |

---

## 2. Style Reference: What the "SkyAgent look" Means

Extracted from the live template (https://agent-magicui.vercel.app/). Reproduce **this structure and feel**, not its text:

- **Sticky glass navbar:** logo left; links *Home, How it Works, Features, Pricing* (anchor links to sections); right side has a **theme toggle** and a **"Try for free"** button. Dark `theme-color` (black), dark-first design.
- **Hero:** small pill badge ("Introducing custom automations") → big two-line headline ("Meet your AI Agent / Streamline your workflow") → one-paragraph subtitle → two buttons **[Try for Free]** (primary) and **[Log in]** (ghost) → "Trusted by fast-growing startups" logo row built with a **Marquee**.
- **Bento section** ("Empower Your Workflow with AI"): a grid of 4 feature cards, each with a live mini-demo: chat bubble with avatar, integrations beam, number ticker (1,234), weekday bar/chart, a time label. Followed by a single big **testimonial quote card**.
- **How it works ("Simple. Seamless. Smart."):** 4 numbered steps with a vertical progress line, each step has a title + one-line description.
- **Features ("Built for Secure Growth"):** two large cards (security, scalability).
- **Pricing:** Monthly / Yearly toggle with a "-20%" tag, 3 cards, middle one marked **Popular** with a highlighted border.
- **Testimonials wall:** vertical **marquee columns** of quote cards (avatar, name, role).
- **FAQ:** accordion (6 questions).
- **CTA banner:** full-width card with background image and glow: "Automate. Simplify. Thrive", button, small "cancel anytime" text.
- **Footer:** logo + tagline + three link columns (Company, Products, Resources).

**Adaptation rule for this project:** keep every section type, but change the content to the college-assistant story (see Section 8). Replace the "Pricing" section with **"Built for every role"** (Student / Faculty / Class Coordinator / Admin cards). Do **not** copy the template's fake testimonials or company names.

---

## 3. Tech Stack and Setup

| Concern | Choice |
|---|---|
| Framework | Next.js (App Router) + TypeScript |
| Styling | Tailwind CSS + shadcn/ui (same base as the Magic UI template) |
| Animated components | Magic UI (copy-paste components via the shadcn CLI) |
| Animation | `motion` (Framer Motion) |
| Theme | `next-themes` (dark default, light supported) |
| Forms | `react-hook-form` + `zod` + `@hookform/resolvers` |
| Server state | `@tanstack/react-query` |
| Client state | `zustand` (UI state only; never store tokens in it) |
| Charts | `recharts` (via shadcn chart wrapper) |
| Calendar | `@fullcalendar/react` (or `react-big-calendar`) |
| Toasts | `sonner` |
| Icons | `lucide-react` |
| i18n | `next-intl` (en, te) |
| JWT verify in middleware | `jose` |
| Push | Firebase Cloud Messaging (`firebase`) |
| PDF preview | `react-pdf` or open the signed URL in a new tab |
| Mobile | Installable PWA (or Flutter later, using the same tokens and API) |

```bash
# 1. create app
npx create-next-app@latest vericampus-web --typescript --tailwind --eslint --app --src-dir=false
cd vericampus-web

# 2. shadcn/ui
npx shadcn@latest init
npx shadcn@latest add button input label checkbox form card badge tabs dialog sheet \
  dropdown-menu avatar accordion separator skeleton table select textarea switch \
  tooltip popover command scroll-area sonner progress chart calendar

# 3. libraries
npm i motion next-themes react-hook-form zod @hookform/resolvers @tanstack/react-query \
  zustand recharts lucide-react next-intl jose firebase date-fns clsx \
  @fullcalendar/react @fullcalendar/daygrid @fullcalendar/timegrid @fullcalendar/interaction

# 4. Magic UI components (each is added into components/magicui/)
npx shadcn@latest add "https://magicui.design/r/marquee"
npx shadcn@latest add "https://magicui.design/r/bento-grid"
npx shadcn@latest add "https://magicui.design/r/border-beam"
npx shadcn@latest add "https://magicui.design/r/shimmer-button"
npx shadcn@latest add "https://magicui.design/r/shiny-button"
npx shadcn@latest add "https://magicui.design/r/animated-shiny-text"
npx shadcn@latest add "https://magicui.design/r/animated-gradient-text"
npx shadcn@latest add "https://magicui.design/r/blur-fade"
npx shadcn@latest add "https://magicui.design/r/number-ticker"
npx shadcn@latest add "https://magicui.design/r/animated-list"
npx shadcn@latest add "https://magicui.design/r/animated-beam"
npx shadcn@latest add "https://magicui.design/r/particles"
npx shadcn@latest add "https://magicui.design/r/ripple"
npx shadcn@latest add "https://magicui.design/r/dot-pattern"
npx shadcn@latest add "https://magicui.design/r/grid-pattern"
npx shadcn@latest add "https://magicui.design/r/typing-animation"
npx shadcn@latest add "https://magicui.design/r/meteors"
npx shadcn@latest add "https://magicui.design/r/animated-theme-toggler"
```

If any registry URL fails, open https://magicui.design/docs/components, copy that component manually into `components/magicui/`, and keep the same file name.

`.env.local`:

```bash
API_BASE_URL=http://localhost:8000          # FastAPI (server-side only, used by Next route handlers)
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
JWT_SECRET=change-me-same-as-fastapi        # server-side only (middleware verifies access token)
NEXT_PUBLIC_FIREBASE_API_KEY=
NEXT_PUBLIC_FIREBASE_PROJECT_ID=
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=
NEXT_PUBLIC_FIREBASE_APP_ID=
NEXT_PUBLIC_FIREBASE_VAPID_KEY=
```

---

## 4. Design Tokens

SkyAgent is **dark-first, near-black surfaces, hairline borders, soft glow, large rounded cards, generous spacing**. The exact hex values below are an approximation chosen to match that feel.

### 4.1 `app/globals.css` (add to what `shadcn init` generated)

```css
:root {
  --radius: 0.9rem;
  --background: 0 0% 100%;
  --foreground: 224 25% 8%;
  --card: 0 0% 100%;
  --card-foreground: 224 25% 8%;
  --popover: 0 0% 100%;
  --popover-foreground: 224 25% 8%;
  --primary: 212 100% 47%;            /* sky blue */
  --primary-foreground: 0 0% 100%;
  --secondary: 220 14% 96%;
  --secondary-foreground: 224 25% 12%;
  --muted: 220 14% 96%;
  --muted-foreground: 220 9% 40%;
  --accent: 220 14% 94%;
  --accent-foreground: 224 25% 12%;
  --destructive: 0 78% 55%;
  --border: 220 13% 90%;
  --input: 220 13% 90%;
  --ring: 212 100% 47%;
  --success: 152 60% 38%;
  --warning: 38 95% 50%;
  --chart-1: 212 100% 47%;
  --chart-2: 262 83% 62%;
  --chart-3: 152 60% 42%;
  --chart-4: 38 95% 55%;
  --chart-5: 340 80% 58%;
}

.dark {
  --background: 0 0% 3%;               /* near black */
  --foreground: 0 0% 96%;
  --card: 240 6% 6%;
  --card-foreground: 0 0% 96%;
  --popover: 240 6% 6%;
  --popover-foreground: 0 0% 96%;
  --primary: 212 100% 55%;
  --primary-foreground: 0 0% 100%;
  --secondary: 240 5% 12%;
  --secondary-foreground: 0 0% 96%;
  --muted: 240 5% 12%;
  --muted-foreground: 240 5% 65%;
  --accent: 240 5% 14%;
  --accent-foreground: 0 0% 96%;
  --destructive: 0 70% 52%;
  --border: 240 5% 16%;
  --input: 240 5% 16%;
  --ring: 212 100% 55%;
}

html { scroll-behavior: smooth; }
body { font-family: var(--font-sans), "Noto Sans Telugu", system-ui, sans-serif; }

/* Soft sky glow used behind hero and auth panels */
.sky-glow {
  background:
    radial-gradient(60% 50% at 50% 0%, hsl(var(--primary) / 0.22), transparent 70%),
    radial-gradient(40% 40% at 85% 10%, hsl(262 83% 62% / 0.12), transparent 70%);
}
```

### 4.2 Fonts (`app/layout.tsx`)

```tsx
import { Inter, Noto_Sans_Telugu } from "next/font/google";
const inter = Inter({ subsets: ["latin"], variable: "--font-sans" });
const telugu = Noto_Sans_Telugu({ subsets: ["telugu"], variable: "--font-telugu" });
// <body className={`${inter.variable} ${telugu.variable} antialiased`}>
```

### 4.3 Style rules

| Item | Rule |
|---|---|
| Cards | `rounded-2xl border bg-card`, hairline border, optional `BorderBeam` on hero cards |
| Buttons | Primary = filled sky; secondary = ghost with border; marketing CTAs use `ShimmerButton` |
| Headings | `font-semibold tracking-tight`; hero `text-5xl md:text-7xl` |
| Spacing | Sections `py-20 md:py-28`; max width `max-w-6xl` (landing), `max-w-screen-2xl` (app) |
| Backgrounds | `DotPattern` / `GridPattern` with a radial mask, plus `.sky-glow` |
| Motion | `BlurFade` on section entry (delay 0.1 to 0.4s); never animate more than 3 things at once; respect `prefers-reduced-motion` |
| Status colors | Verified = success green, Abstained = warning amber, Conflict/outdated = destructive red, Info = primary |

---

## 5. Magic UI Components and Where They Are Used

| Component | Used for |
|---|---|
| `Marquee` | "Documents we understand" row (PDF, DOCX, scanned notices, tables, images); testimonial/feedback wall |
| `BentoGrid` | Landing "Empower your workflow" and Admin overview cards |
| `BorderBeam` | Login card, hero chat preview, "Popular" role card |
| `ShimmerButton` | Primary CTAs ("Try for Free", "Sign in") |
| `AnimatedShinyText` / `AnimatedGradientText` | Hero pill badge, headline highlight |
| `BlurFade` | Section/entry animations everywhere |
| `NumberTicker` | Admin KPI numbers, landing stats |
| `AnimatedList` | Notification dropdown, live "agent steps" feed, landing demo |
| `AnimatedBeam` | Landing diagram: Planner → Retrieval → Validation → Generation → Grounding |
| `Particles` / `Ripple` | Login left panel background |
| `DotPattern` / `GridPattern` | Section backgrounds |
| `TypingAnimation` | Login demo answer, chat empty state |
| `Meteors` | CTA banner accent (optional) |
| `AnimatedThemeToggler` | Theme toggle in navbar and topbar |

---

## 6. Folder Structure

```
vericampus-web/
├─ app/
│  ├─ (marketing)/
│  │  ├─ layout.tsx                 # navbar + footer
│  │  └─ page.tsx                   # landing page (Section 8)
│  ├─ (auth)/
│  │  ├─ layout.tsx                 # split auth layout
│  │  ├─ login/page.tsx
│  │  ├─ forgot-password/page.tsx
│  │  ├─ reset-password/page.tsx
│  │  ├─ change-password/page.tsx   # forced on first login
│  │  └─ register/page.tsx          # student self-registration (optional)
│  ├─ (app)/
│  │  ├─ layout.tsx                 # app shell (sidebar + topbar)
│  │  ├─ chat/page.tsx
│  │  ├─ chat/[sessionId]/page.tsx
│  │  ├─ history/page.tsx
│  │  ├─ calendar/page.tsx
│  │  ├─ notifications/page.tsx
│  │  ├─ profile/page.tsx
│  │  ├─ faculty/page.tsx
│  │  ├─ coordinator/page.tsx
│  │  ├─ coordinator/notices/new/page.tsx
│  │  ├─ coordinator/notices/[id]/page.tsx
│  │  └─ admin/
│  │     ├─ page.tsx                # overview
│  │     ├─ users/page.tsx
│  │     ├─ documents/page.tsx
│  │     ├─ notices/page.tsx
│  │     ├─ queries/page.tsx        # logs + agent trace
│  │     ├─ feedback/page.tsx
│  │     ├─ analytics/page.tsx      # frequent questions, missing docs
│  │     ├─ evaluation/page.tsx
│  │     └─ settings/page.tsx
│  ├─ api/auth/{login,logout,refresh,me}/route.ts   # BFF: sets httpOnly cookies
│  ├─ layout.tsx
│  └─ globals.css
├─ components/
│  ├─ ui/                           # shadcn
│  ├─ magicui/                      # Magic UI
│  ├─ marketing/                    # Hero, Bento, HowItWorks, Roles, Faq, Cta, Footer
│  ├─ auth/                         # LoginForm, PasswordInput, AuthShowcase
│  ├─ chat/                         # MessageList, Message, CitationCard, GroundingBadge,
│  │                                # AbstainCard, Composer, VoiceButton, AgentTrace, FeedbackBar
│  ├─ calendar/  notifications/  admin/  coordinator/
│  └─ shell/                        # Sidebar, Topbar, RoleGuard, LanguageSwitch
├─ lib/
│  ├─ site-config.ts  roles.ts  api.ts  auth.ts  schemas.ts  utils.ts  fcm.ts
├─ messages/{en,te}.json
├─ middleware.ts                    # (named proxy.ts on the newest Next.js versions)
└─ public/{manifest.webmanifest, firebase-messaging-sw.js, icons/}
```

`lib/site-config.ts`

```ts
export const siteConfig = {
  name: "VeriCampus",
  tagline: "Answers from your college documents. Every claim cited.",
  description:
    "A hallucination-resistant AI assistant that answers only from verified college documents and says so when it does not know.",
  college: "Your College Name",
  supportEmail: "support@yourcollege.edu",
};
```

---

## 7. Route Map and Role Access (RBAC)

`lib/roles.ts`

```ts
export type Role = "admin" | "student" | "coordinator" | "faculty";

export const roleHome: Record<Role, string> = {
  admin: "/admin",
  coordinator: "/coordinator",
  faculty: "/faculty",
  student: "/chat",
};

// Path prefix -> allowed roles. Used by middleware AND the sidebar.
export const routeAccess: { prefix: string; roles: Role[] }[] = [
  { prefix: "/admin",        roles: ["admin"] },
  { prefix: "/coordinator",  roles: ["coordinator", "admin"] },
  { prefix: "/faculty",      roles: ["faculty", "admin"] },
  { prefix: "/chat",         roles: ["student", "faculty", "coordinator", "admin"] },
  { prefix: "/history",      roles: ["student", "faculty", "coordinator", "admin"] },
  { prefix: "/calendar",     roles: ["student", "faculty", "coordinator", "admin"] },
  { prefix: "/notifications",roles: ["student", "faculty", "coordinator", "admin"] },
  { prefix: "/profile",      roles: ["student", "faculty", "coordinator", "admin"] },
];
```

| Screen | Student | Faculty | Class Coordinator | Admin |
|---|:-:|:-:|:-:|:-:|
| Chat, Voice, History | ✅ | ✅ | ✅ | ✅ |
| Calendar (view) | ✅ | ✅ | ✅ | ✅ |
| Calendar (add/edit events) | ❌ | ✅ (dept, if HOD) | ✅ (own class) | ✅ |
| Notifications | ✅ | ✅ | ✅ | ✅ |
| Rate / report answer | ✅ | ✅ | ✅ | ✅ |
| Faculty page (dept documents, dept analytics) | ❌ | ✅ | ❌ | ✅ |
| Coordinator module (post notices, assignments) | ❌ | ❌ | ✅ | ✅ |
| Admin: users, documents, notices, queries, feedback, analytics, settings | ❌ | ❌ | ❌ | ✅ |
| See agent trace on an answer | ❌ | ❌ | ❌ | ✅ |

**Important:** the frontend hides what a role cannot use, but the **server (FastAPI) and retrieval-time filters are the real enforcement**. Never rely on the UI for security.

---

## 8. Public Landing Page (`/`)

Same section order as SkyAgent. Copy below is final and project-specific.

### 8.1 Navbar
Logo `VeriCampus` · links: **Home** (`#hero`), **How it Works** (`#bento`), **Features** (`#features`), **Roles** (`#roles`) · right: theme toggle, **[Log in]** (ghost, `/login`), **[Try for free]** (`ShimmerButton`, `/login`).
Behavior: sticky, `backdrop-blur`, border appears after 8px scroll; collapses to a `Sheet` menu on mobile.

### 8.2 Hero (`#hero`)
- Pill (AnimatedShinyText): **"New: Telugu + English voice answers"**
- H1: **"Ask your college. Get answers you can verify."**
- Sub: *"An AI assistant that answers only from your college's real documents, shows the exact page it used, and tells you honestly when it does not know."*
- Buttons: **[Try for Free]** → `/login` · **[Log in]** → `/login`
- Under hero: a **chat preview card** with `BorderBeam` showing a sample Q/A with a citation chip and a green "Verified 4/4 claims" badge (static demo, `TypingAnimation` for the answer).
- Row: "Understands every document format" + `Marquee` of chips: `PDF` `Word` `Scanned notices (OCR)` `Tables` `Posters / images` `Circulars` `Syllabus` `Exam timetables`.

### 8.3 Bento: "Empower your workflow with AI" (`#bento`)
Four cards (BentoGrid), each with a live mini-demo:

| Card | Title | Text | Demo |
|---|---|---|---|
| 1 | Source-grounded answers | Every statement carries document name, page and date. No source, no claim. | Chat bubble + citation chip |
| 2 | Agents that work together | Planner, Retrieval, Validation and Generation agents cooperate on every question. | `AnimatedBeam` between 4 icons |
| 3 | Never miss an update | Push alerts for timetables, deadlines and circulars. | `AnimatedList` of notifications |
| 4 | Knows what it does not know | Abstains instead of guessing, and shows admins which documents are missing. | `NumberTicker` ("0 invented answers") + calendar week strip |

Below the grid: one large quote card. Use a placeholder labelled **"Sample feedback"** until real student/faculty quotes exist.

### 8.4 How it works: "Simple. Seamless. Smart." (`#how`)
Vertical 4-step progress timeline (line fills as the section scrolls):

1. **Ask by text or voice**: in English or Telugu, follow-ups included.
2. **Agents plan and retrieve**: hybrid semantic + keyword search, filtered by your role and class.
3. **Evidence is validated**: outdated, duplicate and conflicting documents are removed; the latest valid one wins.
4. **Grounded answer with sources**: each claim is checked against its citation, or the assistant abstains.

### 8.5 Features: "Built for trust" (`#features`)
Two large cards: **Verified by design** (claim-level grounding check, citations, abstention) and **Secure by role** (JWT sessions, Admin / Student / Class Coordinator / Faculty permissions, retrieval-time filtering). A smaller row of 6 icon features: Voice, Calendar, Push alerts, Chat history, Feedback loop, Admin analytics.

### 8.6 Roles (replaces Pricing) (`#roles`)
Four cards, the **Student** card has the "Most used" highlight (BorderBeam):

| Role | Headline | Bullets |
|---|---|---|
| Student | Find answers fast | Ask by voice or text; see the source page; calendar and alerts; chat history |
| Faculty | Stay informed | Department documents; circulars; HOD analytics (HOD) |
| Class Coordinator | Reach your class | Post notices, assignments, workshops; instant indexing + push |
| Admin | Run the knowledge base | Users, documents, queries, feedback, missing-document insights |

Include the Monthly/Yearly-style toggle **only if useful**; here replace it with a "Web / Android" toggle that swaps the screenshot in each card.

### 8.7 Feedback wall
Vertical `Marquee` columns (3 columns desktop, 1 mobile) of short quote cards. Start with sample cards clearly marked "Sample" and replace after the user study.

### 8.8 FAQ (accordion)
1. What is a hallucination, and how is it prevented here?
2. What happens when the answer is not in the documents? (abstains + suggests the right office)
3. How do I verify an answer? (citation card → Open original PDF)
4. Which languages and formats are supported?
5. Who can see which documents? (role/class/department filters)
6. How do I report a wrong answer or a missing document?

### 8.9 CTA banner
Background image/glow, headline **"Verify. Don't guess."**, button **[Start asking]** → `/login`, small text "Sign in with your college account".

### 8.10 Footer
Logo + tagline; columns **Product** (How it works, Features, Roles) · **Project** (About, Evaluation, Future scope) · **Support** (Contact, Privacy). Bottom line: "B-4 Final Year Project, your college name".

---

## 9. AUTHENTICATION: Login and All Auth Pages (Complete)

### 9.1 Auth layout: `app/(auth)/layout.tsx`

Two-column split on `lg`, single column on mobile.

- **Left (showcase, hidden below `lg`)**: dark panel with `Particles` + `Ripple`, `.sky-glow`, logo top-left. Center: a card showing a **mini grounded-answer demo**: question → `TypingAnimation` answer → citation chip *"Academic Regulations 2023 · p.14 · 12 Jan 2026"* → green badge *"Verified 3/3 claims"*. Bottom: one-line trust text: "Answers only from your college documents."
- **Right (form)**: centered `max-w-sm` column, back-to-home link, theme toggle top-right, language switch (EN | తెలుగు) top-right.

```tsx
// app/(auth)/layout.tsx
import Link from "next/link";
import { AuthShowcase } from "@/components/auth/auth-showcase";
import { ThemeToggle } from "@/components/shell/theme-toggle";
import { LanguageSwitch } from "@/components/shell/language-switch";
import { siteConfig } from "@/lib/site-config";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="grid min-h-svh lg:grid-cols-2">
      <AuthShowcase />
      <div className="relative flex flex-col px-6 py-6">
        <div className="flex items-center justify-between">
          <Link href="/" className="text-sm text-muted-foreground hover:text-foreground">
            ← {siteConfig.name}
          </Link>
          <div className="flex items-center gap-2">
            <LanguageSwitch />
            <ThemeToggle />
          </div>
        </div>
        <main className="flex flex-1 items-center justify-center">
          <div className="w-full max-w-sm">{children}</div>
        </main>
        <p className="text-center text-xs text-muted-foreground">
          By signing in you agree to your college's acceptable-use policy.
        </p>
      </div>
    </div>
  );
}
```

### 9.2 Login: UX specification

**Card content (top to bottom)**

1. Logo + **"Welcome back"** (H1) + *"Sign in to ask questions, check deadlines and get alerts."*
2. **Email or Roll number** (single field; students may type their roll number, staff use college email). `autocomplete="username"`, `inputmode="text"`.
3. **Password** with show/hide eye button, `autocomplete="current-password"`. **Caps Lock warning** shown under the field when detected.
4. Row: **Remember me** checkbox (left) · **Forgot password?** link (right).
5. **[Sign in]** full-width `ShimmerButton`. While submitting: spinner + "Signing in…", fields disabled.
6. Divider "or" → **[Continue with college Google account]** (optional; only if SSO is enabled by `NEXT_PUBLIC_SSO_ENABLED=true`).
7. Footer text: *"Students: use your roll number. Faculty, coordinators and admins: use your college email. Accounts for staff and coordinators are created by an admin."* + link **"New student? Register"** (only if self-registration is enabled).
8. Card has a subtle `BorderBeam`.

**Role handling (important design decision)**
- The user does **not** pick a role. The server returns the role in the login response and the app redirects to the correct home. This prevents a user from "choosing" a higher role.
- After login the role appears as a badge in the topbar (e.g., "Class Coordinator · CSE-A").

**Validation (client, `zod`)**
- Identifier: required, min 3 chars, trimmed.
- Password: required, min 8 chars.
- Show errors under each field on blur and on submit; focus the first invalid field.

**Server responses to handle**

| HTTP | Meaning | UI behavior |
|---|---|---|
| 200 | Success | Redirect to `?next=` if it is a safe in-app path, else `roleHome[role]` |
| 200 + `must_change_password: true` | First login / reset | Redirect to `/change-password` |
| 401 | Wrong credentials | Form-level alert: "Incorrect email/roll number or password." (never say which one is wrong) |
| 403 | Account disabled / not approved | Alert: "Your account is not active. Contact the admin." |
| 423 / 429 | Too many attempts / locked | Alert with countdown from `Retry-After`: "Too many attempts. Try again in 14:32." Disable the button until it ends |
| 5xx / network | Server problem | Alert: "Cannot reach the server. Please try again." + **[Retry]** |

**Security rules for the login page**
- Tokens are **never** in `localStorage`. The Next route handler sets **httpOnly, Secure, SameSite=Lax** cookies.
- `?next=` is accepted only if it starts with `/` and not `//` (prevents open redirect).
- Generic error messages; no user enumeration.
- Password field never logs or autofills into URLs; `Cache-Control: no-store` on auth pages.
- Server-side rate limit and lockout (5 failed attempts → 15 min) are enforced by FastAPI; the UI only displays them.

### 9.3 Schemas: `lib/schemas.ts`

```ts
import { z } from "zod";

export const loginSchema = z.object({
  identifier: z.string().trim().min(3, "Enter your email or roll number"),
  password: z.string().min(8, "Password must be at least 8 characters"),
  remember: z.boolean(),
});
export type LoginValues = z.infer<typeof loginSchema>;

export const passwordRule = z
  .string()
  .min(8, "At least 8 characters")
  .regex(/[A-Z]/, "Add an uppercase letter")
  .regex(/[a-z]/, "Add a lowercase letter")
  .regex(/[0-9]/, "Add a number");

export const changePasswordSchema = z
  .object({
    current_password: z.string().min(1, "Enter your current password"),
    new_password: passwordRule,
    confirm_password: z.string(),
  })
  .refine((v) => v.new_password === v.confirm_password, {
    path: ["confirm_password"],
    message: "Passwords do not match",
  });

export const forgotSchema = z.object({
  identifier: z.string().trim().min(3, "Enter your email or roll number"),
});

export const resetSchema = z
  .object({ new_password: passwordRule, confirm_password: z.string() })
  .refine((v) => v.new_password === v.confirm_password, {
    path: ["confirm_password"],
    message: "Passwords do not match",
  });

export const registerSchema = z
  .object({
    full_name: z.string().trim().min(2, "Enter your full name"),
    roll_number: z.string().trim().regex(/^[0-9A-Za-z]{8,12}$/, "Enter a valid roll number"),
    email: z.string().email("Enter a valid email"),
    department: z.string().min(1, "Select your department"),
    class_id: z.string().min(1, "Select your class"),
    password: passwordRule,
    confirm_password: z.string(),
  })
  .refine((v) => v.password === v.confirm_password, {
    path: ["confirm_password"],
    message: "Passwords do not match",
  });
```

### 9.4 Reusable password input: `components/auth/password-input.tsx`

```tsx
"use client";
import * as React from "react";
import { Eye, EyeOff, TriangleAlert } from "lucide-react";
import { Input } from "@/components/ui/input";

export const PasswordInput = React.forwardRef<
  HTMLInputElement,
  React.ComponentProps<typeof Input>
>(function PasswordInput({ onKeyUp, ...props }, ref) {
  const [show, setShow] = React.useState(false);
  const [caps, setCaps] = React.useState(false);
  return (
    <div className="space-y-1.5">
      <div className="relative">
        <Input
          ref={ref}
          type={show ? "text" : "password"}
          onKeyUp={(e) => {
            setCaps(e.getModifierState("CapsLock"));
            onKeyUp?.(e);
          }}
          className="pr-10"
          {...props}
        />
        <button
          type="button"
          onClick={() => setShow((s) => !s)}
          aria-label={show ? "Hide password" : "Show password"}
          className="absolute inset-y-0 right-0 flex w-10 items-center justify-center text-muted-foreground hover:text-foreground"
        >
          {show ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
        </button>
      </div>
      {caps && (
        <p className="flex items-center gap-1.5 text-xs text-amber-500">
          <TriangleAlert className="size-3.5" /> Caps Lock is on
        </p>
      )}
    </div>
  );
});
```

### 9.5 Login form: `components/auth/login-form.tsx` (complete)

```tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2, ShieldAlert } from "lucide-react";
import { toast } from "sonner";

import { loginSchema, type LoginValues } from "@/lib/schemas";
import { roleHome, type Role } from "@/lib/roles";
import { siteConfig } from "@/lib/site-config";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Checkbox } from "@/components/ui/checkbox";
import { Button } from "@/components/ui/button";
import { BorderBeam } from "@/components/magicui/border-beam";
import { ShimmerButton } from "@/components/magicui/shimmer-button";
import { PasswordInput } from "@/components/auth/password-input";

function safeNext(next: string | null): string | null {
  if (!next) return null;
  return next.startsWith("/") && !next.startsWith("//") ? next : null;
}

function fmt(sec: number) {
  const m = Math.floor(sec / 60).toString().padStart(2, "0");
  const s = (sec % 60).toString().padStart(2, "0");
  return `${m}:${s}`;
}

export function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const [formError, setFormError] = useState<string | null>(null);
  const [lockSeconds, setLockSeconds] = useState(0);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    setFocus,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { identifier: "", password: "", remember: false },
  });

  // lockout countdown
  useEffect(() => {
    if (lockSeconds <= 0) return;
    const t = setInterval(() => setLockSeconds((s) => Math.max(0, s - 1)), 1000);
    return () => clearInterval(t);
  }, [lockSeconds]);

  useEffect(() => {
    if (params.get("reason") === "expired") toast.info("Your session expired. Please sign in again.");
    if (params.get("reset") === "ok") toast.success("Password updated. Please sign in.");
  }, [params]);

  async function onSubmit(values: LoginValues) {
    setFormError(null);
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      });
      const data = await res.json().catch(() => ({}));

      if (res.ok) {
        if (data.must_change_password) return router.replace("/change-password");
        const role = data.user.role as Role;
        router.replace(safeNext(params.get("next")) ?? roleHome[role]);
        router.refresh();
        return;
      }
      if (res.status === 401) setFormError("Incorrect email/roll number or password.");
      else if (res.status === 403) setFormError("Your account is not active. Contact the admin.");
      else if (res.status === 423 || res.status === 429) {
        const retry = Number(res.headers.get("retry-after") ?? data.retry_after ?? 900);
        setLockSeconds(retry);
        setFormError("Too many attempts.");
      } else setFormError("Cannot reach the server. Please try again.");
    } catch {
      setFormError("Cannot reach the server. Please try again.");
    }
    setFocus("password");
  }

  const locked = lockSeconds > 0;

  return (
    <div className="relative overflow-hidden rounded-2xl border bg-card p-6 shadow-xl sm:p-8">
      <BorderBeam size={220} duration={10} />
      <div className="mb-6 space-y-1.5">
        <h1 className="text-2xl font-semibold tracking-tight">Welcome back</h1>
        <p className="text-sm text-muted-foreground">
          Sign in to ask questions, check deadlines and get alerts.
        </p>
      </div>

      {formError && (
        <div role="alert" className="mb-4 flex items-start gap-2 rounded-lg border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive">
          <ShieldAlert className="mt-0.5 size-4 shrink-0" />
          <span>
            {formError}
            {locked && <> Try again in <b>{fmt(lockSeconds)}</b>.</>}
          </span>
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
        <div className="space-y-1.5">
          <Label htmlFor="identifier">Email or roll number</Label>
          <Input
            id="identifier"
            autoComplete="username"
            placeholder="23F41A0599 or name@college.edu"
            aria-invalid={!!errors.identifier}
            disabled={isSubmitting}
            {...register("identifier")}
          />
          {errors.identifier && <p className="text-xs text-destructive">{errors.identifier.message}</p>}
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="password">Password</Label>
          <PasswordInput
            id="password"
            autoComplete="current-password"
            placeholder="••••••••"
            aria-invalid={!!errors.password}
            disabled={isSubmitting}
            {...register("password")}
          />
          {errors.password && <p className="text-xs text-destructive">{errors.password.message}</p>}
        </div>

        <div className="flex items-center justify-between">
          <label className="flex cursor-pointer items-center gap-2 text-sm">
            <Checkbox
              checked={watch("remember")}
              onCheckedChange={(v) => setValue("remember", v === true)}
            />
            Remember me
          </label>
          <Link href="/forgot-password" className="text-sm text-primary hover:underline">
            Forgot password?
          </Link>
        </div>

        <ShimmerButton
          type="submit"
          disabled={isSubmitting || locked}
          className="w-full justify-center disabled:opacity-60"
        >
          {isSubmitting ? (
            <span className="flex items-center gap-2"><Loader2 className="size-4 animate-spin" /> Signing in…</span>
          ) : (
            "Sign in"
          )}
        </ShimmerButton>
      </form>

      {process.env.NEXT_PUBLIC_SSO_ENABLED === "true" && (
        <>
          <div className="my-5 flex items-center gap-3 text-xs text-muted-foreground">
            <span className="h-px flex-1 bg-border" /> or <span className="h-px flex-1 bg-border" />
          </div>
          <Button variant="outline" className="w-full" asChild>
            <a href="/api/auth/sso/google">Continue with college Google account</a>
          </Button>
        </>
      )}

      <p className="mt-6 text-center text-xs leading-relaxed text-muted-foreground">
        Students: use your roll number. Faculty, coordinators and admins: use your college email.
        Staff and coordinator accounts are created by an admin.
        {process.env.NEXT_PUBLIC_SELF_REGISTER === "true" && (
          <> New student? <Link href="/register" className="text-primary hover:underline">Register</Link></>
        )}
      </p>
    </div>
  );
}
```

`app/(auth)/login/page.tsx`

```tsx
import { Suspense } from "react";
import { LoginForm } from "@/components/auth/login-form";

export const metadata = { title: "Sign in" };

export default function LoginPage() {
  return (
    <Suspense>
      <LoginForm />
    </Suspense>
  );
}
```

### 9.6 Showcase panel: `components/auth/auth-showcase.tsx`

```tsx
import { Particles } from "@/components/magicui/particles";
import { Ripple } from "@/components/magicui/ripple";
import { TypingAnimation } from "@/components/magicui/typing-animation";
import { BadgeCheck, FileText } from "lucide-react";
import { siteConfig } from "@/lib/site-config";

export function AuthShowcase() {
  return (
    <aside className="sky-glow relative hidden overflow-hidden bg-black text-white lg:flex lg:flex-col lg:justify-between lg:p-10">
      <Particles className="absolute inset-0" quantity={90} ease={80} color="#60a5fa" refresh />
      <Ripple className="opacity-40" />
      <div className="relative z-10 text-lg font-semibold">{siteConfig.name}</div>

      <div className="relative z-10 mx-auto w-full max-w-md rounded-2xl border border-white/10 bg-white/5 p-5 backdrop-blur">
        <p className="mb-3 text-xs uppercase tracking-wider text-white/50">Example</p>
        <div className="mb-3 rounded-xl bg-white/10 p-3 text-sm">
          What is the minimum attendance required to write the semester exams?
        </div>
        <TypingAnimation className="text-sm leading-relaxed text-white/90">
          A student needs at least 75% attendance, with condonation possible up to the limit stated in the regulations.
        </TypingAnimation>
        <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
          <span className="flex items-center gap-1.5 rounded-full border border-white/15 px-2.5 py-1">
            <FileText className="size-3.5" /> Academic Regulations · p.14 · 12 Jan 2026
          </span>
          <span className="flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-1 text-emerald-400">
            <BadgeCheck className="size-3.5" /> Verified 3/3 claims
          </span>
        </div>
      </div>

      <p className="relative z-10 text-sm text-white/60">
        Answers only from your college documents. If it is not there, we say so.
      </p>
    </aside>
  );
}
```

> The sample answer is for design only. Replace it with a real line from your own regulations before the demo, and keep the label "Example".

### 9.7 BFF route handlers (set httpOnly cookies)

`app/api/auth/login/route.ts`

```ts
import { NextResponse } from "next/server";
import { cookies } from "next/headers";

const API = process.env.API_BASE_URL!;

export async function POST(req: Request) {
  const { identifier, password, remember } = await req.json();

  const r = await fetch(`${API}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ identifier, password, client: "web" }),
    cache: "no-store",
  });
  const data = await r.json().catch(() => ({}));

  if (!r.ok) {
    const headers: Record<string, string> = {};
    const ra = r.headers.get("retry-after");
    if (ra) headers["retry-after"] = ra;
    return NextResponse.json({ detail: data.detail ?? "Login failed" }, { status: r.status, headers });
  }

  const jar = await cookies();
  const secure = process.env.NODE_ENV === "production";
  const base = { httpOnly: true, secure, sameSite: "lax" as const };

  jar.set("access_token", data.access_token, { ...base, path: "/", maxAge: 60 * 15 });
  jar.set("refresh_token", data.refresh_token, {
    ...base,
    path: "/api/auth",
    maxAge: remember ? 60 * 60 * 24 * 30 : 60 * 60 * 24,
  });

  return NextResponse.json({
    user: data.user, // { id, full_name, role, department, class_id, is_hod, language }
    must_change_password: !!data.must_change_password,
  });
}
```

`app/api/auth/refresh/route.ts`

```ts
import { NextResponse } from "next/server";
import { cookies } from "next/headers";

export async function POST() {
  const jar = await cookies();
  const rt = jar.get("refresh_token")?.value;
  if (!rt) return NextResponse.json({ detail: "No session" }, { status: 401 });

  const r = await fetch(`${process.env.API_BASE_URL}/api/v1/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: rt }),
    cache: "no-store",
  });
  if (!r.ok) {
    jar.delete("access_token");
    jar.delete("refresh_token");
    return NextResponse.json({ detail: "Session expired" }, { status: 401 });
  }
  const data = await r.json();
  const secure = process.env.NODE_ENV === "production";
  jar.set("access_token", data.access_token, {
    httpOnly: true, secure, sameSite: "lax", path: "/", maxAge: 60 * 15,
  });
  if (data.refresh_token) {
    jar.set("refresh_token", data.refresh_token, {
      httpOnly: true, secure, sameSite: "lax", path: "/api/auth", maxAge: 60 * 60 * 24 * 30,
    });
  }
  return NextResponse.json({ ok: true });
}
```

`app/api/auth/logout/route.ts`

```ts
import { NextResponse } from "next/server";
import { cookies } from "next/headers";

export async function POST() {
  const jar = await cookies();
  const rt = jar.get("refresh_token")?.value;
  const at = jar.get("access_token")?.value;
  if (rt) {
    await fetch(`${process.env.API_BASE_URL}/api/v1/auth/logout`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...(at ? { Authorization: `Bearer ${at}` } : {}) },
      body: JSON.stringify({ refresh_token: rt }),
    }).catch(() => {});
  }
  jar.delete("access_token");
  jar.delete("refresh_token");
  return NextResponse.json({ ok: true });
}
```

`app/api/auth/me/route.ts` returns the current user by calling `GET /api/v1/auth/me` with the access token (used by the app shell).

### 9.8 Route protection: `middleware.ts`

```ts
import { NextResponse, type NextRequest } from "next/server";
import { jwtVerify } from "jose";
import { routeAccess, roleHome, type Role } from "@/lib/roles";

const PUBLIC = ["/", "/login", "/forgot-password", "/reset-password", "/register"];
const secret = new TextEncoder().encode(process.env.JWT_SECRET);

async function getRole(req: NextRequest): Promise<Role | null> {
  const token = req.cookies.get("access_token")?.value;
  if (!token) return null;
  try {
    const { payload } = await jwtVerify(token, secret, { algorithms: ["HS256"] });
    return (payload.role as Role) ?? null;
  } catch {
    return null; // expired or invalid
  }
}

export async function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl;
  const role = await getRole(req);
  const isPublic = PUBLIC.includes(pathname);

  // logged-in user opening /login -> send home
  if (role && (pathname === "/login" || pathname === "/register")) {
    return NextResponse.redirect(new URL(roleHome[role], req.url));
  }
  if (isPublic) return NextResponse.next();

  // not logged in (or access token expired) -> try refresh via login page
  if (!role) {
    const url = new URL("/login", req.url);
    url.searchParams.set("next", pathname);
    if (req.cookies.get("refresh_token")) url.searchParams.set("reason", "expired");
    return NextResponse.redirect(url);
  }

  // role check
  const rule = routeAccess.find((r) => pathname === r.prefix || pathname.startsWith(r.prefix + "/"));
  if (rule && !rule.roles.includes(role)) {
    return NextResponse.redirect(new URL(roleHome[role], req.url));
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|api/|.*\\..*).*)"],
};
```

> Silent refresh: the API client (Section 15.1) calls `/api/auth/refresh` once on any `401` and retries the request. Only if refresh fails does it send the user to `/login?reason=expired`.

### 9.9 Other auth pages

**Forgot password `/forgot-password`**
- Field: Email or roll number → **[Send reset link]**.
- Always show the same success message ("If an account exists, a reset link has been sent to the registered email") to avoid user enumeration.
- API: `POST /auth/forgot-password`.

**Reset password `/reset-password?token=...`**
- Fields: New password (strength meter: length, upper, lower, number), Confirm password → **[Update password]**.
- Invalid/expired token → card with "This link has expired" + button to request a new one.
- On success → `/login?reset=ok`.
- API: `POST /auth/reset-password`.

**Change password `/change-password` (forced on first login)**
- Shown when `must_change_password` is true. Fields: Current, New, Confirm. Sidebar and navigation are blocked until done.
- API: `POST /auth/change-password`, then redirect to the role home.

**Register `/register` (student self-registration, optional)**
- Fields: Full name, Roll number, College email, Department (select), Class/Section (select, depends on department), Password, Confirm.
- Result states: auto-approved OR "Pending approval by Class Coordinator/Admin" depending on backend setting.
- Faculty, Class Coordinator and Admin accounts are **never** self-registered; admins create them in `/admin/users`.

**Session timeout dialog**
- 2 minutes before refresh-token expiry (if "Remember me" is off), show a dialog "Still there?" with **[Stay signed in]** and **[Sign out]**.

**Sign out**
- Topbar user menu → "Sign out" → `POST /api/auth/logout` → `/login`. Also unregisters the FCM token for this device.

### 9.10 Login test cases (must all pass)

| # | Case | Expected |
|---|---|---|
| 1 | Empty submit | Both fields show errors, focus goes to the first |
| 2 | Wrong password | Generic error, password field focused, no field cleared except password |
| 3 | Student roll number login | Redirects to `/chat` |
| 4 | Coordinator email login | Redirects to `/coordinator` |
| 5 | Admin email login | Redirects to `/admin` |
| 6 | Student opens `/admin` | Redirected to `/chat` |
| 7 | Logged-out user opens `/calendar` | Redirected to `/login?next=/calendar`, returns there after login |
| 8 | `?next=//evil.com` | Ignored, role home is used |
| 9 | 5 failed attempts | Button disabled with countdown |
| 10 | Caps Lock on | Warning appears |
| 11 | Access token expires mid-session | Silent refresh, no visible interruption |
| 12 | Refresh token expired | Redirect to `/login?reason=expired` with toast |
| 13 | Keyboard only | Tab order: identifier → password → eye → remember → forgot → sign in |
| 14 | Mobile 360px wide | No horizontal scroll, button reachable above the keyboard |

---

## 10. App Shell: `app/(app)/layout.tsx`

**Desktop:** left **sidebar** (collapsible, 256px / 72px icon rail) + **topbar** + scrollable content.
**Mobile:** topbar + **bottom tab bar** (Chat, Calendar, Alerts, More).

### 10.1 Sidebar items by role

| Role | Items |
|---|---|
| Student | Chat · History · Calendar · Notifications · Profile |
| Faculty | Chat · History · Calendar · Notifications · Department · Profile |
| Class Coordinator | Chat · History · Calendar · Notifications · **Class Notices** · Profile |
| Admin | Overview · Users · Documents · Notices · Queries · Feedback · Analytics · Evaluation · Settings · Chat |

Sidebar header shows logo; footer shows user card (avatar, name, role badge, class/department).
Active item: filled `bg-accent` with a 2px primary bar on the left.

### 10.2 Topbar
Breadcrumb or page title · **Language switch (EN | తెలుగు)** · **Theme toggle** · **Notification bell** (unread count badge, dropdown with `AnimatedList`, "Mark all read", "View all") · **User menu** (Profile, Sign out).

### 10.3 Notification bell dropdown
- Shows latest 6 notifications. Each row: type icon (Exam, Deadline, Circular, Class notice), title, relative time, unread dot.
- New push arrives while the app is open → toast + bell badge increments with a small bounce.

---

## 11. Student and Faculty Screens

### 11.1 Chat: `/chat` and `/chat/[sessionId]` (the core screen)

**Layout (desktop):** 3 zones
- **Left rail (collapsible):** "New chat" button, search box, recent chats grouped Today / Yesterday / Previous 7 days.
- **Center:** message list + composer.
- **Right drawer (opens when a citation is clicked):** source viewer: document name, version, date, page, section, the **highlighted supporting passage**, **[Open original PDF]** button (signed URL, new tab).

**Empty state (first message):** big greeting "Ask about syllabus, exams, circulars…" + 6 suggestion chips (e.g., "When is the next internal exam?", "Show the latest circular", "What are the attendance rules?") + small "Answers come only from your college documents" note with shield icon.

**Composer:** auto-growing textarea (Enter = send, Shift+Enter = newline), **mic button**, **language chip** (Auto / EN / తెలుగు), send button. Disabled while streaming, with a **Stop** button.

**Message types**

| Type | Look |
|---|---|
| User | Right-aligned bubble, primary tint |
| Assistant (grounded) | Left, plain text with **inline citation markers** `[1] [2]` that open the source drawer; below the text: **Sources row** and **Grounding badge** |
| Assistant (abstained) | Amber card: "I couldn't find this in the college documents." + suggestions: *Contact: Examination Cell* + buttons **[Report missing document]** **[Rephrase question]** |
| Assistant (conflict resolved) | Info note: "Two versions found. Using the latest (Circular dated 12 Jan 2026). Older version superseded." |
| Agent status (live) | While streaming: small animated steps "Understanding question → Searching documents → Validating evidence → Writing answer → Checking claims" with the current step pulsing |
| Error | Red inline card with **[Retry]** |

**Citation card (smart source verification)** : appears in the Sources row, one per cited chunk

```
┌──────────────────────────────────────────────┐
│ [1]  Academic_Regulations_2023.pdf           │
│      Page 14 · Section 5.2 · 12 Jan 2026     │
│      [Latest valid]  [Open PDF ↗]            │
└──────────────────────────────────────────────┘
```
- Badges: `Latest valid` (green), `Outdated` (red, only shown to admin/trace), `Scanned (OCR)` (grey), `Class-specific` (blue).
- Clicking opens the right drawer with the highlighted passage.

**Grounding badge**
- ✅ green **"Verified 5/5 claims"** (hover: list of claims and the source chunk of each)
- ⚠️ amber **"4/5 verified, 1 removed"** (hover shows the removed unsupported claim, admin only)
- Never show a green badge if the grounding check was skipped.

**Feedback bar (under every assistant message):** 👍 / 👎, **Copy**, **Listen** (TTS), **Regenerate**, and **⚑ Report incorrect answer** (opens dialog: reason select — Wrong date/value, Outdated info, Wrong source, Missing information, Other — plus optional comment; sends the message ID, trace ID and cited chunk IDs).

**Streaming protocol (SSE from FastAPI `POST /chat/stream`)**

```ts
type StreamEvent =
  | { type: "status"; step: "plan" | "retrieve" | "validate" | "generate" | "ground" }
  | { type: "token"; text: string }
  | { type: "citations"; items: Citation[] }
  | { type: "grounding"; verified: number; total: number; removed: number }
  | { type: "abstain"; reason: string; suggest_office?: string }
  | { type: "conflict"; note: string }
  | { type: "done"; message_id: string; trace_id: string; latency_ms: number }
  | { type: "error"; message: string };

type Citation = {
  index: number; chunk_id: string; doc_id: string; doc_name: string;
  page: number; section?: string; doc_date: string; version?: string;
  is_latest: boolean; ocr: boolean; snippet: string; pdf_url: string; // short-lived signed URL
};
```

Render tokens as they arrive; show the Sources row and Grounding badge only after `citations` / `grounding` events (so nothing "verified" is shown before verification finishes).

**Admin-only agent trace panel**: collapsible "Trace" under each answer showing Planner decisions, retrieved chunks with scores, Validation results (kept/removed/why), re-query attempts (max 2 to 3), claim-by-claim grounding verdicts, latency per stage.

### 11.2 Voice mode (inside chat)

- **Mic button** toggles voice mode: full-width bottom sheet with an animated **waveform/orb** (canvas), live transcript, and states: *Listening → Thinking → Speaking*.
- Language: Auto-detect (English / Telugu) with manual override.
- Flow: record audio (`MediaRecorder`) → `POST /voice/stt` → text enters the **same chat pipeline** → answer text appears in chat → `POST /voice/tts` → audio plays (with a **Stop** and **Replay** control).
- **Hands-free follow-up:** after the answer finishes speaking, auto-listen again (toggle "Continuous conversation"). End with **[End voice]** or silence timeout (8 s).
- Permissions: friendly microphone permission dialog; if denied, show how to enable it and keep text chat usable.
- Voice answers still show full citations in the chat transcript.
- Abstain case is spoken too ("I could not find this in the college documents…").

### 11.3 History: `/history`

- Search bar (full-text over previous chats, debounced 300 ms) + filters: date range, language, "Had sources", "Reported".
- List grouped by date; each row: title (auto from first question), snippet with highlighted match, time, language chip, message count.
- Row actions: **Continue** (opens chat with memory restored), **Rename**, **Pin**, **Delete**.
- Bulk delete and "Clear all history" with confirmation.
- Empty state: illustration + "No conversations yet. Ask your first question."

### 11.4 Calendar: `/calendar`

- Views: **Month · Week · Agenda** (agenda is the default on mobile).
- Event types with colors: Exam (red), Assignment deadline (amber), Workshop (violet), Seminar (blue), Holiday (green), Circular date (grey).
- Event popover: title, date/time, class/department, description, **"Source" link** if created from a document, **[Add reminder]**, **[Add to Google Calendar / .ics]**.
- Filters: type chips, "My class only" toggle.
- Top strip: **"Upcoming (next 7 days)"** cards with `NumberTicker` countdown ("in 3 days").
- Coordinators/Admin/HOD: **[+ Add event]** dialog (title, type, start/end, all-day, class, department, description, notify checkbox).
- Chat integration: a date question ("When is the lab exam?") shows an inline **event card** that links to the calendar day.

### 11.5 Notifications: `/notifications`

- Tabs: **All · Unread · Exams · Deadlines · Circulars · Class notices**.
- Row: icon, title, short text, sender (e.g., "Examination Cell" or "CSE-A Coordinator"), time, unread dot, **[Open source]** (PDF/notice).
- Actions: Mark read, Mark all read, Delete.
- Settings panel (right sheet): toggle per category, quiet hours, "Push on this device" switch (requests permission and registers the FCM token), email fallback.
- Empty state: "You're all caught up."

### 11.6 Profile: `/profile`
Avatar, name, roll number/employee ID, role badge, department, class/section, email · Preferences: language (EN/తెలుగు), theme, voice (auto-play answers, continuous conversation), notification settings link · Security: change password, active sessions (device list with **[Sign out other devices]**).

### 11.7 Faculty page: `/faculty`
Cards: **Department documents** (list, filter, open), **Recent circulars**, **Department questions** (top 10 asked by students, if allowed), **HOD only** (`is_hod`): department analytics (frequent questions, missing documents for the department) and permission to add department-level calendar events.

---

## 12. Class Coordinator Module

### 12.1 `/coordinator` (dashboard)
- KPI cards: Active notices, Assignments due this week, Notices pending indexing, Students reached (push delivered).
- **[+ New notice]** primary button.
- Table of my notices: title, type, class, deadline, status, delivered/read counts, actions (Edit, Delete, Resend notification).

### 12.2 New notice: `/coordinator/notices/new`

Form (single page, two columns on desktop, live preview on the right):

| Field | Notes |
|---|---|
| Type | Notice · Assignment · Workshop · Seminar · Announcement · Timetable |
| Title | Required |
| Description | Rich text (bold, list, link) |
| Class / Section | Defaults to the coordinator's class; multi-select if allowed |
| Date / Deadline | Required for Assignment/Workshop/Seminar → also creates a **calendar event** |
| Attachment | Drag-and-drop PDF/DOCX/image (max size shown). Scanned images are OCR'd |
| Visibility | My class / Department / All (limited by permission) |
| Send push notification | Toggle, default on |

**Indexing progress (after submit):** stepper with live status `Uploaded → Text extracted (OCR if needed) → Chunked → Embedded → Live in chatbot → Notification sent → Added to calendar`. Each step shows a tick when done; errors show a retry button. When complete: toast "Live in the chatbot. 42 students notified."

### 12.3 Notice detail `/coordinator/notices/[id]`
Preview, status timeline, delivery stats (sent / delivered / opened), **[Edit]** (re-indexes, replaces the old version and marks it superseded), **[Delete]** (removes from the knowledge base and calendar), **[Test in chat]** (opens chat with a sample question about the notice).

---

## 13. Admin Dashboard

### 13.1 `/admin` Overview
- Row of 6 KPI cards with `NumberTicker`: Total users · Documents indexed · Queries today · Abstention rate · Flagged answers · Avg latency (s).
- Charts (recharts): Queries per day (line), Answer outcomes (stacked bar: grounded / abstained / flagged), Queries by role (donut), Top 10 questions (horizontal bar).
- **Needs attention** panel: documents failed OCR, conflicting versions detected, unreviewed incorrect-answer reports, questions with no source (missing documents).

### 13.2 `/admin/users`
Data table with search, filters (role, department, class, status), pagination. Actions: **Add user** (dialog: name, ID/roll no., email, role, department, class, `is_hod`, temp password auto-generated with "must change on first login"), **Bulk import CSV** (template download, preview with row errors, confirm), Edit, Deactivate/Activate, Reset password, Delete (with confirm). Role change requires confirmation and is logged.

### 13.3 `/admin/documents`
- **Upload zone** (multi-file drag-drop): metadata form per file (title, type, date, department, class, visibility, version, "supersedes" select).
- Table: name, type, date, version, visibility, status (`Processing / Indexed / OCR failed / Superseded`), chunks count, actions: Preview (PDF), Re-index, Replace (new version), Mark superseded, Delete.
- Conflict banner: "2 documents may conflict: [View]" with side-by-side metadata and a **[Mark latest]** action.
- Bulk actions: re-index selected, delete selected.

### 13.4 `/admin/notices`
All notices across classes (read/delete/resend), filter by class and coordinator.

### 13.5 `/admin/queries`
- Table: time, user role (anonymized option), question, language, outcome (Grounded / Abstained / Flagged), confidence, latency, re-queries.
- Row click opens the **Agent Trace** drawer (Section 11.1) for debugging a specific answer.
- Filters: outcome, date range, role, language, "low confidence".

### 13.6 `/admin/feedback`
Inbox of ratings and **incorrect-answer reports**: question, answer, reason, cited sources, reporter role, status (`New / Investigating / Fixed / Not an error`). Actions: **Open trace**, **Link to missing document**, **Add note**, **Mark resolved**. Summary chips: satisfaction %, reports this week.

### 13.7 `/admin/analytics`
- **Frequent questions** (clustered, with counts).
- **Missing documents** list: clusters of questions that ended in abstention, with example questions, count, and **[Upload document]** shortcut.
- Usage by hour/day, by department, by language (EN vs Telugu), voice vs text share.

### 13.8 `/admin/evaluation`
Supports the project's Section 12 evaluation plan:
- Table comparing **Plain LLM · Conventional RAG · Proposed system** across: retrieval precision/recall, faithfulness, hallucination rate, citation accuracy, abstention accuracy, version correctness, answer correctness, latency.
- Grouped bar chart per metric; breakdown by question type (factual, multi-step, outdated/conflicting, unanswerable, scanned/tables, Telugu/voice).
- **[Run evaluation]** button (calls backend job), **[Export CSV]**. Shows last run time and test-set size.
- Plain labels: results shown are exactly what the backend returns; the page never fabricates numbers.

### 13.9 `/admin/settings`
Abstention confidence threshold (slider), max re-query attempts (1 to 3), recency preference window, enable voice, enable self-registration, SSO toggle, allowed file types and size, notification quiet hours, data retention for chat history.

---

## 14. Shared Components Catalog

| Component | Props (key ones) | Notes |
|---|---|---|
| `RoleBadge` | `role`, `isHod?` | Color per role |
| `CitationCard` | `citation`, `onOpen` | Section 11.1 |
| `GroundingBadge` | `verified`, `total`, `removed` | Green/amber logic |
| `AbstainCard` | `reason`, `office?` | Amber |
| `AgentStatus` | `step` | Animated step indicator |
| `AgentTrace` | `traceId` | Admin only, lazy-loaded |
| `SourceDrawer` | `citation` | Highlighted passage + PDF link |
| `VoiceOrb` | `state` | `listening \| thinking \| speaking` |
| `EventCard` | `event` | Inline in chat and calendar |
| `NotificationItem` | `n` | Used in bell, page |
| `UploadDropzone` | `accept`, `maxSize`, `onFiles` | Shows progress per file |
| `IndexingStepper` | `status` | Coordinator/Admin |
| `DataTable` | columns, server pagination | shadcn table + TanStack Table |
| `KpiCard` | `label`, `value`, `delta?` | `NumberTicker` |
| `EmptyState` | `icon`, `title`, `action?` | Consistent empty screens |
| `ConfirmDialog` | `title`, `onConfirm`, `danger?` | For all deletes |
| `LanguageSwitch`, `ThemeToggle` | | Persist in cookie/profile |

---

## 15. API Contract the Frontend Expects (FastAPI, prefix `/api/v1`)

### 15.1 API client: `lib/api.ts`

```ts
export class ApiError extends Error {
  constructor(public status: number, message: string, public data?: unknown) { super(message); }
}

let refreshing: Promise<boolean> | null = null;
async function refresh(): Promise<boolean> {
  refreshing ??= fetch("/api/auth/refresh", { method: "POST" })
    .then((r) => r.ok)
    .finally(() => { refreshing = null; });
  return refreshing;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const doFetch = () =>
    fetch(`/api/proxy${path}`, {                    // BFF proxy adds the Authorization header from the cookie
      ...init,
      headers: { "Content-Type": "application/json", ...(init.headers ?? {}) },
      cache: "no-store",
    });

  let res = await doFetch();
  if (res.status === 401 && (await refresh())) res = await doFetch();
  if (res.status === 401) {
    window.location.href = "/login?reason=expired";
    throw new ApiError(401, "Session expired");
  }
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data?.detail ?? "Request failed", data);
  return data as T;
}
```

Add `app/api/proxy/[...path]/route.ts` that forwards the request to `${API_BASE_URL}/api/v1/...` with `Authorization: Bearer <access_token cookie>` (also streams SSE responses through unchanged for `/chat/stream`).

### 15.2 Endpoints

| Area | Method + path | Used by |
|---|---|---|
| Auth | `POST /auth/login` · `/auth/refresh` · `/auth/logout` · `GET /auth/me` | Login, shell |
| Auth | `POST /auth/forgot-password` · `/auth/reset-password` · `/auth/change-password` · `/auth/register` | Auth pages |
| Chat | `POST /chat/stream` (SSE) · `GET /chat/sessions` · `GET /chat/sessions/{id}` · `PATCH/DELETE /chat/sessions/{id}` · `GET /chat/search?q=` | Chat, History |
| Feedback | `POST /feedback/rating` · `POST /feedback/report` | Feedback bar |
| Sources | `GET /documents/{id}/signed-url?page=` · `GET /chunks/{id}` | Source drawer |
| Voice | `POST /voice/stt` (audio → text, language) · `POST /voice/tts` (text, lang → audio) | Voice mode |
| Calendar | `GET /events?from=&to=&type=` · `POST/PATCH/DELETE /events` | Calendar |
| Notifications | `GET /notifications` · `POST /notifications/{id}/read` · `POST /notifications/read-all` · `POST /devices/fcm-token` · `DELETE /devices/fcm-token` | Bell, page |
| Coordinator | `GET/POST/PATCH/DELETE /notices` · `GET /notices/{id}/status` · `GET /notices/{id}/delivery` | Coordinator |
| Admin | `GET/POST/PATCH/DELETE /admin/users` · `POST /admin/users/import` · `GET/POST/PATCH/DELETE /admin/documents` · `GET /admin/queries` · `GET /admin/traces/{id}` · `GET /admin/feedback` · `PATCH /admin/feedback/{id}` · `GET /admin/analytics/{frequent,missing,usage}` · `GET /admin/evaluation` · `POST /admin/evaluation/run` · `GET/PUT /admin/settings` | Admin |

**Login response shape**

```json
{
  "access_token": "…", "refresh_token": "…", "token_type": "bearer",
  "must_change_password": false,
  "user": {
    "id": "uuid", "full_name": "…", "role": "student",
    "identifier": "23F41A0599", "department": "CSE", "class_id": "CSE-A-2023",
    "is_hod": false, "language": "en"
  }
}
```

**JWT payload (access token, 15 min):** `sub`, `role`, `dept`, `class_id`, `exp`. Refresh token: opaque or JWT, rotated on use, revocable, stored server-side hashed.

---

## 16. i18n: English + Telugu

- Library: `next-intl`; locale stored in a cookie and in the user profile; **no locale in the URL** (keeps routes simple).
- Every visible string comes from `messages/{en,te}.json`. Dates/numbers via `Intl` with the active locale.
- Font: `Noto Sans Telugu` fallback is already in the body font stack (Section 4.2). Test Telugu line-height (`leading-relaxed`) and button widths, because Telugu strings can be longer.
- The **chat answer language** follows the question language (auto) unless the user forces EN/తెలుగు with the language chip.

`messages/en.json` (login excerpt)

```json
{
  "auth": {
    "welcome": "Welcome back",
    "subtitle": "Sign in to ask questions, check deadlines and get alerts.",
    "identifier": "Email or roll number",
    "password": "Password",
    "remember": "Remember me",
    "forgot": "Forgot password?",
    "signIn": "Sign in",
    "signingIn": "Signing in…",
    "badCredentials": "Incorrect email/roll number or password."
  },
  "chat": {
    "placeholder": "Ask about syllabus, exams, circulars…",
    "verified": "Verified {verified}/{total} claims",
    "abstain": "I couldn't find this in the college documents."
  }
}
```

`messages/te.json` (login excerpt, have a Telugu speaker review before the demo)

```json
{
  "auth": {
    "welcome": "మళ్లీ స్వాగతం",
    "subtitle": "ప్రశ్నలు అడగడానికి, గడువులు చూడటానికి, అప్‌డేట్స్ పొందడానికి సైన్ ఇన్ చేయండి.",
    "identifier": "ఈమెయిల్ లేదా రోల్ నంబర్",
    "password": "పాస్‌వర్డ్",
    "remember": "నన్ను గుర్తుంచుకో",
    "forgot": "పాస్‌వర్డ్ మర్చిపోయారా?",
    "signIn": "సైన్ ఇన్",
    "signingIn": "సైన్ ఇన్ అవుతోంది…",
    "badCredentials": "ఈమెయిల్/రోల్ నంబర్ లేదా పాస్‌వర్డ్ తప్పు."
  },
  "chat": {
    "placeholder": "సిలబస్, పరీక్షలు, సర్క్యులర్ల గురించి అడగండి…",
    "verified": "{verified}/{total} వాక్యాలు ధృవీకరించబడ్డాయి",
    "abstain": "ఈ సమాచారం కళాశాల పత్రాలలో నాకు కనిపించలేదు."
  }
}
```

---

## 17. Android: PWA / Responsive / Push

The Android app is a client of the **same backend and the same API contract**.

**Option A (fastest): installable PWA** from this Next.js app
- `public/manifest.webmanifest`: `name`, `short_name`, `start_url: "/login"`, `display: "standalone"`, `theme_color: "#000000"`, `background_color: "#000000"`, icons 192/512 (maskable).
- Service worker `public/firebase-messaging-sw.js` handles background push (FCM web push works on Android Chrome).
- Package as an APK/AAB with **Bubblewrap (Trusted Web Activity)** if an APK file is required for submission.

**Option B: Flutter app** using the same design tokens: same screens (Login, Chat, Voice, History, Calendar, Notifications, Profile, Coordinator form), tokens stored in `flutter_secure_storage`, push via `firebase_messaging`, speech via platform STT/TTS or the backend `/voice/*` endpoints.

**Mobile layout rules (both options)**
- Bottom tab bar (Chat · Calendar · Alerts · More); composer sticks above the keyboard (`env(safe-area-inset-bottom)`).
- Citation drawer becomes a bottom sheet; tables become cards; calendar defaults to agenda.
- Touch targets at least 44×44 px; mic button is large and thumb-reachable.
- Test on Android 8.0+ and a 360px-wide viewport.

**Push (FCM) flow**
1. After login, ask permission with a friendly in-app dialog (not the raw browser prompt first).
2. `getToken(messaging, { vapidKey })` → `POST /devices/fcm-token` with `{ token, platform: "web" | "android" }`.
3. On logout, `DELETE /devices/fcm-token` for that device.
4. Foreground messages show a toast + update the bell; background messages are handled by the service worker and open the related screen on tap (`click_action` / `data.url`).

---

## 18. States, Accessibility, Performance, Security

**Every data screen must have:** loading skeleton · empty state · error state with **[Retry]** · success feedback (toast) · optimistic updates where safe (read/unread, rename).

**Accessibility (WCAG AA target)**
- Contrast at least 4.5:1 in both themes; visible focus ring (`ring`) on all interactive elements.
- Every icon-only button has an `aria-label`; form errors use `aria-invalid` and `role="alert"`.
- Chat list uses `aria-live="polite"` for new assistant messages; streaming text is announced when complete, not per token.
- Full keyboard use: `/` focuses the composer, `Esc` closes drawers, `Ctrl/Cmd+K` opens a command palette (jump to Chat, Calendar, Admin pages).
- Respect `prefers-reduced-motion` (disable Particles, Ripple, Meteors, BorderBeam animation).

**Performance**
- Landing page: lazy-load Particles/Ripple/AnimatedBeam below the fold; images via `next/image`; target Lighthouse performance ≥ 90 on desktop.
- App: route-level code splitting; admin charts and calendar loaded with `dynamic()`; virtualize long lists (history, queries, documents); debounce search 300 ms.
- Streaming: render tokens in batches (every ~50 ms) to avoid re-render storms.

**Security (frontend side)**
- httpOnly cookies for tokens; no secrets in `NEXT_PUBLIC_*` except Firebase public config.
- Strict `Content-Security-Policy`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin` in `next.config`.
- Sanitize any HTML shown (notice descriptions) with DOMPurify; render chat output as Markdown with raw HTML disabled.
- Signed PDF links are short-lived; never cache them in the client beyond the session.
- Admin-only components are also guarded server-side (API returns 403); the UI guard is only for UX.

---

## 19. Build Order and Acceptance Checklist

**Build order (recommended)**
1. Project setup, tokens, fonts, theme toggle, `siteConfig`.
2. Marketing layout + landing page sections (Section 8).
3. **Auth pages + BFF routes + middleware (Section 9)**, login tests 1 to 14.
4. App shell (sidebar, topbar, role-based nav, language switch).
5. Chat: composer, SSE streaming, citation cards, grounding badge, abstain card, source drawer, feedback bar.
6. History + search.
7. Calendar + inline event cards.
8. Notifications + FCM + bell.
9. Voice mode.
10. Coordinator module + indexing stepper.
11. Admin: overview → users → documents → queries/trace → feedback → analytics → evaluation → settings.
12. PWA/manifest, Android packaging, polish, accessibility pass, Telugu review.

**Acceptance checklist**
- [ ] Landing page has all 9 sections and matches the SkyAgent structure (navbar, hero + marquee, bento, steps, features, roles, wall, FAQ, CTA, footer).
- [ ] Dark and light themes both look correct; theme persists.
- [ ] Login works for all four roles and redirects correctly; all 14 login test cases pass.
- [ ] Tokens are in httpOnly cookies only; `?next=` open-redirect is blocked.
- [ ] A student cannot open `/admin`, `/coordinator` or `/faculty` (redirected), and the API also returns 403.
- [ ] Chat shows streaming status steps, inline citations, source drawer with highlighted passage and **Open original PDF**.
- [ ] Grounding badge only appears after the grounding event; abstain card appears when evidence is insufficient.
- [ ] Report-incorrect-answer sends message ID + trace ID + chunk IDs.
- [ ] Voice works in English and Telugu with continuous follow-ups; mic-denied fallback works.
- [ ] History search finds old chats; "Continue" restores memory.
- [ ] Calendar shows all event types; coordinator-created events appear instantly.
- [ ] Push notification arrives (foreground and background) and opens the right screen.
- [ ] Coordinator notice goes through the indexing stepper and becomes answerable in chat.
- [ ] Admin pages: users CRUD + CSV import, documents upload/version/supersede, query logs + agent trace, feedback triage, missing-document analytics, evaluation table.
- [ ] Telugu UI strings reviewed by a native speaker; no layout breaks.
- [ ] 360px mobile layout has no horizontal scroll; PWA installs on Android.

---

## 20. Master Prompt (paste into an AI coding tool)

Build the complete frontend described in this document using Next.js (App Router), TypeScript, Tailwind CSS, shadcn/ui and Magic UI components, in the visual style of the SkyAgent template at https://agent-magicui.vercel.app/ (dark-first, near-black surfaces, hairline borders, sky-blue accent, large rounded cards, BlurFade entrances, Marquee, BentoGrid, BorderBeam, ShimmerButton, NumberTicker, AnimatedList, AnimatedBeam).

Work in the order of Section 19. Start with the landing page (Section 8) and then the full authentication system (Section 9): the login page with the split layout, the exact fields, validation, error states, lockout countdown, Caps Lock warning, remember-me and safe `next` redirect; the Next.js route handlers that store tokens in httpOnly cookies; the middleware that verifies the JWT and enforces the role map in Section 7; and the forgot-password, reset-password, change-password and optional register pages. Then build the app shell and every screen in Sections 10 to 13 with loading, empty and error states, English and Telugu strings via next-intl, and a responsive layout that also works as an installable Android PWA.

Rules: never store tokens in localStorage; never trust the UI for authorization; never show a "Verified" badge before the grounding event arrives; show an amber abstain card whenever the backend sends an abstain event; every citation must show document name, page, date and an Open original PDF action; do not invent data or fake testimonials (use clearly labelled sample content only); keep all colors and radii in the design tokens from Section 4. After each section, run the type check and lint, fix errors, and tell me which acceptance-checklist items are now satisfied.