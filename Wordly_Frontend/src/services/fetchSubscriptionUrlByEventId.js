import { checkoutDestination } from './checkoutDestination';
import axios from "axios";
import { baseUrl, portal } from "../App";
import { logEvent } from "../helper/gaEvent";
import { stashSubscriptionCheckout } from "../helper/metaPixel";
import { getTikTokCommerceProperties, prepareTikTokCheckout, tiktokTrack } from "../helper/tiktokPixel";
import { getCampaignAttributionParams } from "../helper/campaignAttribution";

export const fetchSubscriptionUrlByEventId = async (token, eventId) => {
  const searchParams = new URLSearchParams(window.location.search);
  const paramsObject = Object.fromEntries(searchParams);

  const config = {
    headers: { Authorization: `Token ${token}` },
  };
  let service_type = "Wordly";
  let currency = "BDT";
  let price = 30;
  if(eventId === 67 || eventId === 79) {
    service_type = "Wordly";
  }else if(eventId === 134){
    service_type = "SpellingBee";
    price = 40;
  }else if(eventId === 151){
    service_type = "MemoryMatch";
  }
  // Stash before redirecting to Nagad so the success modal can read it back.
  sessionStorage.setItem('checkout_game_path', checkoutDestination(service_type, eventId));
  stashSubscriptionCheckout(service_type);
  const tiktokMetadata = prepareTikTokCheckout(service_type);
  const commerce = getTikTokCommerceProperties(service_type, { value: price, price });
  tiktokTrack("AddToCart", commerce, `${tiktokMetadata.tiktok_event_id}-cart`);
  const res = await axios
    .post(
      `${baseUrl}/wordly/subscription/create/`,
      { ...paramsObject, ...getCampaignAttributionParams(), ...tiktokMetadata, portal: portal, qcid: sessionStorage.getItem("cid"), service_type: service_type, event_id: eventId },
      config
    )
  tiktokTrack("InitiateCheckout", commerce, `${tiktokMetadata.tiktok_event_id}-checkout`);
  logEvent("begin_checkout",{
    service_type: service_type,
    currency: currency,
    price: price,
  });
  return res.data;
}
