# FRONTEND HANDOVER

**Project:** Wordly (`Wordly`)  
**Repository:** `purplepatch-online/Wordly`  
**Document type:** Frontend technical handover  
**Scope:** Confirmed from source in this repository. Anything not found in code is marked **Not found in codebase** or **Needs confirmation**.  
**Secrets:** No passwords, API keys, tokens, private keys, or secret values are included.  
**Verification:** Built from repository source at documentation time; unused files and dead UI paths are listed in §21.

---

## 1. Project Overview

Wordly Games is a **Bengali/English brain-games product** for Bangladesh. The frontend is a **Create React App (CRA) SPA** that lets users log in with a mobile number, subscribe to game services via **bKash redirect checkout**, play Wordly / Spelling Bee / Memory Match / Sudoku, and view leaderboards, winners, profile, referrals, and campaign landing pages.

**Main purpose (from UI copy, SEO, and routes):** play word and puzzle games, compete on leaderboards, and win prizes (cash-in / physical prizes described in frontend copy).

**Main user-facing functionality (implemented in this repo):**

- Home game catalog and promotional banners
- Login with Bangladesh mobile number (MSISDN)
- Four paid game families (Wordly EN/BN, Spelling Bee, Memory Match, Sudoku with 4 tiers)
- Timed / scored play with results and daily round limits
- Leaderboard and winner lists
- Profile, avatar, referral share/redeem
- Subscription, payment history, unsubscribe
- Marketing campaign landings that login and/or redirect to bKash
- PWA install tracking, web push notifications, SEO (Helmet + sitemap/robots)

**Client / platform / integration (identifiable in code):**

| Item | Evidence |
| ---- | -------- |
| Production site | `https://wordly.quizard.live` in `src/App.js`, referral links, badge share URLs |
| CMS / API host (default) | `https://cms.quizard.live` in `src/App.js`, `src/api.config.js` |
| Payment | bKash redirect URLs from `POST /wordly/subscription/create/` |
| Company / portal ID | `portal = 18` in `src/App.js` |
| Related products (outbound) | `https://quizard.live/`, `https://arcaderush.xyz/` in `src/assets/fakeData/carouselBanner.js` |
| Organization | Facebook page `https://www.facebook.com/wordly.quizard.live` in contact/TC modals |
| Git remote org | `purplepatch-online` |
| Package name (legacy) | `mixup-bkash-react` in `package.json` (MixUp anagram engine heritage) |

**Frontend’s role:** this repository is the **web client**. It renders UI, holds session token/MSISDN in `localStorage`, calls the CMS HTTP APIs, redirects the browser to bKash, and fires analytics. Backend business logic, bKash merchant setup, and prize payouts are **not implemented here**.

---

## 2. Technology Stack

Confirmed from `package.json` and usage in source:

| Technology | How it is used |
| ---------- | -------------- |
| **React `^18.2.0` / React DOM** | CRA SPA; language is **JavaScript**, not TypeScript |
| **react-scripts `5.0.1`** | Dev server + production build (`--openssl-legacy-provider`) |
| **react-router-dom `^6.18.0`** | `createBrowserRouter` in `src/App.js`; route table in `src/routes.js` |
| **Axios `^1.6.0`** | Almost all CMS API calls |
| **Bootstrap `^5.3.8` + React Bootstrap `^2.9.1`** | Global CSS import in `index.js`; `Modal`, `Spinner` |
| **Framer Motion `^10.16.4`** | Sidebar slide animation in `src/components/Sidebar/Sidebar.js` |
| **GSAP `^3.12.5` + `@gsap/react`** | MixUp tiles (Wordly), ResultPage fireworks, some legacy leaderboard/banner motion |
| **jQuery `^3.7.1`** | MixUp drag/tile logic in Wordly play (`MixUp.jsx`) |
| **Swiper `^11.0.4`** | Banner / cross-promo carousels |
| **React Icons `^5.2.1`** | Icons across games, nav, share, result |
| **react-images-uploading `^3.1.7`** | Profile photo upload |
| **use-elapsed-time `^3.0.4`** | Timers in Wordly / Spelling play |
| **react-swipeable `^7.0.1`** | Swipe on legacy Leaderboard (unused by current home tabs) |
| **crypto-js `^4.2.0`** | AES payload encryption for quiz result submit (`src/helper/cryptoHelper.js`) |
| **react-ga4 `^2.1.0`** | GA4 dual properties in `App.js` |
| **react-helmet-async `^2.0.5`** | SEO / JSON-LD in `App.js` and game detail pages |
| **javascript-obfuscator** (dev) | `postbuild` via `scripts/obfuscate-build.js` |

**Present in `package.json` but unused or disabled in application code:**

| Package | Status in source |
| ------- | ---------------- |
| `firebase` | **Not found in codebase** (no import) |
| `uuid` | **Not found in codebase** (no import) |
| `dotenv` | Unused (CRA loads `.env` itself) |
| CleverTap | No SDK dep; `src/helper/clevertapFunction.js` is a stub (`console.log` / commented SDK) |

**Not used:** Redux, Zustand, Next.js, Tailwind CSS, TypeScript, GTM.

**Styling:** Bootstrap + global CSS (`index.css`, `App.css`, `assets/css/tokens.css`) + CSS Modules + plain `.css` files. No Tailwind.

**Fetch vs Axios:** Axios is the CMS client. Native `fetch` is used for Google Form feedback posts and one win-amount call in profile.

---

## 3. Frontend Architecture

### Overall architecture

Mobile-first **single-column web app** (max width 430px) talking to a Django-style CMS (`Authorization: Token …`). React Router handles URL routes; most product “pages” under `/` are soft tabs via `activeBottom` / `?page=`. Interactive product UI is fully client-side.

```
Browser
  └── App (GA, Helmet, DataContext, fakeRules, RouterProvider)
        ├── AppShell (nav + bottom bar + modals + profile bootstrap)
        │     └── Outlet → HomePageV3 | GameDetail | Privacy | NotFound
        ├── /quiz | /memory-match-game | /sudoku-play  (no chrome)
        └── /campaign*  (landing views, no chrome)
                    │
                    ▼
              CMS `REACT_APP_BASE_URL` or https://cms.quizard.live
                    │
                    ▼
              bKash (external redirectURL)
```

### Application entry point

- HTML: `public/index.html` (Meta Pixel, SW register, fonts)
- React entry: `src/index.js` (Bootstrap CSS, HelmetProvider, `<App />`)
- App root: `src/App.js` (`dataContext`, GA, SEO, `createBrowserRouter`)
- Shell for most product pages: `src/components/AppShell/AppShell.jsx`
- Home body: `src/pages/HomePageV3/HomePageV3.js`

### Routing

React Router v6 data API. See **§15**.

### Component architecture

- `src/routes.js` — route table (lazy campaigns / quiz / sudoku / game detail)
- `src/components/**` — shared UI (shell, home, profile, subscription, modals)
- `src/pages/**` — home tabs, campaigns, quiz engines, sudoku, privacy
- Soft tabs on `/` via `activeBottom` (not separate routes)

### State management

React Context (`dataContext` in `App.js`) + AppShell outlet context + component `useState` + `localStorage` / `sessionStorage`. No Redux/Zustand. See **§10**.

### API / service layer

- Shared axios helpers: `src/services/`
- Inline axios in login, campaigns, quiz submit, shell
- Base URL + portal: `src/App.js`
- Activity log + rules URLs: `src/api.config.js` (hardcoded CMS host)

### Utility / helper structure

`src/helper/` — analytics, storage-adjacent helpers, crypto, SEO pixels, notifications, MSISDN validation.

### Shared components

Navbar, Bottombar, Sidebar, OpeningLoader, and a large modal set mounted in `AppShell`.

### Hooks

**No `src/hooks` directory.** No custom hooks found. Behavior lives in components, context, and helper functions.

### Context providers

Single provider: `dataContext.Provider` wrapping the app in `src/App.js`.

### Styling architecture

See **§16**.

### Asset management

Static files in `public/`; bundled images/avatars under `src/assets/`; fonts via `@font-face` in `public/index.html` from `public/fonts/`. See **§18**.

### Middleware / proxy

**Not applicable** (CRA SPA; no Next.js middleware). Service worker: `public/sw.js`.

---

## 4. Project Structure

| Path | Purpose |
| ---- | ------- |
| `src/App.js` | Context, portal, baseUrl, GA, SEO, router |
| `src/routes.js` | React Router route table |
| `src/index.js` | CRA entry + Bootstrap + HelmetProvider |
| `src/api.config.js` | Activity log + rules URL (hardcoded CMS) |
| `src/components/` | Shell, home, profile, subscription, modals, nav |
| `src/pages/` | HomePageV3, GameDetail, Quiz, Sudoku, Campaigns, Privacy, NotFound |
| `src/services/` | Axios API wrappers + notification-popup |
| `src/helper/` | Analytics, crypto, MSISDN, notifications |
| `src/assets/` | Avatars, fakeData (`fakeRules`), CSS tokens, sounds, images |
| `src/DevToolsChecker/` | Client DevTools detection wrapper |
| `public/` | Banners, fonts, audio, PWA, sitemap, robots, SW |
| `scripts/obfuscate-build.js` | Postbuild JS obfuscation |
| `package.json` | Scripts and dependencies |
| `README.md` | **Stale Create React App template** (does not match product docs) |

### Particularly important files

| File | Why it matters |
| ---- | -------------- |
| `src/App.js` | Fonts/SEO/GA setup, `portal`, `baseUrl`, `dataContext`, fake events |
| `src/components/AppShell/AppShell.jsx` | Profile fetch, payment return handling, chrome, modals |
| `src/pages/HomePageV3/HomePageV3.js` | Soft-tab body switcher |
| `src/pages/QuizPage/QuizPage.js` | Access control + game body routing by `eventId` |
| `src/pages/GameDetailPage/gameConfig.js` | Event IDs, subscribe flags, Sudoku locks |
| `src/services/fetchSubscriptionUrl.js` | bKash subscription checkout |
| `src/helper/metaPixel.js` | Prices, checkout stash, Purchase gating |
| `src/assets/fakeData/fakeRules.js` | Event catalog used by home/UI (`fetchEvents` disabled) |
| `src/assets/constant/eventId.js` | Canonical event IDs |
| `src/api.config.js` | Activity log + rules URLs |

---

## 5. Main Features

### 5.1 Home / game catalog

- **What:** Welcome/status card, four game cards (Wordly, Spelling Bee, Memory Match, Sudoku), promotional banners, playing history, cross-promo carousel.
- **User flow:** Open `/` → (optional login) → tap game → login / subscribe / language or difficulty modal / navigate to `/game/*` or play routes.
- **Components:** `BannerPart3`, `PlayerStatusCard`, `QuizChallenges`, `PromotionalBanner`, `PlayingHistory`.
- **State:** `playerData`, `quizClickHandlerInLogin`, `events` (static `fakeRules`).
- **APIs:** Profile already loaded by shell; extra profile summary from `profileSummeryOneApi`.
- **Files:** `src/pages/HomePageV3/HomePageV3.js`, `src/components/BannerPart3/`.

### 5.2 Login

- **What:** 11-digit BD mobile (`01[3-9]…`) → CMS login → token + MSISDN stored. **No OTP UI in active flows.**
- **User flow:** Protected action → `LoginModal` → submit → profile fetch. Optional post-login subscribe if `sessionStorage.login_ServiceType` set.
- **State:** `token`, `playerData`, `showLoginModal`; `localStorage.AuthToken`, `user_msisdn`.
- **API:** `POST /api/login/`.
- **Files:** `src/components/LoginModal/LoginModal.js`. Campaign variants: `LoginModalCampaign*`, inline login in `CampaignFullscreen`.

### 5.3 Subscription (recurring bKash)

- **What:** Subscribe to Wordly / MemoryMatch / SpellingBee / SudokuEasy|Medium|Hard|Expert.
- **User flow:** Subscribe CTA → `fetchSubscriptionUrl` → `window.location.replace(redirectURL)` → bKash → return with `?status=` → success/error modal.
- **Prices in UI:** Wordly ৳30, Memory Match ৳30, Spelling Bee ৳40, Sudoku ৳20 / ৳25 / ৳30 / ৳35 (7 days). Same numbers in `metaPixel.js` `SERVICE_PRICE`.
- **APIs:** `POST /wordly/subscription/create/`, profile refresh, `GET /paymentHistotyApi/`.
- **Files:** `src/components/Subscription/`, `src/services/fetchSubscriptionUrl.js`, `src/services/fetchSubscriptionUrlByEventId.js`.

### 5.4 Game play

| Game | Event IDs | Play entry | Active engine |
| ---- | --------- | ---------- | ------------- |
| Wordly English / Bangla | 67 / 79 | `/quiz/?eventId=` | `QuestionBodyBoishakh` + `MixUp.jsx` |
| Spelling Bee | 134 | `/quiz/?eventId=134` | `QuestionBodySpelling` |
| Memory Match | 151 | `/quiz/?eventId=151` or `/memory-match-game/` | `QuestionBodyMemoryMatch` |
| Sudoku tiers | 152–155 | `/sudoku-play` | `SudokuPlay.jsx` |

- **User flow:** Must be logged in and subscribed (flags per service) → play → mid-round `quizplay_record` → encrypted `quizplay_result_submit` → result UI.
- **State:** Question/puzzle state, score refs, elapsed time, `sessionStorage` quiz scores / difficulty.
- **APIs:** questions (Wordly/Spelling), client-generated puzzles (Memory/Sudoku), `quizplay_record`, encrypted `quizplay_result_submit`, Memory also `POST /api/participant/memorymatch`, playing history, sudoku tiers.
- **Files:** `src/pages/QuizPage/`, `src/pages/SudokuPlay/`. **Legacy `QuestionBody.js` is not used** by `QuizPage.js`.

### 5.5 Leaderboard & winners

- **What:** Soft tabs **স্কোরবোর্ড** / **উইনারস**; modal lists ranks + current user (daily/weekly, per game).
- **APIs:** `/api/leaderboard/`, memorymatch leaderboard, weekly/top/daily winner money APIs, user leaderboard, Wordly weekly winner endpoint.
- **Files:** `NewLeaderboard.jsx`, `NewWinnerList.jsx`, `NewLeaderboardModal.jsx`, `src/services/fetchLeaderboardByLeaderboarName.js`.
- **Legacy:** `src/components/Leaderboard/*` still exists but is **not imported** by `HomePageV3`.

### 5.6 Profile

- **What:** Avatar, scores, badges (Memory/Sudoku), subscriptions, referral history, play history. Edit name/avatar.
- **Auth UI:** If no `playerData.id`, opens login modal (route itself is not router-guarded).
- **APIs:** `user_leaderboard`, `participantProfileEdit`, `weeklyRefRecord`, `sudokuTiers`.
- **Files:** `src/components/Profile/`, `ProfileEditModal.js`.

### 5.7 Referral

- **What:** Share `https://wordly.quizard.live/?refer_code={playerData.code}`. Redeem via `RedeemModal` / `submitRedeemCode` (`PUT /api/redeemedCode/`).
- **Files:** `src/components/Referral/`, `src/helper/submitRedeemCode.js`, `RedeemModal`.

### 5.8 Campaign landings

| Route | View actually mounted | Behavior (confirmed) |
| ----- | --------------------- | -------------------- |
| `/campaign/` | `CampaignOnlyLoginDiv` (#1) | Login-only landing; requires `qcid` |
| `/campaign2/` | `CampaignFullscreen` Wordly (3s login reveal) | Login then subscribe |
| `/campaign3/` | `CampaignFullscreen` Wordly | Login then subscribe; root `?qcid=62` redirects here |
| `/campaign4/` | `Campaign2` | Campaign2 UI |
| `/campaign5/` | `Campaign` MemoryMatch | CDN banner; login then subscribe |
| `/campaign6/` | `CampaignFullscreen` Wordly | Login then subscribe |
| `/campaign7/` | `CampaignFullscreen` SpellingBee | CDN banner; login then subscribe |
| `/campaign8/` | `CampaignFullscreen` SudokuExpert | Login then subscribe |
| `/campaign9/` | `Campaign9` | Splash then redirect home keeping `qcid` |

Campaigns typically clear token, stash `qcid` → `sessionStorage.cid`, log activity, then login → often immediate subscription create.

### 5.9 Campaign payment pairing (throwaway MSISDN)

**Not found in codebase** — no `isRandomUser` / `ProfileAddModal` / `get-payer-user` / `update-link-user` pairing flow like Quizard. Campaign users log in with a real MSISDN (or campaign-supplied login) before checkout.

### 5.10 Help / legal / other services

- Help & feedback: Google Form POST (`FeedbackModal`, `ContactModal`).
- Terms / privacy: `TCModal`, `/privacy-policy` → `PrivacyPolicy`.
- Other services: static carousel to Quizard / Arcade Rush (`Category` / carousel banner).
- Rewards: `RewardsModal`.

### 5.11 PWA & notifications

- `public/manifest.json`; SW registered from `public/index.html` (`public/sw.js`).
- `notificationHandler` uses Notification API + service worker; triggered from AppShell after profile load.
- `PwaInstallTracker` logs install available / success via activity log.

---

## 6. UI / UX Implementation

### Main screens

| Screen | Route / soft tab | Primary component |
| ------ | ---------------- | ----------------- |
| Home | `/` (`activeBottom=home`) | `BannerPart3` |
| Game detail | `/game/wordly` etc. | `GameDetailPage` |
| Quiz (Wordly/Spelling/Memory) | `/quiz/?eventId=` | `QuizPage` + body variants |
| Memory (standalone) | `/memory-match-game/` | `QuestionBodyMemoryMatch` |
| Sudoku | `/sudoku-play` | `SudokuPlay` |
| Leaderboard | soft `leader` | `NewLeaderboard` |
| Winners | soft `winner` | `NewWinnerList` |
| Profile | soft `profile` | `Profile` |
| Referral | soft `referral` | `Referral` |
| Subscription | soft `subscription` | `Subscription` |
| Rewards | soft `rewards` | `RewardsModal` |
| Help | soft `help` | `ContactModal` |
| Terms | soft `tc` | `TCModal` |
| Privacy | `/privacy-policy` | `PrivacyPolicy` |
| Other services | soft `category` | `Category` (weakly wired — see §21) |
| Result | soft `result` | `ResultPage` |
| 404 | unmatched under shell | `NotFound` |

Chrome: **Navbar** (hamburger + logo) and **Bottombar** (Home, Tournaments→QuizSelectModal, Leaderboard, Winner, Profile).

### Responsive / mobile / desktop

- App column: `max-width: 430px`, centered (`App.css`).
- Navbar/bottom bar fixed, `max-width: 430px`, centered.
- Breakpoint `@media (min-width: 470px)` loosens shell width.
- Game screens also use 768 / 600 / 480 breakpoints.
- `user-select: none` globally.
- Designed as a **phone web app**; desktop is a centered phone frame. No separate desktop layout found.

### Modals

Mounted from `AppShell` (many lazy). Includes login, loading, subscription success/error, unsubscribe, redeem, T&C, contact/feedback, rewards, game/difficulty/quiz select, Spelling info, referral policy.

### Forms

Login (tel), profile edit (name + avatar/image), redeem code, unsubscribe reason, feedback/help (rating + Google Form).

### Loading / error / empty

- `OpeningLoader` during profile fetch / lazy route fallbacks.
- `LoadingModal` during checkout redirect.
- Login button spinner; invalid number outline.
- Invalid token → clear storage and empty `playerData`.
- Leaderboard / winner modal spinner / empty copy.
- Quiz without valid access: redirect home / block round modal.

### Interactive elements

Wordly tile drag (jQuery/GSAP), Spelling board, Memory flip cards, Sudoku board + tier locks, timers, Swiper carousel, sidebar motion, GSAP on result, social share buttons, native install prompt (not custom UI).

---

## 7. Authentication / User State

**Frontend-only.** No credentials are stored in the repo (env files hold CRA flags only; gitignored).

### How the frontend identifies the user

1. On mount, `App` reads `localStorage.AuthToken` into `token`.
2. `AppShell` `GET /api/clients/participant_profile_only/?portal=18` with `Authorization: Token {token}`.
3. Profile object becomes `playerData`.
4. `localStorage.user_msisdn` is the last-10-digit MSISDN used at login.

### Storage

| Key | Store | Role |
| --- | ----- | ---- |
| `AuthToken` | localStorage | Session token |
| `user_msisdn` | localStorage | MSISDN (10 digits) |
| `subscription_checkout` | localStorage | `{ serviceType, time }` for success modal / Purchase |
| `devMode` | localStorage | DevTools bypass when `"true"` |
| `cid` | sessionStorage | Campaign `qcid` |
| `refer_code` / `promo_code` | sessionStorage | From URL on boot |
| `login_event_id` / `login_ServiceType` | sessionStorage | Resume play/subscribe after login |
| `memoryMatchDifficulty` / `sudokuDifficulty` | sessionStorage | Difficulty handoff |
| `quizPlay_*` / `played_eventId` | session/local | Result screen scores |

Cookies: **Not used for auth**.

### Login flow

`POST {baseUrl}/api/login/` body `{ msisdn, portal: 18, qcid }`. Optional `?promo=` from `sessionStorage.promo_code`. Response used: `token`, subscription flags (`isSubscribe` / `isSubscribeWordly`, `isSubscribeSpellingBee`, `isSubscribeMemoryMatch`, `isSubscribeSudokuEasy|Medium|Hard|Expert`).

### Logout

`Sidebar`: clear token/MSISDN, `POST /api/logout/` with the old token. (`logoutOperationApi` in services is exported but **unused** by callers.)

### Protected UI / routes

**No React Router auth guard.** Protection is client-side:

- Profile / bottom-bar profile: login modal if `!playerData.id`
- Sidebar `requiresAuth` on Profile / related items
- `/quiz` and Sudoku: redirect `/` unless token + matching subscription
- Campaigns: require `qcid` or navigate away

### Profile fields the frontend uses

`id`, `msisdn`, `name`, `avatar_id`, `avatar_img`, `code`, `isSubscribe` / `isSubscribeWordly`, `isSubscribeSpellingBee`, `isSubscribeMemoryMatch`, `isSubscribeSudokuEasy`, `isSubscribeSudokuMedium`, `isSubscribeSudokuHard`, `isSubscribeSudokuExpert`, `leaderboard` (playing history on home).

---

## 8. Subscription / Payment Frontend Flow

Payment provider in UI/copy: **bKash**. Frontend never talks to bKash APIs; it opens CMS-provided URLs.

```
User
 ↓
Select service (Wordly / MemoryMatch / SpellingBee / Sudoku*)
 ↓
If not logged in → LoginModal (optional login_ServiceType)
 ↓
POST /wordly/subscription/create/  { portal: 18, qcid, service_type, ...URL search params }
 ↓
Store localStorage.subscription_checkout { serviceType, time }
Fire begin_checkout analytics
 ↓
window.location.replace(response.redirectURL)   // bKash
 ↓
Return to wordly.quizard.live with query params
 ↓
status=SUCCEEDED → success UI
status=CANCELLED|FAILED → ErrorSubscriptionModal
 ↓
Profile refetch with status=SUCCEEDED&reference=…
Subscription flags update UI
```

### Subscription UI

- Soft page: `src/components/Subscription/Subscription.jsx` (tabs: status / payment history)
- Cards: `SubscriptionStatus.jsx`
- Also on Profile and game detail / home CTAs

### Pricing found in code

| Service type | Event ID(s) | Price | Period (UI) | Source |
| ------------ | ----------- | ----- | ----------- | ------ |
| Wordly | 67, 79 | 30 BDT | 7 days | `SubscriptionStatus.jsx`, `metaPixel.js` |
| MemoryMatch | 151 | 30 BDT | 7 days | same |
| SpellingBee | 134 | 40 BDT | 7 days | same |
| SudokuEasy (Starter) | 152 | 20 BDT | 7 days | same |
| SudokuMedium (Advanced) | 153 | 25 BDT | 7 days | same |
| SudokuHard (Champion) | 154 | 30 BDT | 7 days | same |
| SudokuExpert (Pro) | 155 | 35 BDT | 7 days | same |

### Payment initiation

- Recurring: `fetchSubscriptionUrl(token, service_type)` or `fetchSubscriptionUrlByEventId(token, eventId)` → `redirectURL`
- Campaigns: login then same subscription create
- Current URL query string is **forwarded** into the create body

### Return query parameters (frontend)

| Param | Handling |
| ----- | -------- |
| `status=SUCCEEDED` | Success modal; GA/activity; profile GET adds `status` + `reference` |
| `status=CANCELLED` or `FAILED` | Error modal; fail analytics |
| `reference` | Passed to profile refresh on success |
| `qcid` | `sessionStorage.cid` |
| `page` | Soft nav (`home`, `profile`, `subscription`, …); stripped after read |
| `refer_code` / `promo_code` | Stashed on boot (`App.js`) |
| `devMode` | written to `localStorage` (DevTools bypass when `"true"`) |

Meta Pixel `Purchase` fires from success modal only when campaign `qcid === 279` and payment history confirms a matching payment (`src/helper/metaPixel.js` / SubscriptionModal).

### Unsubscribe

`RefundModal`: `GET /wordly/subscription/cancel/?portal=18&reason=…&serviceType=…` then `UnSubscriptionModal`.

Reasons: `rulesNotClear`, `questionHard`, `didnotGetPrize`, `otherReason`.

---

## 9. API Integration

**Base URL:** `process.env.REACT_APP_BASE_URL` or `https://cms.quizard.live`  
**Auth header (when required):** `Authorization: Token {AuthToken}`  
**Portal / company:** `18`  
**Note:** `src/api.config.js` hardcodes `https://cms.quizard.live` for activity/rules and **does not** follow `REACT_APP_BASE_URL`.

### API reference (frontend)

| API | Method | Purpose | Used by |
| --- | ------ | ------- | ------- |
| `/api/login/` | POST | Create/login participant; returns token + sub flags | Login, campaigns, Referral |
| `/api/logout/` | POST | Invalidate token | Sidebar (inline) |
| `/api/clients/participant_profile_only/` | GET | Load `playerData` | `AppShell`, `fetchPlayerDataByToken` |
| `/api/rules/` | GET | Event rules | `fetchEvents` — **call site commented out** |
| `/api/questions/` | GET | Question list | Wordly / Spelling bodies |
| `/api/participant/` | POST | Legacy per-answer insert | Unused `QuestionBody.js` only |
| `/api/participant/quizplay_record` | POST | Batch round record | Active game engines |
| `/api/participant/quizplay_result_submit` | POST | Encrypted final score `{ data }` | Active game engines |
| `/api/participant/memorymatch` | POST | Memory-specific encrypted submit | `QuestionBodyMemoryMatch` |
| `/api/participantProfile/playing_history/` | GET | Rounds played | `QuizPage`, history UI |
| `/api/participantProfile/user_leaderboard/` | GET | User ranks | Profile, BlockRound, leaderboard modal |
| `/api/participantProfile/sudokuTiers/` | GET | Sudoku tier unlock stats | SudokuPlay, GameDetail, badges |
| `/api/participantProfileEdit/` | POST | Name / avatar (multipart) | Profile edit |
| `/api/leaderboard/` | GET | Public leaderboard | Leaderboard services |
| `/api/leaderboard/memorymatch/` | GET | Memory boards | Leaderboard services |
| `/api/redeemedCode/` | PUT | Apply referral code | Redeem helpers/modals |
| `/api/redeemedCode/redeem_details/` | GET | Redeem details | Modal referral history |
| `/api/v1/activity_log/` | POST | Page/event logging | `activitylog.js` |
| `/wordly/subscription/create/` | POST | bKash recurring checkout URL | Subscription + campaigns |
| `/wordly/subscription/cancel/` | GET | Unsubscribe | `RefundModal` |
| `/paymentHistotyApi/` | GET | Payment list | Payment history, purchase pixel gate |
| `/profileSummeryOneApi/` | GET | Extra profile stats | `PlayerStatusCard` |
| `/weeklyRefRecord/` | GET | Referral history | Profile referral list |
| `/money/getWeeklyLeaderboardData/` | GET | Weekly LB | Leaderboard names |
| `/money/topWinnerData/` | GET | Top winners | Winner boards |
| `/money/topSudokuWinnerData/` | GET | Sudoku tops | Winner boards |
| `/money/weeklyWinner/` | GET | Weekly winners | Winner boards |
| `/money/wordlyWeeklyNWinner/` | GET | Wordly weekly winners | Leaderboard fetch |
| `/money/dailyAllWinnerDataAPIView/` | GET | Daily winners (cached ~30 min in session) | Winner boards |
| `/money/getMidWeekLeaderboardData/` | GET | Mid-week push | notification helper |
| `/money/weeklyWinnerByUserNData/` | GET | Last-week winner push | notification helper |
| `/money/getUserDailyQuizExceptWordlyLeaderboardData/` | GET | Cross-promo push | notification helper |
| `/api/wordlyDailyWinner/` etc. | GET | Legacy winners | **Dead** Leaderboard* paths |

### Important APIs (frontend contract)

#### `POST /api/login/`

- **Body:** `{ msisdn, portal: 18, qcid }`
- **Used:** `token`; flags `isSubscribe*`
- **Auth:** none

#### `GET /api/clients/participant_profile_only/?portal=18`

- Optional `&status=SUCCEEDED&reference=`
- **Used:** `playerData` object (see §7)
- **401/fail:** clears token and `playerData`

#### `POST /wordly/subscription/create/`

- **Body:** `{ portal, qcid, service_type, ...current query params }`
- **Used:** `redirectURL`
- **Auth:** Token
- **Side effect:** `begin_checkout` analytics / checkout stash

#### `POST /api/participant/quizplay_result_submit`

- **Body:** `{ data: <AES encrypted JSON> }` (see `cryptoHelper.js`; secret value **not documented here**)
- **Auth:** Token

#### Activity log `POST /api/v1/activity_log/`

- **Body:** `{ msisdn, page_name, source_url, useragent, cid, company: 18 }`
- Unauthenticated; errors only logged

#### Feedback

- Google Forms `formResponse` URL in `FeedbackModal.js` / `ContactModal.js` (`fetch`, `no-cors`). Not the CMS.

---

## 10. State Management

### Global (`dataContext` in `App.js`)

| State | Meaning |
| ----- | ------- |
| `token` / `setToken` | Auth token |
| `playerData` / `setPlayerData` | Profile |
| `events` / `setEvents` | Game catalog; **initialized to `fakeRules`** (`fetchEvents` disabled) |
| `openingLoader` / `setOpeningLoader` | Full-screen loader |
| `extraData` / `setExtraData` | Profile summary API |
| `activeLeaderboardName` / `setActiveLeaderboardName` | Which board the modal shows |
| `showLoadingModal` / `setShowLoadingModal` | Checkout loading |

Constants on context module: `portal = 18`, `baseUrl`.

### AppShell outlet context

Modal visibility flags, `activeBottom`, `quizClickHandlerInLogin`, `handleSubscriptionById`, `toggleToUpdate`, and related setters — consumed by `HomePageV3` and children.

### Local React state

Used per page (tabs, puzzles, form fields, checkout spinners). No global store besides context.

### localStorage (non-secret keys)

`AuthToken`, `user_msisdn`, `subscription_checkout`, `devMode`, `banner_view_stats`, `quizPlay_lastActiveTime`, `pwa_install_success_logged`.

### sessionStorage

`cid`, `refer_code`, `promo_code`, `login_event_id`, `login_ServiceType`, `pixel_service_type`, `memoryMatchDifficulty`, `sudokuDifficulty`, `leaderEventId`, `quizPlay_*`, `played_eventId`, `dailyWinnerData`, `pushNotification`, `purchase_fired_*`, `pwa_install_available_logged`, `banner_shown_session`.

### Cookies

Not used by application JS.

---

## 11. Analytics & Tracking

Implemented in `src/App.js`, `public/index.html`, and helpers. **Do not treat public pixel/container IDs as secrets; they are already in client HTML.**

| System | Implementation |
| ------ | -------------- |
| GA4 (`react-ga4`) | Dual init in `App.js`: `G-8SG55SEL72`, `G-03H78PMM88` |
| gtag in `index.html` | **Commented** (`G-CRSTC3TC4D`) |
| GTM | **Not found in codebase** |
| Meta Pixel | Inline `fbq` init (three IDs) in `index.html`; `metaPixel.js`; SPA PageView via router subscribe |
| CleverTap | **Stub only** (`clevertapFunction.js`) |
| Firebase | **Installed unused** |
| CMS activity log | `activitylog.js` |
| PWA install | `PwaInstallTracker` → activity log |

### Events found

| Event | Trigger | Implementation |
| ----- | ------- | -------------- |
| GA `analyticEvent(category, action)` | login, home, profile, subscription success/fail, modals, PWA | `gaEvent.js` |
| GA `logEvent(name, params)` | `begin_checkout`, `view_subscription`, `start_puzzle`, `complete_puzzle`, `sudoku-view`, tier-locked views, referral/payment views | `gaEvent.js` |
| Meta `PageView` | Load + client navigations | `index.html` + `pixelPageView` |
| Meta `Lead` | Successful login | login / campaigns |
| Meta `Purchase` | Success modal when `qcid === 279` + payment confirmed | SubscriptionModal / `metaPixel.js` |
| Activity `page_name` strings | Many screens/clicks | `activitylog.js` |
| `landing` | App boot | `App.js` |
| `pwa_install_available` / `pwa_install_success` | Install prompt / installed | `PwaInstallTracker.js` |
| `devtools-detected` | DevTools timing check | `DevToolsProtector.jsx` |

CleverTap event names exist as stubs only (`CheckIn-Profile`, `CompletePlay-EnglishWordly`, etc.).

---

## 12. Environment Variables & Configuration

`.env` / `.env.production` exist locally and are **gitignored**. No `.env.example` is committed.

| Variable | Purpose | Used in |
| -------- | ------- | ------- |
| `REACT_APP_BASE_URL` | CMS origin. Fallback `https://cms.quizard.live` | `src/App.js` |
| `GENERATE_SOURCEMAP` | CRA sourcemap toggle | `.env` / `.env.production` |
| `HOST` / `PORT` | CRA `npm start` bind | `.env` |
| `BUILD_PATH` | Obfuscation input dir (default `build`) | `scripts/obfuscate-build.js` |

### Other frontend configuration (not env)

| Item | Location |
| ---- | -------- |
| `portal` / company `18` | `App.js` |
| Event IDs 67 / 79 / 134 / 151 / 152–155 | `src/assets/constant/eventId.js`, `gameConfig.js` |
| Legacy Quizard event IDs 34 / 75 / 149 / 150 | Also in `eventId.js` (Wordly product may not use them live) |
| Feature “flags” | Hardcoded UI; `devMode` localStorage bypasses DevTools protector |
| Production hostname | Hardcoded `https://wordly.quizard.live` in SEO/referrals/badges |
| Purchase pixel allowlist | `qcid === 279` |
| Root campaign redirect | `?qcid=62` on `/` → `/campaign3?qcid=62` |

---

## 13. Important Components

### App / dataContext

- **Purpose:** Global app state, GA, SEO, router.
- **State:** See §10.
- **Path:** `src/App.js`

### AppShell

- **Purpose:** Nav, bottom bar, profile bootstrap, payment-return modals.
- **Props:** (route outlet parent)
- **API:** profile GET, notification GETs
- **Behavior:** Maps URL `status`; soft `?page=` → `activeBottom`; mounts global modals
- **Used by:** `src/routes.js` path `/`
- **Path:** `src/components/AppShell/AppShell.jsx`

### HomePageV3

- **Purpose:** Soft-tab body for home shell.
- **Path:** `src/pages/HomePageV3/HomePageV3.js`

### BannerPart3

- **Purpose:** Home game catalog body.
- **Path:** `src/components/BannerPart3/BannerPart3.js`

### LoginModal

- **Purpose:** MSISDN login; optional post-login subscribe.
- **API:** `POST /api/login/`, maybe `fetchSubscriptionUrl`
- **Path:** `src/components/LoginModal/LoginModal.js`

### GameDetailPage

- **Purpose:** Per-game marketing/detail + subscribe/play.
- **Props:** `gameKey` (`wordly` \| `spellingBee` \| `memoryMatch` \| `sudoku`)
- **Path:** `src/pages/GameDetailPage/GameDetailPage.jsx`

### QuizPage / play bodies

- **Purpose:** Access gate + Wordly / Spelling / Memory engines.
- **Query:** `eventId`, difficulty via session when needed
- **Path:** `src/pages/QuizPage/QuizPage.js`, `QuestionBodyBoishakh/`, `QuestionBodySpelling/`, `QuestionBodyMemoryMatch/`

### SudokuPlay

- **Purpose:** Sudoku board + tier unlocks.
- **Path:** `src/pages/SudokuPlay/SudokuPlay.jsx`

### Subscription / SubscriptionStatus

- **Purpose:** Plan cards and checkout.
- **API:** `fetchSubscriptionUrl`
- **Path:** `src/components/Subscription/`

### CampaignFullscreen / Campaign / Campaign2 / Campaign9

- **Purpose:** Ads landings → login → often bKash.
- **Paths:** `src/pages/Campaign/`, `src/pages/Campaign2/`

### Sidebar / Navbar / Bottombar

- **Paths:** `src/components/Sidebar/Sidebar.js`, `Navbar/Navbar.js`, `Bottombar/Bottombar.js`

### NewLeaderboardModal

- **Purpose:** Rank list for selected board name.
- **API:** `fetchLeaderboardByLeaderboarName`, `fetchLeaderboardForIndividual`
- **Path:** under `src/components/Modal/` / NewLeaderboard folders

### Profile / ProfileEditModal

- **Paths:** `src/components/Profile/Profile.js`, `src/components/ProfileEditModal/ProfileEditModal.js`

---

## 14. Important Hooks / Utilities

**Custom hooks:** Not found (`src/hooks` does not exist).

| Function | Purpose | Inputs / outputs | Side effects | Used by | Path |
| -------- | ------- | ---------------- | ------------ | ------- | ---- |
| `activityLogSubmission` | CMS page log | `(page_name, msisdn?)` | POST activity_log | Many | `helper/activitylog.js` |
| `analyticEvent` / `logEvent` | GA4 | category/action or event name | ReactGA | Many | `helper/gaEvent.js` |
| `pixelPageView` / Lead / Purchase helpers | Meta | event + params | `fbq` | login/pay | `helper/metaPixel.js` |
| `stashSubscriptionCheckout` | Checkout stash | serviceType | localStorage | checkout | `helper/metaPixel.js` |
| `encryptPayload` | AES-256-CBC encrypt | JS object → Base64 | none | quiz submit | `helper/cryptoHelper.js` |
| `submitRedeemCode` | Redeem referral | code | PUT redeemedCode | redeem UI | `helper/submitRedeemCode.js` |
| `handlePushNotification` / related | Browser notify | copy + URL | Notification API, session | shell | `helper/notificationHandler.js` |
| `setupSecurityEventListeners` | Anti-tamper listeners | — | DOM listeners | App boot | `helper/setupSecurityEventListeners.js` |
| `validateMobileNumber` / `formatMsisdn` | MSISDN helpers | string | none | login | `helper/` |
| `avatarSrc` / image fallbacks | Avatar URL | id/img | none | profile | `helper/` |
| CleverTap stubs | No-op / log | — | console | result/profile | `helper/clevertapFunction.js` |
| `fetchSubscriptionUrl*` | bKash URL | token, service | redirect | subscription | `services/` |
| `fetchEvents` | Would GET `/api/rules/` | — | — | **disabled in App.js** | `services/events.js` |
| `loginUser` | Login wrapper | msisdn | POST login | **exported unused** | `services/authService.js` |

---

## 15. Routing

React Router v6. Soft tabs on `/` are **not** URL path segments (except `?page=` bootstrap).

| Route | Purpose | Component | Authentication |
| ----- | ------- | --------- | -------------- |
| `/` | Home soft tabs | `HomePageV3` | Optional |
| `/game/wordly` | Wordly detail | `GameDetailPage` | Play requires login+sub |
| `/game/spelling-bee` | Spelling Bee detail | same | same |
| `/game/memory-match` | Memory Match detail | same | same |
| `/game/sudoku` | Sudoku detail | same | same |
| `/privacy-policy` | Privacy | `PrivacyPolicy` | None |
| `*` (under shell) | 404 with chrome | `NotFound` | None |
| `/quiz/` | Wordly/Spelling/Memory; needs `?eventId=` | `QuizPage` | Client redirect if unauthorized |
| `/memory-match-game/` | Memory standalone | `QuestionBodyMemoryMatch` | Client gates |
| `/sudoku-play` | Sudoku play | `SudokuPlay` | Client gates |
| `/campaign/` … `/campaign9/` | Ads landings | Campaign* | Login / auto-subscribe; `qcid` required |

**Soft tabs on `/` via `activeBottom` / `?page=`:** `home`, `tournaments`, `leader`, `winner`, `profile`, `category`, `referral`, `rewards`, `subscription`, `help`, `tc`, `result`.

**Special:** `?qcid=62` on `/` → `/campaign3?qcid=62` (`App.js`).

**Chrome:** `AppShell` wraps `/`, `/game/*`, `/privacy-policy`, NotFound. `/quiz`, `/sudoku-play`, `/memory-match-game`, `/campaign*` do not.

This is a **browser-history SPA** (not hash routing).

---

## 16. Styling & Responsive Design

- **Tokens:** `src/assets/css/tokens.css` (brand pink `#e2136e`, purple, radii, text/surface).
- **Global:** `src/index.css`, `src/App.css` (shell max-width 430px).
- **Bootstrap:** imported in `index.js`; modal overrides in `src/assets/css/modal.css`.
- **CSS Modules:** most newer feature folders (`*.module.css`).
- **Plain CSS:** legacy (Sidebar, Profile, MixUp, some games).
- **Fonts:** Anek Bangla, Noto Sans Bengali, LiAdorNoirrit (`public/fonts/` + `@font-face` in `index.html`).
- **Body backdrop:** purple gradient outside the phone column (`index.css`).
- **Breakpoints:** `470px` shell; games often `768` / `600` / `480`.
- **Strategy:** phone-first column, max 430px, desktop = centered phone.
- **Accent:** bKash-adjacent pink (`#e2136e` / related).

---

## 17. Animations & Interactive Behavior

| Kind | Where |
| ---- | ----- |
| Framer Motion sidebar | `Sidebar.js` |
| GSAP + jQuery MixUp tiles | Wordly `MixUp.jsx` / Boishakh body |
| GSAP fireworks | `ResultPage.jsx` |
| CSS flip / pulse | Memory Match |
| CSS shake / slide | Sudoku |
| Swiper | Home / other-services carousels |
| Timers | `use-elapsed-time` in Wordly/Spelling |
| Audio | SFX under `public/` / `src/assets/sound/` |
| Touch / drag | Wordly tiles; Memory flips; Sudoku cells |
| DevTools block | context menu + F12 prevented; redirect to `https://arcaderush.xyz` |
| react-swipeable | Legacy Leaderboard only |

No separate canvas/game engine beyond DOM + GSAP/jQuery for Wordly.

---

## 18. Assets

| Kind | Location | Loading |
| ---- | -------- | ------- |
| Campaign creatives | `public/banners/campaign/` (+ some CDN URLs) | Campaign pages |
| Promo / carousel / game cards | `public/banners/…`, `public/` game assets | Home / category |
| Fonts | `public/fonts/` | `@font-face` in `index.html` |
| Quiz / game SFX | `public/` and `src/assets/sound/` | `new Audio(...)` / imports |
| Avatars | `src/assets/avatar/` | imports / helpers |
| Logos / UI chrome | `src/assets/logo/`, Navbar/Bottombar/Sidebar assets | imports |
| Badges | `public/badge/`, badge-share HTML | result/profile |
| PWA icons | `public/` logos | manifest + HTML |
| Service worker | `public/sw.js` | registered from `index.html` |
| Fake event rules | `src/assets/fakeData/fakeRules.js` | App boot |

Remote images also used (`https://ms.quizard.live/...`, `https://ms.purplepatch.online/...`) in some campaigns/notifications.

---

## 19. Build & Deployment

Verified from `package.json` / `scripts/obfuscate-build.js`.

### Commands (`package.json`)

```bash
npm install
npm start          # react-scripts start (HOST/PORT from .env if set)
npm run build      # react-scripts --openssl-legacy-provider build
                   # then postbuild: node scripts/obfuscate-build.js
npm test           # react-scripts test
```

Dev server: CRA default is typically **3000**. Team local bind (optional): `HOST=127.0.0.1` and `PORT=5500` in `.env`.

### Build output

Default CRA output directory **`build/`**. Postbuild obfuscates `build/static/js/*.js` with `javascript-obfuscator`.

### Environment

Set `REACT_APP_BASE_URL` at build time if CMS is not `https://cms.quizard.live`. Remember `api.config.js` will still point activity/rules at the hardcoded CMS host unless edited.

### Deployment-related files in repo

| File | Content |
| ---- | ------- |
| `scripts/obfuscate-build.js` | Postbuild obfuscation |
| **Dockerfile / docker-compose / `.github/workflows` / nginx / PM2 / `planning.md`** | **Not found in codebase** |

Deploy is external to this repo. Known production path: `/home/reactjs/wordly/` → `npm run build`. Branch/process for production: **Needs confirmation** (`live/main` is the documented working branch; `deploy/production` / `deploy/test` also exist on origin).

---

## 20. Git / Development Workflow

**Remote:** `origin` → `purplepatch-online/Wordly` (`git@github-dev:purplepatch-online/Wordly.git`).

**Working branch:** `live/main` (tracks `origin/live/main`). No branching strategy is documented in the repo. Other remotes include `deploy/production`, `deploy/test`, and various `feature/` / `test/` / `new_ui/` branches.

---

## 21. Known Issues

Only items confirmed in source or existing docs.

| Issue | Description | Location | Status |
| ----- | ----------- | -------- | ------ |
| Stale README | Stock CRA docs; no Wordly/deploy/env guide | `README.md` | Confirmed outdated |
| Dual API bases | `App.js` `baseUrl` follows env; `api.config.js` hardcodes CMS | `App.js`, `api.config.js` | Confirmed mismatch |
| Events from fake data | `fetchEvents` commented; always `fakeRules` | `App.js` | Confirmed |
| `firebase` unused | Listed in dependencies, no imports | `package.json` | Confirmed unused |
| `uuid` / `dotenv` unused | Listed, no app usage | `package.json` | Confirmed unused |
| CleverTap stub | Helpers log only; SDK commented | `clevertapFunction.js` | Confirmed unused |
| `loginUser` unused | Exported; LoginModal uses inline axios | `authService.js` | Confirmed unused |
| `logoutOperationApi` unused | Sidebar posts logout inline | `logoutOperation.js` | Confirmed unused |
| Legacy Leaderboard unused | `/` uses `NewLeaderboard`; old folder not imported | `src/components/Leaderboard/` | Confirmed unused |
| Legacy `QuestionBody.js` unused | QuizPage uses Boishakh/Spelling/Memory | `pages/QuizPage/QuestionBody/` | Confirmed unused |
| Tournaments tab remapped | Bottombar opens `QuizSelectModal` instead of Services tab | `Bottombar.js` | Confirmed |
| Category tab weakly wired | `activeBottom === "category"` not set from nav | `HomePageV3`, Bottombar | Confirmed |
| Profile `quizClickHandler` | HomePageV3 does not pass prop expected by Profile play-again | `HomePageV3.js`, `Profile.js` | Confirmed gap |
| Subscribe flag inconsistency | Shell may check `isSubscribe`; gameConfig prefers `isSubscribeWordly \|\| isSubscribe` | AppShell / gameConfig | Confirmed risk |
| SpellingBee plan copy | Features text may say WORDLY rounds for Spelling Bee card | `SubscriptionStatus.jsx` | Confirmed copy bug |
| Opening feedback banner disabled | Function returns immediately | `AppShell.jsx` | Confirmed disabled |
| Notification popup path early-return | Opening popup path short-circuits | `AppShell.jsx` | Confirmed disabled |
| Typo API kept | `paymentHistotyApi` (backend contract) | Payment history service | Confirmed naming |
| Package name drift | npm `mixup-bkash-react` vs product Wordly | `package.json` | Confirmed |
| Crypto key in client | Must match Django; value omitted here | `cryptoHelper.js` | Confirmed (secret) |
| Hardcoded MSISDN allowlist | Specific numbers skip round block | `QuizPage.js` | Confirmed (values omitted) |

---

## 22. Pending Work

Only from comments / unused / incomplete code — **not a product roadmap**.

| Item | Evidence |
| ---- | -------- |
| Re-enable live `fetchEvents` | Commented block in `App.js` |
| Re-enable opening feedback banner | Early `return` in AppShell popup function |
| Wire or delete legacy Leaderboard / QuestionBody / RotatingBox | Present, not imported by current home |
| Finish CleverTap or remove stubs | Stub helpers + commented SDK |
| Align `api.config.js` with `REACT_APP_BASE_URL` | Hardcoded host |
| Fix Profile play-again prop wiring | Missing `quizClickHandler` from HomePageV3 |
| Align Wordly subscribe flag checks | `isSubscribe` vs `isSubscribeWordly` |
| Fix SpellingBee subscription feature copy | Says WORDLY in features |
| Replace CRA `README.md` | Does not describe this app |
| Tokenize remaining game-screen colors | `tokens.css` notes unfinished game tokenization |

---

## 23. Troubleshooting

| Symptom | Cause | Solution | Relevant file |
| ------- | ----- | -------- | ------------- |
| Activity log still hits production CMS after env change | `api.config.js` hardcoded | Edit `newBaseApi` or unify with `baseUrl` | `api.config.js` |
| Wrong / empty game rules | Still on `fakeRules` | Refresh `fakeRules` or re-enable `fetchEvents` | `App.js` |
| Login OK but Wordly play blocked | `isSubscribe` vs `isSubscribeWordly` mismatch | Check profile flags vs gameConfig | `gameConfig.js`, AppShell |
| Campaign instant redirect home | Missing `?qcid=` | Add campaign query param | Campaign pages |
| Subscribe button does nothing visible | Missing `redirectURL` | Check network `/wordly/subscription/create/`; loading modal may stick | `fetchSubscriptionUrl.js` |
| Success modal / Purchase missing | Checkout stash missing or `qcid !== 279` | Stash before redirect; check qcid | `metaPixel.js`, SubscriptionModal |
| DevTools redirects away | Protector | `?devMode=true` once (sets `localStorage.devMode`) | `DevToolsProtector.jsx` |
| Build fails on OpenSSL | Node OpenSSL 3 | Use `npm run build` (already passes legacy provider) | `package.json` |
| Postbuild “No JS files” | Build failed or wrong `BUILD_PATH` | Ensure `build/static/js` exists | `obfuscate-build.js` |
| Profile “play again” dead | `quizClickHandler` not passed | Wire prop from HomePageV3 | `Profile.js` |
| Tournaments tab doesn’t show Services | Opens QuizSelectModal by design | Use soft tab or change Bottombar | `Bottombar.js` |
| Memory/Sudoku submit 400 | Encrypt key mismatch with backend | Align `PAYLOAD_ENCRYPT_SECRET_KEY` | `cryptoHelper.js` |
| Analytics empty | Adblock / GA not loaded | Helpers no-op if GA/fbq missing | `gaEvent.js`, `metaPixel.js` |

---

## 24. Frontend Maintenance Guide

**Before changing components**  
Prefer CSS modules and existing modal patterns. Home events come from `fakeRules`, not live `/api/rules/` (except if re-enabled). Keep shell max-width 430px and bottom/nav padding.

**API integration**  
Use `baseUrl` + `portal`. Auth header is `Token`, not `Bearer`. Forward current query string on checkout POSTs. If changing CMS host for local/staging, update **both** `App.js` and `api.config.js`.

**Subscription UI**  
Keep prices in `SubscriptionStatus.jsx` and `metaPixel.js` `SERVICE_PRICE` in sync. Checkout `service_type` strings must match backend (`Wordly`, `MemoryMatch`, `SpellingBee`, `SudokuEasy`, …).

**Authentication**  
Never log tokens. Clearing `AuthToken` must clear dependent UI state. There is no throwaway-MSISDN pairing path in this app.

**Analytics**  
GA via `react-ga4`; Meta via `metaPixel.js`. Purchase is qcid-gated (`279`). Do not treat CleverTap stubs as live.

**Routing**  
Add shell children under `AppShell` in `routes.js`. Keep campaign routes outside shell. Update `public/sitemap.xml` / robots for public URLs when adding landings.

**Styling**  
Stay within 430px column. Prefer `tokens.css` variables for new UI.

**Configuration**  
Prefer `REACT_APP_BASE_URL` for CMS. Do not commit secrets. Payload encryption key lives in `cryptoHelper.js` and **must match Django** `PAYLOAD_ENCRYPT_SECRET_KEY` (value not recorded in this document).

**Game scoring**  
Do not switch away from encrypted `quizplay_result_submit` / memorymatch without backend agreement.

**Build**  
Production builds run obfuscation automatically (`postbuild`). Expect harder stack traces in production.

---

## 25. Handover Checklist

### Source Code

- [ ] Repository access (`purplepatch-online/Wordly`)
- [ ] Correct branch identified `live/main`
- [ ] Local development verified (`npm install`, `npm start`)

### Frontend

- [ ] Architecture understood (CRA + React Router + dataContext + AppShell)
- [ ] Main components identified (§13)
- [ ] API integration documented (§9)
- [ ] Authentication documented (§7)
- [ ] Subscription/payment flow documented (§8)
- [ ] Analytics documented (§11)
- [ ] Environment variables documented (§12)
- [ ] Build process documented (§19)

### Deployment

- [ ] Production build process documented (`npm run build` + postbuild obfuscation)
- [ ] Production server path known (`/home/reactjs/wordly/` → `npm run build`)
- [ ] Domain documented in code: `https://wordly.quizard.live`

### External Services

- [ ] Payment integration (bKash via CMS redirect URLs)
- [ ] Analytics (GA4, Meta Pixel, activity log)
- [ ] Third-party APIs (CMS, Google Forms feedback, partner game URLs)
- [ ] Other external dependencies (PWA/service worker)

### Outstanding Work

- [ ] Known issues reviewed (§21)
- [ ] Pending tasks reviewed (§22)

---

## 26. Quick Start for the Next Developer

1. **Clone** `purplepatch-online/Wordly`.
2. **Install:** `npm install`
3. **Configure:** create `.env` / `.env.local` if needed with `REACT_APP_BASE_URL` (optional; defaults to `https://cms.quizard.live`). Do not commit secrets. Note `api.config.js` still hardcodes CMS for activity/rules.
4. **Start:** `npm start` → typically [http://localhost:3000](http://localhost:3000) (or `PORT` from `.env`).
5. **Structure:** `src/routes.js` routes, `src/components` UI, `src/pages` games/campaigns, `src/App.js` global state, `src/services` APIs.
6. **Important UI:** `AppShell`, `HomePageV3`, `BannerPart3`, `LoginModal`, `GameDetailPage`, `QuizPage` bodies, `SudokuPlay`, `SubscriptionStatus`, campaign views.
7. **APIs:** axios to CMS; header `Authorization: Token …`; portal `18`.
8. **Auth:** `localStorage.AuthToken` + `user_msisdn`; profile GET on token.
9. **Payment:** `POST /wordly/subscription/create/` → `redirectURL` → bKash → `?status=SUCCEEDED|FAILED|CANCELLED`.
10. **Build:** `npm run build` (includes JS obfuscation postbuild). Confirm production deploy branch/process with the team — **not documented in this repo**.

---

*Generated from repository source. If a behavior is not listed here, treat it as **Not found in codebase** until verified.*
