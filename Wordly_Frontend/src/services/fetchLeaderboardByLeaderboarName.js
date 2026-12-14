import axios from "axios";
import { baseUrl, portal } from "../App";
import { EVENT_ID } from "../assets/constant";
import { transformDailyLeaderboardDataArray, transformLeaderboardDataArrayMemory, transformQuizardWinnerLeaderboardDataArray, transformSudokuTopScorerDataArray, transformWeeklyLeaderboardDataArray, transformWinnerlistDataArray } from "./transformDataFormat";



export const fetchLeaderboardByLeaderboarName = async (leaderboardName, options = {}) => {
  if(!leaderboardName) return [];
  const get = url => axios.get(url, options);
  // for daily leaderboard
  if(leaderboardName === 'leaderboard_wordly_bangla'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.WORDLY_BANGLA_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_wordly_english'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.WORDLY_ENGLISH_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_spelling'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.SPELLING_BEE_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_memory_e'){
    const res = await get(`${baseUrl}/api/leaderboard/memorymatch/?portal=${portal}&event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&difficulty=easy`);
    return transformLeaderboardDataArrayMemory(res.data);
  }else if(leaderboardName === 'leaderboard_memory_m'){
    const res = await get(`${baseUrl}/api/leaderboard/memorymatch/?portal=${portal}&event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&difficulty=medium`);
    return transformLeaderboardDataArrayMemory(res.data);
  }else if(leaderboardName === 'leaderboard_memory_h'){
    const res = await get(`${baseUrl}/api/leaderboard/memorymatch/?portal=${portal}&event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&difficulty=hard`);
    return transformLeaderboardDataArrayMemory(res.data);
  } 
  // 
  else if (leaderboardName === 'leaderboard_w_wordly') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, 67);
  } else if (leaderboardName === 'leaderboard_w_spelling') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.SPELLING_BEE_EVENT);
  } else if (leaderboardName === 'leaderboard_w_memory_e') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.MEMORY_MATCH_EVENT, null, 'easy');
  } else if (leaderboardName === 'leaderboard_w_memory_m') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.MEMORY_MATCH_EVENT, null, 'medium');
  } else if (leaderboardName === 'leaderboard_w_memory_h') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.MEMORY_MATCH_EVENT, null, 'hard');
  }
  else if(leaderboardName === 'leaderboard_sudoku_e'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.SUDOKU_EASY_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_sudoku_m'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.SUDOKU_MEDIUM_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_sudoku_h'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.SUDOKU_HARD_EVENT}`);
    return res.data;
  }else if(leaderboardName === 'leaderboard_sudoku_ex'){
    const res = await get(`${baseUrl}/api/leaderboard/?portal=${portal}&event_id=${EVENT_ID.SUDOKU_EXPERT_EVENT}`);
    return transformDailyLeaderboardDataArray(res.data, EVENT_ID.SUDOKU_EXPERT_EVENT);
  }
  else if (leaderboardName === 'leaderboard_w_sudoku_e') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.SUDOKU_EASY_EVENT);
  } else if (leaderboardName === 'leaderboard_w_sudoku_m') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.SUDOKU_MEDIUM_EVENT);
  } else if (leaderboardName === 'leaderboard_w_sudoku_h') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.SUDOKU_HARD_EVENT);
  } else if (leaderboardName === 'leaderboard_w_sudoku_ex') {
    const res = await get(`${baseUrl}/money/getWeeklyLeaderboardData/`);
    return transformWeeklyLeaderboardDataArray(res.data, EVENT_ID.SUDOKU_EXPERT_EVENT);
  } 

  // for yesterday winner
  else if(leaderboardName === 'winner_y_spelling'){
    const res = await getDailyWinnerData('SpellingBee');
    return transformQuizardWinnerLeaderboardDataArray(res,30);
  }
  else if(leaderboardName === 'winner_y_wordly'){
    const res = await getDailyWinnerData('Wordly');
    return transformQuizardWinnerLeaderboardDataArray(res,60);
  }
  else if(leaderboardName ==='winner_y_memory_easy'){
    const res = await getDailyWinnerData('MemoryMatch','easy');
    return transformQuizardWinnerLeaderboardDataArray(res,10);
  }
  else if(leaderboardName ==='winner_y_memory_medium'){
    const res = await getDailyWinnerData('MemoryMatch','medium');
    return transformQuizardWinnerLeaderboardDataArray(res,10);
  }
  else if(leaderboardName ==='winner_y_memory_hard'){
    const res = await getDailyWinnerData('MemoryMatch','hard');
    return transformQuizardWinnerLeaderboardDataArray(res,10);
  }
  else if(leaderboardName ==='winner_y_sudoku_e'){
    const res = await getDailyWinnerData('SudokuEasy');
    return transformQuizardWinnerLeaderboardDataArray(res,25);
  }
  else if(leaderboardName ==='winner_y_sudoku_m'){
    const res = await getDailyWinnerData('SudokuMedium');
    return transformQuizardWinnerLeaderboardDataArray(res,25);
  }
  else if(leaderboardName ==='winner_y_sudoku_h'){
    const res = await getDailyWinnerData('SudokuHard');
    return transformQuizardWinnerLeaderboardDataArray(res,25);
  }
  else if(leaderboardName ==='winner_y_sudoku_ex'){
    const res = await getDailyWinnerData('SudokuExpert');
    return transformQuizardWinnerLeaderboardDataArray(res,30);
  }

  // for tournament top scorer
  else if(leaderboardName === 'winner_t_wordly'){
    const res = await get(`${baseUrl}/money/topWinnerData/?event_id=${67}`);
    return transformWinnerlistDataArray(res.data,20);
  }
  
  // for last 7 days winner list

  else if(leaderboardName === 'winner_wordly'){
    const res = await get(`${baseUrl}/money/wordlyWeeklyNWinner/?numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,10);
  }
  else if(leaderboardName === 'winner_spelling'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.SPELLING_BEE_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,10);
  }
  else if(leaderboardName === 'winner_memory_easy'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5,'easy');
  }
  else if(leaderboardName === 'winner_memory_medium'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5,'medium');
  }
  else if(leaderboardName === 'winner_memory_hard'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.MEMORY_MATCH_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5,'hard');
  }
  else if(leaderboardName === 'winner_sudoku_e'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.SUDOKU_EASY_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5);
  }
  else if(leaderboardName === 'winner_sudoku_m'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.SUDOKU_MEDIUM_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5);
  }
  else if(leaderboardName === 'winner_sudoku_h'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.SUDOKU_HARD_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5);
  }
  else if(leaderboardName === 'winner_sudoku_ex'){
    const res = await get(`${baseUrl}/money/weeklyWinner/?event_id=${EVENT_ID.SUDOKU_EXPERT_EVENT}&numberOfWinner=10`);
    return transformWinnerlistDataArray(res.data,5);
  }

  else if(leaderboardName === 'winner_t_sudoku_e'){
    const res = await get(`${baseUrl}/money/topSudokuWinnerData/?event_id=${EVENT_ID.SUDOKU_EASY_EVENT}&numberOfWinner=10`);
    return transformSudokuTopScorerDataArray(res.data,10);
  }
  else if(leaderboardName === 'winner_t_sudoku_m'){
    const res = await get(`${baseUrl}/money/topSudokuWinnerData/?event_id=${EVENT_ID.SUDOKU_MEDIUM_EVENT}&numberOfWinner=10`);
    return transformSudokuTopScorerDataArray(res.data,10);
  }
  else if(leaderboardName === 'winner_t_sudoku_h'){
    const res = await get(`${baseUrl}/money/topSudokuWinnerData/?event_id=${EVENT_ID.SUDOKU_HARD_EVENT}&numberOfWinner=10`);
    return transformSudokuTopScorerDataArray(res.data,10);
  }
  else if(leaderboardName === 'winner_t_sudoku_ex'){
    const res = await get(`${baseUrl}/money/topSudokuWinnerData/?event_id=${EVENT_ID.SUDOKU_EXPERT_EVENT}&numberOfWinner=10`);
    return transformSudokuTopScorerDataArray(res.data,10);
  }


  else{
    return [];
  }
}


export async function getDailyWinnerData(serviceType, category = null) {
  const API_URL = `${baseUrl}/money/dailyAllWinnerDataAPIView/`;
  const STORAGE_KEY = "dailyWinnerData";
  const cached = sessionStorage.getItem(STORAGE_KEY);

  if (cached) {
    const parsed = JSON.parse(cached);
    const now = new Date();
    const cacheTime = new Date(parsed.timestamp);
    const isSameDay =
      now.toDateString() === new Date(parsed.date).toDateString();
    const diffMinutes = (now - cacheTime) / 1000 / 60;

    if (isSameDay && diffMinutes < 30) {
      return filterAndSort(parsed.data, serviceType, category);
    }
  }

  // ❌ No valid cache → Fetch new data
  try {
    const response = await axios.get(API_URL);
    const data = response.data;

    if (data?.message === "No records found") {
      return [];
    }
    // Save full data to session storage
    sessionStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        data,
        timestamp: new Date().toISOString(),
        date: new Date().toISOString(),
      })
    );

    return filterAndSort(data, serviceType, category);
  } catch (error) {
    console.error("Error fetching daily winner data:", error);
    throw error;
  }
}

// 🔹 Helper: filter & sort
function filterAndSort(data, serviceType, category) {
  if (!Array.isArray(data)) {
    return [];
  }
  let filtered = data.filter((item) => item.service_type === serviceType);

  if (category !== null) {
    filtered = filtered.filter((item) => item.category === category);
  }

  return filtered.sort((a, b) => a.serial_no - b.serial_no);
}