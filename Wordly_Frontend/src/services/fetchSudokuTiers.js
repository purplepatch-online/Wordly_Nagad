import axios from "axios";
import { baseUrl } from "../App";

const DEFAULT_TIER_PROFILE = {
  current_tier: 1,
  easy_completions: 0,
  easy_total_top_30: 0,
  medium_completions: 0,
  medium_total_top_30: 0,
  hard_max_active_days_in_week: 0,
  hard_total_top_20: 0,
};

export const fetchSudokuTiers = async (token) => {
  try {
    const res = await axios.get(`${baseUrl}/api/participantProfile/sudokuTiers/`, {
      headers: { Authorization: `Token ${token}` }
    });
    const data = res.data;
    return {
      current_tier: data.current_tier,
      ...(data.stats || {}),
    };
  } catch {
    return { ...DEFAULT_TIER_PROFILE };
  }
};
