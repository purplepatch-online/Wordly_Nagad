import { lazy, Suspense } from "react";
import OpeningLoader from "./components/OpeningLoader/OpeningLoader";
import AppShell from "./components/AppShell/AppShell";
import HomePageV3 from "./pages/HomePageV3/HomePageV3";

const Campaign           = lazy(() => import("./pages/Campaign/Campaign"));
const CampaignFullscreen = lazy(() => import("./pages/Campaign/CampaignFullscreen"));
const CampaignOnlyLoginDiv = lazy(() => import("./pages/Campaign/CampaignOnlyLoginDiv"));
const Campaign9          = lazy(() => import("./pages/Campaign/Campaign9"));
const Campaign2          = lazy(() => import("./pages/Campaign2/Campaign2"));
const QuizPage           = lazy(() => import("./pages/QuizPage/QuizPage"));
const QuestionBodyMemoryMatch = lazy(() => import("./pages/QuizPage/QuestionBodyMemoryMatch/QuestionBodyMemoryMatch"));
const SudokuPlay         = lazy(() => import("./pages/SudokuPlay/SudokuPlay"));
const GameDetailPage     = lazy(() => import("./pages/GameDetailPage/GameDetailPage"));
const PrivacyPolicy      = lazy(() => import("./pages/PrivacyPolicy/PrivacyPolicy"));
const NotFound           = lazy(() => import("./pages/NotFound/NotFound"));
const StatusPage         = lazy(() => import("./pages/Status/StatusPage"));
const PaymentFailedPage  = lazy(() => import("./pages/Status/StatusPage").then(m => ({ default: m.PaymentFailedPage })));
const VerifyOtpPage      = lazy(() => import("./pages/Status/StatusPage").then(m => ({ default: m.VerifyOtpPage })));

export const routes = [
  // Nagad sends the player back here (backend /wordly/nagad/callback). Paths match in any letter case.
  { path: "/Status",              element: <Suspense fallback={<OpeningLoader />}><StatusPage /></Suspense> },
  { path: "/Home/PaymentFailed",  element: <Suspense fallback={<OpeningLoader />}><PaymentFailedPage /></Suspense> },
  { path: "/Account/VerifyOtp",   element: <Suspense fallback={<OpeningLoader />}><VerifyOtpPage /></Suspense> },
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true,               element: <HomePageV3 /> },
      { path: "game/wordly",       element: <Suspense fallback={<OpeningLoader />}><GameDetailPage gameKey="wordly" /></Suspense> },
      { path: "game/spelling-bee", element: <Suspense fallback={<OpeningLoader />}><GameDetailPage gameKey="spellingBee" /></Suspense> },
      { path: "game/memory-match", element: <Suspense fallback={<OpeningLoader />}><GameDetailPage gameKey="memoryMatch" /></Suspense> },
      { path: "game/sudoku",       element: <Suspense fallback={<OpeningLoader />}><GameDetailPage gameKey="sudoku" /></Suspense> },
      { path: "privacy-policy",    element: <Suspense fallback={<OpeningLoader />}><PrivacyPolicy /></Suspense> },
      // Catch-all, and a child of AppShell on purpose: an unknown URL still
      // renders the navbar and bottom bar, so every route stays in reach.
      // Static segments outrank the splat, so the routes above and the
      // top-level /campaign*, /quiz, /sudoku-play entries are unaffected.
      { path: "*",                 element: <Suspense fallback={<OpeningLoader />}><NotFound /></Suspense> },
    ],
  },
  {
    path: "/campaign/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignOnlyLoginDiv campaignNumber={1} /></Suspense>,
  },
  {
    path: "/campaign2/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignFullscreen subscriptionType="Wordly" campaignPageNumber="2" bannerImgSrc="/banners/campaign/camp2_updated.jpeg" loginRevealDelayMs={3000} /></Suspense>,
  },
  {
    path: "/campaign3/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignFullscreen subscriptionType="Wordly" campaignPageNumber="3" bannerImgSrc="/banners/campaign/wordly-camp3.png" /></Suspense>,
  },
  {
    path: "/campaign4/",
    element: <Suspense fallback={<OpeningLoader />}><Campaign2 campaignNumber={4} /></Suspense>,
  },
  {
    path: "/campaign5/",
    element: <Suspense fallback={<OpeningLoader />}><Campaign subscriptionType="MemoryMatch" campaignPageNumber="5" bannerImgSrc="https://ms.quizard.live/bkash-quiz-banner/camp-banner/wordly/memory.jpg" /></Suspense>,
  },
  {
    path: "/campaign6/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignFullscreen subscriptionType="Wordly" campaignPageNumber="6" bannerImgSrc="/banners/campaign/camp6.png" /></Suspense>,
  },
  {
    path: "/campaign7/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignFullscreen subscriptionType="SpellingBee" campaignPageNumber="7" bannerImgSrc="https://ms.quizard.live/bkash-quiz-banner/camp-banner/wordly/spelling.jpg" /></Suspense>,
  },
  {
    path: "/campaign8/",
    element: <Suspense fallback={<OpeningLoader />}><CampaignFullscreen subscriptionType="SudokuExpert" campaignPageNumber="8" bannerImgSrc="/banners/campaign/sudoku-camp8.jpeg" /></Suspense>,
  },
  {
    path: "/campaign9/",
    element: <Suspense fallback={<OpeningLoader />}><Campaign9 campaignPageNumber="9" bannerImgSrc="/banners/campaign/camp9.jpeg" /></Suspense>,
  },
  {
    path: "/quiz/",
    element: <Suspense fallback={<OpeningLoader />}><QuizPage /></Suspense>,
  },
  {
    path: "/memory-match-game/",
    element: <Suspense fallback={<OpeningLoader />}><QuestionBodyMemoryMatch /></Suspense>,
  },
  {
    path: "/sudoku-play",
    element: <Suspense fallback={<OpeningLoader />}><SudokuPlay /></Suspense>,
  },
];
