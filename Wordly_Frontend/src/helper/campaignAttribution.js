const WORDLY_CPA_QCID = "296";
const CPALEAD_CLICK_ID_KEY = "cpalead_click_id";
const CPALEAD_SOURCE_KEY = "cpalead_source";

/** Preserve qcid=296 CPAlead attribution before route changes drop the query. */
export function captureCampaignAttribution(search = window.location.search) {
  const params = new URLSearchParams(search);
  const qcid = params.get("qcid");

  if (qcid !== WORDLY_CPA_QCID) {
    if (qcid) {
      sessionStorage.removeItem(CPALEAD_CLICK_ID_KEY);
      sessionStorage.removeItem(CPALEAD_SOURCE_KEY);
    }
    return;
  }

  const clickId = params.get("click_id");
  const source = params.get("source");
  if (clickId) sessionStorage.setItem(CPALEAD_CLICK_ID_KEY, clickId);
  if (source) sessionStorage.setItem(CPALEAD_SOURCE_KEY, source);
}

/** Add CPAlead fields only when this Wordly session belongs to qcid=296. */
export function getCampaignAttributionParams() {
  const params = new URLSearchParams(window.location.search);
  const qcid = params.get("qcid") || sessionStorage.getItem("cid");
  if (qcid !== WORDLY_CPA_QCID) return {};

  const clickId = params.get("click_id") || sessionStorage.getItem(CPALEAD_CLICK_ID_KEY);
  const source = params.get("source") || sessionStorage.getItem(CPALEAD_SOURCE_KEY);
  return {
    ...(clickId ? { click_id: clickId } : {}),
    ...(source ? { source } : {}),
  };
}
