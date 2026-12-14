import axios from "axios";
import { baseUrl, portal } from "../App";

export const fetchPlayerDataByToken = async (token) => {
  try {
    const res = await axios.get(`${baseUrl}/api/clients/participant_profile_only/?portal=${portal}&profile=wordly`, {
      headers: { Authorization: `Token ${token}` }
    });
    return res.data[0];
  } catch (error) {
    console.error("Error fetching player data:", error);
    throw error;
  }
}