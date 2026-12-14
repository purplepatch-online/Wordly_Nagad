import React, { useState } from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { HelmetProvider } from 'react-helmet-async';
import QuizPage from './QuizPage';
import { dataContext } from '../../App';
import { fetchUserPlayingHistory } from '../../services';
import { fetchPlayerDataByToken } from '../../services/fetchPlayerDataByToken';

jest.mock('axios', () => jest.requireActual('axios/dist/browser/axios.cjs'));
jest.mock('../../App', () => ({ dataContext: require('react').createContext(), baseUrl: '', portal: 18 }));
jest.mock('../../services', () => ({ fetchUserPlayingHistory: jest.fn() }));
jest.mock('../../services/fetchPlayerDataByToken', () => ({ fetchPlayerDataByToken: jest.fn() }));
jest.mock('./BlockRound/BlockRound', () => () => <div>Daily round limit</div>);
jest.mock('./ResultModal/ResultModal', () => () => null);
jest.mock('./QuestionBodyBoishakh/QuestionBodyBoishakh', () => () => <div>Wordly gameplay</div>);
jest.mock('./QuestionBodySpelling/QuestionBodySpelling', () => () => <div>Spelling gameplay</div>);
jest.mock('./QuestionBodyMemoryMatch/QuestionBodyMemoryMatch', () => () => <div>Memory gameplay</div>);

const setToken = jest.fn();
const profile = { id: 1, isSubscribe: true };
function TestPage({ initialProfile = profile }) {
  const [playerData, setPlayerData] = useState(initialProfile);
  return <HelmetProvider><dataContext.Provider value={{token: 'test-token', playerData, setPlayerData, setToken}}>
    <MemoryRouter initialEntries={['/quiz/?eventId=67']}><Routes>
      <Route path="/quiz/" element={<QuizPage />} /><Route path="/" element={<div>Home</div>} />
    </Routes></MemoryRouter>
  </dataContext.Provider></HelmetProvider>;
}

beforeEach(() => {
  jest.clearAllMocks();
  fetchUserPlayingHistory.mockResolvedValue({ event_history: [], round_play: { round: 0 } });
  fetchPlayerDataByToken.mockResolvedValue(profile);
});

test('a direct game URL waits for the profile rather than bouncing home', async () => {
  render(<TestPage initialProfile={{}} />);
  expect(await screen.findByText('Wordly gameplay')).toBeTruthy();
  expect(fetchPlayerDataByToken).toHaveBeenCalledWith('test-token');
  expect(fetchUserPlayingHistory).toHaveBeenCalledWith('test-token', 67);
});

test('history server errors show recovery without logging the player out', async () => {
  fetchUserPlayingHistory.mockRejectedValue({ response: { status: 500 } });
  render(<TestPage />);
  expect(await screen.findByRole('alert')).toBeTruthy();
  expect(setToken).not.toHaveBeenCalled();
});

test('the existing two-round Wordly limit is preserved', async () => {
  fetchUserPlayingHistory.mockResolvedValue({ event_history: [], round_play: { round: 2 } });
  render(<TestPage />);
  expect(await screen.findByText('Daily round limit')).toBeTruthy();
  expect(screen.queryByText('Wordly gameplay')).toBeNull();
});

test('an actual authentication failure still logs the player out', async () => {
  fetchUserPlayingHistory.mockRejectedValue({ response: { status: 401 } });
  render(<TestPage />);
  await waitFor(() => expect(setToken).toHaveBeenCalledWith(null));
  expect(await screen.findByText('Home')).toBeTruthy();
});
