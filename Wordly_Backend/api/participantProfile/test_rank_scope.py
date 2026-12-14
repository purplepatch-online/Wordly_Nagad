from types import SimpleNamespace
from unittest.mock import Mock, patch
from django.test import SimpleTestCase
from api.participantProfile.views import UserLeaderBoard
from helpers.helper import get_profile_leaderboard


class PersonalRankScopeTests(SimpleTestCase):
    @patch('api.participantProfile.views.get_profile_leaderboard', return_value=[{'score': 12, 'event_id': 67}])
    def test_rank_request_does_not_compute_unrelated_winners(self, lookup):
        view = UserLeaderBoard()
        view.request = SimpleNamespace(query_params={'scope': 'rank', 'event_id': '67', 'portal': '18'}, user=SimpleNamespace(username='test-user'))
        view.get_winner = Mock()
        view.get_winner_wordly = Mock()
        view.get_new_year_score = Mock()
        response = view.get(None)
        self.assertEqual(response.data, {'leaderboard': [{'score': 12, 'event_id': 67}]})
        lookup.assert_called_once_with('test-user', '18', 67)
        view.get_winner.assert_not_called()
        view.get_winner_wordly.assert_not_called()
        view.get_new_year_score.assert_not_called()

    @patch('helpers.database_routines.fetch_routine_rows', return_value=[{'msisdn': 'test-user', 'score': 12}])
    @patch('helpers.helper.Rules')
    def test_only_requested_event_runs_its_leaderboard_routine(self, rules, routine):
        rules.objects.filter.return_value.filter.return_value = [SimpleNamespace(id=67)]
        result = get_profile_leaderboard('test-user', 18, event_id=67)
        self.assertEqual(result[0]['event_id'], 67)
        rules.objects.filter.return_value.filter.assert_called_once_with(id=67)
        self.assertEqual(routine.call_count, 1)
