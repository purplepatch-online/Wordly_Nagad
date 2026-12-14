"""Read result sets without treating PostgreSQL procedures as functions."""
from django.db import transaction


def _rows(cursor):
    if not cursor.description:
        return []
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def fetch_routine_rows(connection, name, params):
    # Names are supplied by server code, never by request input.
    if name not in {'sp_quiz_leaderboard_new', 'sp_quiz_leaderboard_new_portal'}:
        raise ValueError('Unsupported leaderboard routine')
    if connection.vendor != 'postgresql':
        with connection.cursor() as cursor:
            cursor.callproc(name, params)
            return _rows(cursor)

    with transaction.atomic(using=connection.alias), connection.cursor() as cursor:
        cursor.execute("""
            SELECT n.nspname, p.prokind, p.proargmodes, p.proallargtypes,
                   p.proargtypes::oid[]
            FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE p.proname = %s AND pg_function_is_visible(p.oid)
        """, [name])
        routines = []
        for schema, kind, modes, types, input_types in cursor.fetchall():
            modes = modes or ['i'] * len(input_types)
            types = types or input_types
            inputs = sum(mode in ('i', 'b') and not (mode == 'b' and oid == 1790)
                         for mode, oid in zip(modes, types))
            if inputs == len(params):
                routines.append((schema, kind, modes, types))
        if len(routines) != 1:
            raise ValueError('Leaderboard routine is missing or ambiguous')
        schema, kind, modes, types = routines[0]
        quoted = connection.ops.quote_name
        qualified = f'{quoted(schema)}.{quoted(name)}'
        if kind != 'p':
            cursor.execute(f'SELECT * FROM {qualified}({", ".join(["%s"] * len(params))})', params)
            return _rows(cursor)

        # PostgreSQL CALL needs placeholders for OUT parameters as well.
        arguments = iter(params)
        call_params = [None if mode == 'o' or (mode == 'b' and oid == 1790)
                       else next(arguments) for mode, oid in zip(modes, types)]
        cursor.execute(f'CALL {qualified}({", ".join(["%s"] * len(call_params))})', call_params)
        results = _rows(cursor)
        # refcursor OUT/INOUT values identify result sets in this transaction.
        if modes and types:
            output_types = [oid for mode, oid in zip(modes, types) if mode in ('o', 'b')]
            cursor_columns = [index for index, oid in enumerate(output_types) if oid == 1790]
            if cursor_columns:
                rows = []
                for result in results:
                    values = list(result.values())
                    for index in cursor_columns:
                        if values[index]:
                            cursor.execute(f'FETCH ALL FROM {quoted(values[index])}')
                            rows.extend(_rows(cursor))
                return rows
        if not results:
            # Some migrated procedures open a cursor without an OUT parameter.
            cursor.execute('SELECT name FROM pg_cursors WHERE NOT is_holdable')
            cursors = cursor.fetchall()
            if len(cursors) == 1:
                cursor.execute(f'FETCH ALL FROM {quoted(cursors[0][0])}')
                return _rows(cursor)
            raise ValueError('Leaderboard procedure does not expose a result set')
        if len(results) == 1 and len(results[0]) == 1:
            payload = next(iter(results[0].values()))
            if isinstance(payload, list) and all(isinstance(row, dict) for row in payload):
                return payload
        return results
