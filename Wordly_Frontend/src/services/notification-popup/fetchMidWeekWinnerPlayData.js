import axios from "axios";
import { baseUrl } from "../../App";
// https://newbackend.quizard.live/money/getMidWeekLeaderboardData/?sdate=2025-11-03&msisdn=1718946715
export const isPlayerHasMidWeekWinnerPlayData = async (msisdn,token) => {
  if(!msisdn) return false;
  const today = new Date();
  let checkDay = today.getDay();
  if (checkDay !== 6 && checkDay !== 0) return false;
  let sdate = today.toISOString().split('T')[0];
  const res = await axios.get(`${baseUrl}/money/getMidWeekLeaderboardData/?sdate=${sdate}&msisdn=${msisdn}`, { headers: { Authorization: `Token ${token}` } });
  let dataArray = Array.isArray(res.data) ? res.data : [];
  let playData = dataArray.filter(item => item.msisdn === msisdn && [67,79,134,151,152,153,154,155].includes(item.event_id));
  if(playData.length === 0) return false;
  let eventId = parseInt(playData[0].event_id);
  let isSudokuMemory = [151,152,153,154,155].includes(eventId);
  // let redirectPath = eventId === 34 ? "?active=quiz_weekly" : eventId === 75 ? "?active=sports_weekly" : eventId === 149 ? "?active=bcs_weekly" : "?active=tournament_weekly";
  return {score: playData[0]?.total_right_count,totalTime: playData[0]?.total_time_taken,playDays: playData[0]?.play_days,isSudokuMemory: isSudokuMemory};
}