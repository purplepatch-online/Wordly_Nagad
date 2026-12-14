import axios from "axios";
import { baseUrl } from "../../App";
// https://newbackend.quizard.live/money/getUserDailyQuizExceptWordlyLeaderboardData/?msisdn=01719287725
export const isPlayerHasWordlyPlayData = async (msisdn,token) => {
  if(!msisdn) return false;
  const res = await axios.get(`${baseUrl}/money/getUserDailyQuizExceptWordlyLeaderboardData/?msisdn=${msisdn}`, { headers: { Authorization: `Token ${token}` } });
  let dataArray = Array.isArray(res.data) ? res.data : [];
  let playData = dataArray.find(item => item.msisdn === msisdn);
  return playData !== undefined;
}