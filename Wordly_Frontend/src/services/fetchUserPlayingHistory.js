import axios from "axios";
import { baseUrl, portal } from "../App";

export const fetchUserPlayingHistory = async (token, eventId) => {
  const res = await axios.get(`${baseUrl}/api/participantProfile/playing_history/?portal=${portal}${eventId ? `&event_id=${eventId}` : ""}`, {
    headers: { Authorization: `Token ${token}` }
  });
  return res.data;
}