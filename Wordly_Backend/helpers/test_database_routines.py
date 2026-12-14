from unittest.mock import Mock, patch
from django.test import SimpleTestCase
from helpers.database_routines import fetch_routine_rows


class DatabaseRoutineTests(SimpleTestCase):
    def connection(self, vendor):
        cursor = Mock()
        connection = Mock(vendor=vendor, alias='default')
        connection.cursor.return_value.__enter__ = Mock(return_value=cursor)
        connection.cursor.return_value.__exit__ = Mock(return_value=False)
        connection.ops.quote_name.side_effect = lambda name: '"' + name.replace('"', '""') + '"'
        return connection, cursor

    def test_mysql_result_contract_is_preserved(self):
        connection, cursor = self.connection('mysql')
        cursor.description = [('User_Rank',), ('score',)]
        cursor.fetchall.return_value = [(1, 60)]
        self.assertEqual(fetch_routine_rows(connection, 'sp_quiz_leaderboard_new', [67]), [{'User_Rank': 1, 'score': 60}])
        cursor.callproc.assert_called_once_with('sp_quiz_leaderboard_new', [67])

    @patch('helpers.database_routines.transaction.atomic')
    def test_postgresql_procedure_reads_its_refcursor(self, atomic):
        connection, cursor = self.connection('postgresql')
        cursor.fetchall.side_effect = [[('public', 'p', ['i', 'o'], [23, 1790], [23])], [('results',)], [(1, 60)]]
        def execute(sql, params=None):
            cursor.description = [('result',)] if sql.startswith('CALL') else [('User_Rank',), ('score',)]
        cursor.execute.side_effect = execute
        self.assertEqual(fetch_routine_rows(connection, 'sp_quiz_leaderboard_new', [67]), [{'User_Rank': 1, 'score': 60}])
        cursor.execute.assert_any_call('CALL "public"."sp_quiz_leaderboard_new"(%s, %s)', [67, None])
        cursor.execute.assert_any_call('FETCH ALL FROM "results"')
        cursor.callproc.assert_not_called()

    @patch('helpers.database_routines.transaction.atomic')
    def test_postgresql_function_remains_a_function_call(self, atomic):
        connection, cursor = self.connection('postgresql')
        cursor.description = [('score',)]
        cursor.fetchall.side_effect = [[('public', 'f', None, None, [23])], [(60,)]]
        self.assertEqual(fetch_routine_rows(connection, 'sp_quiz_leaderboard_new', [67]), [{'score': 60}])
        cursor.execute.assert_any_call('SELECT * FROM "public"."sp_quiz_leaderboard_new"(%s)', [67])
