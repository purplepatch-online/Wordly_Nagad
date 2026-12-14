import axios from "axios";
import { baseUrl } from "../../App";

export const isPlayerHasLastWeekWinnerPlayData = async (msisdn,token) => {
  if(!msisdn) return false;
  const res = await axios.get(`${baseUrl}/money/weeklyWinnerByUserNData/?msisdn=${msisdn}`, { headers: { Authorization: `Token ${token}` } });
  let dataArray = Array.isArray(res.data) ? res.data : [];
  let playData = dataArray.filter(item => item.msisdn === msisdn);
  playData = dataArray.filter(item => item.msisdn === msisdn && [67,79,134,151,152,153,154,155].includes(item.event_id));
  if(playData.length === 0) return false;
  let eventId = parseInt(playData[0].event_id);
  // let redirectPath = eventId === 34 ? "?active=quiz_weekly" : eventId === 75 ? "?active=sports_weekly" : eventId === 149 ? "?active=bcs_weekly" : "?active=tournament_weekly";
  return true
}