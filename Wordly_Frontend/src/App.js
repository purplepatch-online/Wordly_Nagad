import "./App.css";
import "./services/http";
import { createBrowserRouter, RouterProvider } from "react-router-dom";
import { createContext, useEffect, useState } from "react";
import ReactGA from "react-ga4";
import { routes } from "./routes";
import { activityLogSubmission, setupSecurityEventListeners, pixelPageView, captureTikTokClickId, tiktokPageView } from "./helper";
import { fetchEvents } from "./services";
import OpeningLoader from "./components/OpeningLoader/OpeningLoader";
import PwaInstallTracker from "./components/PwaInstallTracker/PwaInstallTracker";
import DevToolsProtector from "./DevToolsChecker/DevToolsProtector";
import { Helmet } from "react-helmet-async";
import { fakeRules } from "./assets/fakeData/fakeRules";
import { captureCampaignAttribution } from "./helper/campaignAttribution";
import OtpGate from "./components/OtpGate/OtpGate";

export const baseUrl = process.env.REACT_APP_BASE_URL || 'https://newbackend.quizard.live';
export const portal = 18;
export const dataContext = createContext();



function App() {
  const [token, setToken] = useState(localStorage.getItem("AuthToken") || "");
  const [playerData, setPlayerData] = useState({});
  const [events, setEvents] = useState([]);
  const [openingLoader, setOpeningLoader] = useState(false);
  const [extraData, setExtraData] = useState([]);
  const [activeLeaderboardName, setActiveLeaderboardName] = useState('leaderboard_daily');
  const [showLoadingModal, setShowLoadingModal] = useState(false);
  useEffect(() => {
    const onRequestError = event => {
      setOpeningLoader(false);
      setShowLoadingModal(false);
    };
    window.addEventListener('wordly-request-error', onRequestError);
    return () => window.removeEventListener('wordly-request-error', onRequestError);
  }, []);
  const [router] = useState(() => createBrowserRouter(routes));

  // Fire a Meta Pixel PageView on every client-side route change.
  // The initial PageView is already fired by the loader in index.html.
  useEffect(() => {
    let prev = window.location.pathname + window.location.search;
    const unsub = router.subscribe((state) => {
      const next = state.location.pathname + state.location.search;
      if (next !== prev) {
        prev = next;
        pixelPageView();
        tiktokPageView();
      }
    });
    return unsub;
  }, [router]);


  useEffect(() => {
    // Handle refer code
    const url = new URL(window.location.href);
    captureCampaignAttribution(url.search);
    captureTikTokClickId();

    // Redirect qcid=62 from root to campaign3
    if (url.searchParams.get("qcid") === "62" && url.pathname === "/") {
      window.location.replace("/campaign3?qcid=62");
      return;
    }

    let referCode = url.searchParams.get("refer_code");
    if (referCode) { sessionStorage.setItem('refer_code', referCode) }
    let promoCode = url.searchParams.get("promo_code");
    if (promoCode) { sessionStorage.setItem('promo_code', promoCode) }
    let devMode = url.searchParams.get("devMode");
    if (devMode) { localStorage.setItem('devMode', devMode) }

    // Get events - (rules table in DB)
    // const getEvents = async () => {
    //   const eventsData = await fetchEvents();
    //   setEvents(eventsData);
    // };
    function getEvents() {
      setEvents(fakeRules);
    }
    getEvents();

    // Setup security
    setupSecurityEventListeners();

    // Log activity
    activityLogSubmission("landing", localStorage.getItem('user_msisdn') || null);
  }, []);
  // Initialize GA
  useEffect(() => { ReactGA.initialize([
    {
      trackingId: "G-8SG55SEL72",
    },
    {
      trackingId: "G-03H78PMM88",
    },
  ]); }, []);
  const structuredData = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": "Wordly Games",
    "alternateName": "ওয়ার্ডলি গেমস",
    "url": "https://wordly.quizard.live",
    "description": "Play Wordly, Spelling Bee, Memory Match and Sudoku online. বাংলা ও ইংরেজি brain training puzzle games.",
    "inLanguage": ["en", "bn"]
  };

  const gameSchema = {
    "@context": "https://schema.org",
    "@type": "Game",
    "name": "Wordly Games - Brain Puzzle Platform",
    "url": "https://wordly.quizard.live",
    "genre": "Puzzle Game",
    "description": "Free online Wordly, Spelling Bee, Memory Match and Sudoku games in Bangla and English."
  };

  const faqSchema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
      {
        "@type": "Question",
        "name": "Wordly কি?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Wordly হলো বাংলা ও ইংরেজি অক্ষর shuffle করে শব্দ বানানোর brain game।"
        }
      },
      {
        "@type": "Question",
        "name": "What is Spelling Bee game?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Spelling Bee is a word puzzle where players create words using seven letters."
        }
      },
      {
        "@type": "Question",
        "name": "Memory Match কিভাবে খেলতে হয়?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Memory Match এ image card মনে রেখে matching করতে হয়।"
        }
      },
      {
        "@type": "Question",
        "name": "Sudoku কি brain training এর জন্য ভালো?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "হ্যাঁ, Sudoku logical thinking এবং focus বাড়ায়।"
        }
      }
    ]
  };

  return (<>
    <Helmet>

      {/* BASIC SEO */}
      <title>
        Wordly Games | বাংলা ও ইংরেজি Word Game, Spelling Bee, Memory Match ও Sudoku Online
      </title>

      <meta
        name="description"
        content="Play Wordly, Spelling Bee, Memory Match এবং Sudoku online. বাংলা ও ইংরেজি free brain training puzzle games for Bangladesh players."
      />

      <meta
        name="keywords"
        content="
          wordly game bangla,
          bangla brain game online,
          spelling bee online বাংলা,
          memory match game bangladesh,
          sudoku online bangla,
          shuffle letters word game,
          online puzzle game bangladesh,
          brain training game free,
          বাংলা শব্দ গেম,
          মেমোরি ম্যাচ গেম,
          সুডোকু অনলাইন,
          logic puzzle bangladesh
          "
      />

      <meta name="robots" content="index, follow" />
      <link rel="canonical" href="https://wordly.quizard.live/" />

      {/* OPEN GRAPH */}
      <meta property="og:type" content="website" />
      <meta property="og:title" content="Wordly Games | Bangla Brain Puzzle Platform" />
      <meta property="og:description" content="Play Wordly, Spelling Bee, Memory Match and Sudoku online. বাংলা ও ইংরেজি brain games এক জায়গায়।" />
      <meta property="og:url" content="https://wordly.quizard.live/" />
      <meta property="og:site_name" content="Wordly Games" />

      {/* TWITTER */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content="Wordly Games Online Puzzle Platform" />
      <meta name="twitter:description" content="Play brain training games in Bangla & English." />

      {/* LANGUAGE */}
      <html lang="bn" />

      {/* STRUCTURED DATA */}
      <script type="application/ld+json">
        {JSON.stringify(structuredData)}
      </script>

      <script type="application/ld+json">
        {JSON.stringify(gameSchema)}
      </script>

      <script type="application/ld+json">
        {JSON.stringify(faqSchema)}
      </script>

    </Helmet>
    <PwaInstallTracker />
    <DevToolsProtector>
      <div className="App">
        <div className="ppm_quiz_body">
          {openingLoader && <OpeningLoader />}
          <dataContext.Provider
            value={{
              token,
              setToken,
              playerData,
              setPlayerData,
              events,
              setEvents,
              portal,
              extraData, setExtraData,
              setOpeningLoader,
              activeLeaderboardName, setActiveLeaderboardName,
              showLoadingModal, setShowLoadingModal
            }}
          >
            <RouterProvider router={router} />
            <OtpGate />
          </dataContext.Provider>
        </div>
      </div>
    </DevToolsProtector>
  </>
  );
}

export default App;
