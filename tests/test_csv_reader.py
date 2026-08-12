import csv
import os
import shutil
import subprocess
import sys

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ('csvReader.py', 'maximizeTotalAttendees.py', 'maximizeNewPeopleMet.py')


def write_template(directory, n, d, m, gMin, gMax, objective, dates, times, people):
    """Write a schedulingTemplate.csv in the layout csvReader.py expects."""
    columns = d * m + 2

    def row(cells):
        padded = list(cells) + [''] * (columns - len(cells))
        return ','.join(padded)

    date_cells = ['', 'Name']
    for date in dates:
        date_cells.append(date)
        date_cells.extend([''] * (m - 1))

    lines = [
        row(['', 'Number of People', 'Number of Days', 'Meetings Per Day',
             'Minimum Group Size', 'Maximum Group Size', 'Objective']),
        row(['', str(n), str(d), str(m), str(gMin), str(gMax), objective]),
        row(['']),
        row(date_cells),
        row(['', ''] + list(times)),
        row(['']),
        row(['']),
    ]
    for index, (name, availability) in enumerate(people, start=1):
        lines.append(row([str(index), name] + ['1' if slot else '' for slot in availability]))

    path = os.path.join(directory, 'schedulingTemplate.csv')
    with open(path, 'w') as templateFile:
        templateFile.write('\n'.join(lines) + '\n')
    return path


def run_csv_reader(directory):
    for module in MODULES:
        shutil.copy(os.path.join(REPO_ROOT, module), directory)
    result = subprocess.run([sys.executable, 'csvReader.py'], cwd=directory,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    with open(os.path.join(directory, 'outputTemplate.csv')) as outputFile:
        rows = [{key: value.strip() for key, value in row.items()}
                for row in csv.DictReader(outputFile)]
    return result, rows


@pytest.fixture
def three_people_template(tmp_path):
    def build(objective):
        write_template(
            str(tmp_path), n=3, d=2, m=1, gMin=2, gMax=3, objective=objective,
            dates=['11/2/2020', '11/3/2020'],
            times=['12:00-1:00pm', '12:00-1:00pm'],
            people=[('Aarti', [1, 1]), ('Alan', [1, 1]), ('Andrew', [1, 1])])
        return str(tmp_path)
    return build


@pytest.mark.parametrize('objective', ['New', 'Total'])
def test_output_rows_describe_scheduled_meetings(three_people_template, objective):
    directory = three_people_template(objective)
    _, rows = run_csv_reader(directory)

    assert rows
    names = ['Aarti', 'Alan', 'Andrew']
    for row in rows:
        assert row['Date'] in ('11/2/2020', '11/3/2020')
        assert row['Time'] == '12:00-1:00pm'
        attendees = [name for name in names if row[name] == '1']
        assert 2 <= len(attendees) <= 3

    scheduled_dates = {row['Date'] for row in rows}
    if objective == 'Total':
        # maximizing attendance uses both days; meeting everyone once is enough
        # to satisfy the 'New' objective
        assert scheduled_dates == {'11/2/2020', '11/3/2020'}


def test_objective_matching_is_case_and_whitespace_insensitive(tmp_path):
    directory = str(tmp_path)
    write_template(directory, n=3, d=1, m=1, gMin=2, gMax=3, objective=' new ',
                   dates=['11/2/2020'], times=['12:00-1:00pm'],
                   people=[('Aarti', [1]), ('Alan', [1]), ('Andrew', [1])])
    result, rows = run_csv_reader(directory)

    # the 'new' objective prints the pairs of people who meet
    assert '0 1 1' in result.stdout
    assert len(rows) == 1


def test_unavailable_people_are_not_scheduled(tmp_path):
    directory = str(tmp_path)
    write_template(directory, n=3, d=2, m=1, gMin=2, gMax=3, objective='Total',
                   dates=['11/2/2020', '11/3/2020'],
                   times=['12:00-1:00pm', '12:00-1:00pm'],
                   people=[('Aarti', [1, 1]), ('Alan', [1, 0]), ('Andrew', [0, 0])])
    _, rows = run_csv_reader(directory)

    assert len(rows) == 1
    row = rows[0]
    assert row['Date'] == '11/2/2020'
    assert row['Aarti'] == '1'
    assert row['Alan'] == '1'
    assert row['Andrew'] == ''


def test_empty_meetings_are_omitted_from_the_output(tmp_path):
    directory = str(tmp_path)
    write_template(directory, n=3, d=1, m=2, gMin=2, gMax=3, objective='Total',
                   dates=['11/2/2020'], times=['12:00-1:00pm', '12:30-1:30pm'],
                   people=[('Aarti', [1, 0]), ('Alan', [1, 0]), ('Andrew', [1, 0])])
    _, rows = run_csv_reader(directory)

    # everyone can only make the first meeting time, so a single row is written
    assert len(rows) == 1
    assert rows[0]['Time'] == '12:00-1:00pm'


def test_times_are_taken_per_day(tmp_path):
    directory = str(tmp_path)
    write_template(directory, n=2, d=2, m=1, gMin=2, gMax=2, objective='Total',
                   dates=['11/2/2020', '11/3/2020'],
                   times=['9:00-10:00am', '3:00-4:00pm'],
                   people=[('Aarti', [1, 1]), ('Alan', [1, 1])])
    _, rows = run_csv_reader(directory)

    assert {(row['Date'], row['Time']) for row in rows} == {
        ('11/2/2020', '9:00-10:00am'),
        ('11/3/2020', '3:00-4:00pm'),
    }


def test_nobody_available_produces_only_a_header(tmp_path):
    directory = str(tmp_path)
    write_template(directory, n=2, d=1, m=1, gMin=2, gMax=2, objective='Total',
                   dates=['11/2/2020'], times=['12:00-1:00pm'],
                   people=[('Aarti', [0]), ('Alan', [0])])
    _, rows = run_csv_reader(directory)

    assert rows == []
