import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { dataContext } from '../../../App';
import { fetchLeaderboardByLeaderboarName, fetchLeaderboardForIndividual } from '../../../services';
import NewLeaderboardModal from './NewLeaderboardModal';
import NewLeaderboardContainer from './NewLeaderboardContainer';

jest.mock('../../../App', () => ({dataContext: require('react').createContext(), baseUrl: '', portal: 18}));
jest.mock('../../../services', () => ({fetchLeaderboardByLeaderboarName: jest.fn(), fetchLeaderboardForIndividual: jest.fn()}));
jest.mock('../../../helper/activitylog', () => jest.fn());
jest.mock('../../../helper/gaEvent', () => jest.fn());

const value = {playerData: {msisdn: 'test-user'}, token: 'test-token', activeLeaderboardName: 'leaderboard_wordly_english', setActiveLeaderboardName: jest.fn()};
function modal() {
  return render(<dataContext.Provider value={value}><NewLeaderboardModal showNewLeaderboardModal setShowNewLeaderboardModal={jest.fn()} activeBottom="leader" /></dataContext.Provider>);
}
beforeEach(() => {
  jest.clearAllMocks();
  fetchLeaderboardByLeaderboarName.mockResolvedValue([]);
  fetchLeaderboardForIndividual.mockResolvedValue({});
});

test('public leaderboard timeout releases loading and offers recovery', async () => {
  fetchLeaderboardByLeaderboarName.mockRejectedValue(new Error('timeout of 20000ms exceeded'));
  modal();
  expect(await screen.findByRole('alert')).toBeTruthy();
  expect(screen.getByRole('button', {name: 'আবার চেষ্টা করুন'})).toBeTruthy();
  await waitFor(() => expect(screen.queryByRole('status')).toBeNull());
});

test('personal rank timeout is caught separately from the public board', async () => {
  fetchLeaderboardForIndividual.mockRejectedValue(new Error('timeout of 20000ms exceeded'));
  modal();
  expect(await screen.findByText('আপনার অবস্থান লোড হয়নি। পরে আবার চেষ্টা করুন।')).toBeTruthy();
  expect(fetchLeaderboardForIndividual).toHaveBeenCalledWith(value.activeLeaderboardName, value.token, value.playerData, expect.objectContaining({signal: expect.anything()}));
});

test('API rows without IDs do not emit React key warnings', () => {
  const error = jest.spyOn(console, 'error').mockImplementation(() => {});
  render(<dataContext.Provider value={value}><NewLeaderboardContainer
    activeLeaderboardName={value.activeLeaderboardName} setActiveLeaderboardName={jest.fn()}
    rankOneData={{}} rankTwoData={{}} rankThreeData={{}} currentUserData={{}}
    leaderBoardData={[{msisdn: 'test-one', User_Rank: 4}, {msisdn: 'test-two', User_Rank: 5}]}
  /></dataContext.Provider>);
  expect(error.mock.calls.filter(args => args.join(' ').includes('unique "key"'))).toHaveLength(0);
  error.mockRestore();
});
