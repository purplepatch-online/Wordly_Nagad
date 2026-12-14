from types import SimpleNamespace
from unittest.mock import patch
from django.test import SimpleTestCase
from api.questions.views import QuestionsAPIView


class CandidateGroup:
    def __init__(self, ids): self.ids = ids
    def values_list(self, field, flat=False): return self.ids


class QuestionSelectionTests(SimpleTestCase):
    @patch('api.questions.views.Questions.objects.in_bulk')
    @patch('api.questions.views.random.sample', side_effect=lambda population, count: population[:count])
    def test_wordly_keeps_question_count_and_difficulty_order(self, sample, in_bulk):
        groups = {weight: list(range(weight * 100, weight * 100 + 100)) for weight in (3, 4, 5, 6)}
        class Candidates:
            def filter(self, weightage): return CandidateGroup(groups[weightage])
        in_bulk.side_effect = lambda ids: {identifier: SimpleNamespace(id=identifier, weightage=identifier // 100) for identifier in ids}
        selected = QuestionsAPIView().get_weighted_questions(Candidates(), 60, '18', '67')
        self.assertEqual([question.weightage for question in selected], [3] * 10 + [4] * 15 + [5] * 20 + [6] * 15)
        self.assertEqual(len(selected), 60)
        self.assertEqual(len(in_bulk.call_args.args[0]), 60)
