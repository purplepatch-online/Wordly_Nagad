export function checkoutDestination(serviceType, eventId) {
  if (serviceType === 'Wordly') return `/quiz/?eventId=${Number(eventId) === 79 ? 79 : 67}`;
  if (serviceType === 'SpellingBee') return '/quiz/?eventId=134';
  if (serviceType === 'MemoryMatch') return '/quiz/?eventId=151';
  const levels = { SudokuEasy: 'easy', SudokuMedium: 'medium', SudokuHard: 'hard', SudokuExpert: 'expert' };
  if (levels[serviceType]) {
    sessionStorage.setItem('sudokuDifficulty', levels[serviceType]);
    return '/sudoku-play';
  }
  return '/';
}
