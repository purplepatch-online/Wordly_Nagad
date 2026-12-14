const PIXEL_ID = "DAOGVNBC77UCMIGVP4Q0";

const SERVICE_PRICE = {
  Wordly: 30,
  SpellingBee: 40,
  MemoryMatch: 30,
  SudokuEasy: 20,
  SudokuMedium: 25,
  SudokuHard: 30,
  SudokuExpert: 35,
};

const canTrack = () => typeof window !== "undefined" && typeof window.ttq?.track === "function";

export const createTikTokEventId = (prefix = "event") => {
  const randomPart = window.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  return `${prefix}-${randomPart}`;
};

export const getTikTokCommerceProperties = (serviceType, overrides = {}) => {
  const value = SERVICE_PRICE[serviceType] ?? 30;
  return {
    content_id: serviceType,
    content_type: "product",
    content_name: `${serviceType} subscription`,
    price: value,
    num_items: 1,
    quantity: 1,
    value,
    currency: "BDT",
    ...overrides,
  };
};

export const tiktokPageView = () => {
  if (typeof window !== "undefined" && typeof window.ttq?.page === "function") window.ttq.page();
};

export const tiktokTrack = (event, properties = {}, eventId) => {
  if (!canTrack()) return;
  window.ttq.track(event, properties, eventId ? { event_id: eventId } : undefined);
};

export const captureTikTokClickId = () => {
  const ttclid = new URL(window.location.href).searchParams.get("ttclid");
  if (!ttclid) return;
  try {
    localStorage.setItem("tiktok_ttclid", ttclid);
  } catch (error) {
    // Storage may be unavailable; the Pixel still continues to function.
  }
};

const readCookie = (name) => {
  const prefix = `${name}=`;
  const item = document.cookie.split(";").map((part) => part.trim()).find((part) => part.startsWith(prefix));
  return item ? decodeURIComponent(item.slice(prefix.length)) : "";
};

export const prepareTikTokCheckout = (serviceType) => {
  const eventId = createTikTokEventId("purchase");
  try {
    const existing = JSON.parse(localStorage.getItem("subscription_checkout")) || {};
    localStorage.setItem("subscription_checkout", JSON.stringify({
      ...existing,
      serviceType,
      time: Date.now(),
      tiktokEventId: eventId,
    }));
  } catch (error) {
    // The checkout itself must not fail because browser storage is unavailable.
  }
  return {
    tiktok_event_id: eventId,
    tiktok_page_url: window.location.href,
    tiktok_ttclid: localStorage.getItem("tiktok_ttclid") || "",
    tiktok_ttp: readCookie("_ttp"),
    tiktok_content_id: serviceType,
    tiktok_content_name: `${serviceType} subscription`,
    tiktok_value: SERVICE_PRICE[serviceType] ?? 30,
  };
};

export const trackTikTokLogin = (responseData, serviceType = "Wordly") => {
  tiktokTrack("Lead", { content_name: serviceType }, createTikTokEventId("lead"));
  if (responseData?.is_new_user) {
    tiktokTrack(
      "CompleteRegistration",
      { content_name: "Wordly account" },
      createTikTokEventId("registration")
    );
  }
};

export { PIXEL_ID };
