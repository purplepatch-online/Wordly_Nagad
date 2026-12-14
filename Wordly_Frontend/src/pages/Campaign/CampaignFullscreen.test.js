import React from "react";
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import axios from "axios";
import CampaignFullscreen from "./CampaignFullscreen";

jest.mock("axios", () => ({ post: jest.fn() }));
jest.mock("../../App", () => {
  const React = require("react");
  return { baseUrl: "https://api.test", portal: 18, dataContext: React.createContext({}) };
});
jest.mock("../../helper/activitylog", () => jest.fn());
jest.mock("../../helper/gaEvent", () => ({ __esModule: true, default: jest.fn(), logEvent: jest.fn() }));
jest.mock("../../helper/metaPixel", () => ({ pixelLead: jest.fn(), stashSubscriptionCheckout: jest.fn() }));
// CRA resets jest.fn implementations before each test, so helpers that must
// return a value are plain functions.
jest.mock("../../helper/tiktokPixel", () => ({
  getTikTokCommerceProperties: () => ({}),
  prepareTikTokCheckout: () => ({}),
  tiktokTrack: jest.fn(),
  trackTikTokLogin: jest.fn(),
}));

const { dataContext } = require("../../App");

function renderLanding(url, props) {
  window.history.pushState({}, "", url);
  return render(
    <dataContext.Provider value={{ setToken: jest.fn(), playerData: null }}>
      <MemoryRouter initialEntries={[url]}>
        <CampaignFullscreen {...props} />
      </MemoryRouter>
    </dataContext.Provider>
  );
}

const campaign7 = { subscriptionType: "SpellingBee", campaignPageNumber: "7", bannerImgSrc: "/spelling.jpg" };
const campaign2 = { subscriptionType: "Wordly", campaignPageNumber: "2", bannerImgSrc: "/banners/campaign/camp2_updated.jpeg", loginRevealDelayMs: 3000 };
const loginSlot = () => screen.getByPlaceholderText("01XXXXXXXXX").closest("div[class*=loginSlot]");

beforeEach(() => {
  jest.useFakeTimers();
  sessionStorage.clear();
  axios.post.mockReset();
});
afterEach(() => jest.useRealTimers());

test("qcid 311 on /campaign7 shows the Spelling Bee poster and reveals login after 3 s", () => {
  renderLanding("/campaign7?qcid=311&click_id=test123", campaign7);
  expect(screen.getByAltText("Campaign Banner")).toHaveAttribute("src", "/banners/campaign/wordly-camp7-311-spellingbee.jpeg");
  expect(loginSlot().className).toMatch(/loginSlotHidden/);
  act(() => { jest.advanceTimersByTime(2900); });
  expect(loginSlot().className).toMatch(/loginSlotHidden/);
  act(() => { jest.advanceTimersByTime(200); });
  expect(loginSlot().className).not.toMatch(/loginSlotHidden/);
  expect(sessionStorage.getItem("cid")).toBe("311");
});

test("qcid 311 checkout subscribes to SpellingBee and forwards the click_id", async () => {
  axios.post
    .mockResolvedValueOnce({ data: { token: "t", isSubscribeSpellingBee: false } })
    .mockResolvedValueOnce({ data: {} });
  jest.useRealTimers();
  renderLanding("/campaign7?qcid=311&click_id=test123", campaign7);
  fireEvent.click(screen.getByAltText("Campaign Banner"));
  fireEvent.keyUp(screen.getByPlaceholderText("01XXXXXXXXX"), { target: { value: "01712345678" } });
  fireEvent.click(screen.getByRole("button"));
  await waitFor(() => expect(axios.post).toHaveBeenCalledTimes(2));
  const [url, body] = axios.post.mock.calls[1];
  expect(url).toBe("https://api.test/wordly/subscription/create/");
  expect(body).toMatchObject({ qcid: "311", click_id: "test123", service_type: "SpellingBee" });
});

test("other /campaign7 visitors keep the default banner and see login at once", () => {
  renderLanding("/campaign7?qcid=204", campaign7);
  expect(screen.getByAltText("Campaign Banner")).toHaveAttribute("src", "/spelling.jpg");
  expect(loginSlot().className).not.toMatch(/loginSlotHidden/);
});

test("reference GoldenGoose landing (qcid 186 on /campaign2) is unchanged", () => {
  renderLanding("/campaign2?qcid=186&click_id=abc", campaign2);
  expect(screen.getByAltText("Campaign Banner")).toHaveAttribute("src", "/banners/campaign/camp2_updated.jpeg");
  expect(loginSlot().className).toMatch(/loginSlotHidden/);
  act(() => { jest.advanceTimersByTime(3000); });
  expect(loginSlot().className).not.toMatch(/loginSlotHidden/);
});

test("qcid 62 on /campaign3 still uses its Redmi banner", () => {
  renderLanding("/campaign3?qcid=62", { subscriptionType: "Wordly", campaignPageNumber: "3", bannerImgSrc: "/banners/campaign/wordly-camp3.png" });
  expect(screen.getByAltText("Campaign Banner")).toHaveAttribute("src", "/banners/campaign/wordly-camp3-62-redmi.jpg");
});

test("qcid 311 without a click_id renders and sends nothing on its own", () => {
  renderLanding("/campaign7?qcid=311", campaign7);
  act(() => { jest.advanceTimersByTime(5000); });
  expect(screen.getByAltText("Campaign Banner")).toBeInTheDocument();
  expect(axios.post).not.toHaveBeenCalled();
});
