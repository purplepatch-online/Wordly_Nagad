// Meta (Facebook) Pixel helpers. All calls are guarded so they no-op safely
// when window.fbq is undefined (ad blockers / load failure) and never throw.

export const pixelPageView = () => window.fbq && window.fbq("track", "PageView");

export const pixelTrack = (event, params = {}) =>
  window.fbq && window.fbq("track", event, params);

export const pixelTrackCustom = (event, params = {}) =>
  window.fbq && window.fbq("trackCustom", event, params);

export const pixelLead = (params = {}) => pixelTrack("Lead", params);

export const pixelPurchase = ({ value, currency = "BDT", ...rest }) =>
  pixelTrack("Purchase", { value, currency, ...rest });

// Price map reused for Purchase value + checkout stashing.
// Values mirror the displayed prices in SubscriptionStatus.jsx.
export const SERVICE_PRICE = {
  Wordly: 30,
  SpellingBee: 40,
  MemoryMatch: 30,
  SudokuEasy: 20,
  SudokuMedium: 25,
  SudokuHard: 30,
  SudokuExpert: 35,
};

export const getServicePrice = (serviceType) => SERVICE_PRICE[serviceType] ?? 30;

// Bengali display names per subscription type, shown in the success modal.
export const SERVICE_NAME_BN = {
  Wordly: "ওয়ার্ডলি",
  SpellingBee: "স্পেলিং বি",
  MemoryMatch: "মেমোরি ম্যাচ",
  SudokuEasy: "সুডোকু স্টার্টার",
  SudokuMedium: "সুডোকু অ্যাডভান্সড",
  SudokuHard: "সুডোকু চ্যাম্পিয়ন",
  SudokuExpert: "সুডোকু প্রো",
};

export const getServiceNameBn = (serviceType) => SERVICE_NAME_BN[serviceType] || "";

// Stash the service type + timestamp right before redirecting to the bKash
// subscription page. It survives the external redirect via localStorage so the
// success modal can show the right name and fire Purchase with the right value.
export const stashSubscriptionCheckout = (serviceType) => {
  try {
    localStorage.setItem(
      "subscription_checkout",
      JSON.stringify({ serviceType, time: Date.now() })
    );
  } catch (e) {
    // ignore storage errors (private mode / quota)
  }
};
