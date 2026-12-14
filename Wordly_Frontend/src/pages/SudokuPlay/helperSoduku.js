export const getServiceTypeByDifficulty = (difficulty,playerData) => {
  if (difficulty === 'easy' && playerData?.isSubscribeSudokuEasy === false) return 'SudokuEasy';
  if (difficulty === 'medium' && playerData?.isSubscribeSudokuMedium === false) return 'SudokuMedium';
  if (difficulty === 'hard' && playerData?.isSubscribeSudokuHard === false) return 'SudokuHard';
  if (difficulty === 'expert' && playerData?.isSubscribeSudokuExpert === false) return 'SudokuExpert';
  return false;
}
export const getOnlyServiceTypeByDifficulty = (difficulty) => {
  if (difficulty === 'easy') return 'SudokuEasy';
  if (difficulty === 'medium') return 'SudokuMedium';
  if (difficulty === 'hard') return 'SudokuHard';
  if (difficulty === 'expert') return 'SudokuExpert';
  return false;
}

export const getEventIdByDifficulty = (difficulty) => {
  let eventId = 152;
  if(difficulty === 'easy') eventId = 152;
  if(difficulty === 'medium') eventId = 153;
  if(difficulty === 'hard') eventId = 154;
  if(difficulty === 'expert') eventId = 155;
  return eventId;
} 

export const getNameFromDifficulty = (difficulty) => {
  let name = 'Sudoku-Starter';
  if(difficulty === 'easy') name = 'Sudoku-Starter';
  if(difficulty === 'medium') name = 'Sudoku-Advanced';
  if(difficulty === 'hard') name = 'Sudoku-Champion';
  if(difficulty === 'expert') name = 'Sudoku-Pro';
  return name;
}