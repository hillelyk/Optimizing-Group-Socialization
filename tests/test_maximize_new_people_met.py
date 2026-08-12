import random

import pytest
from conftest import assert_valid_schedule, attendee_count, met_pairs

from maximizeNewPeopleMet import (generateRandomSpecificT, maximizeNewPeople,
                                  numberOfConcurrentMeetings)


@pytest.mark.parametrize('gMin, n, expected', [
    (2, 4, 2),
    (2, 5, 3),
    (3, 7, 3),
    (1, 6, 6),
    (10, 3, 1),
])
def test_number_of_concurrent_meetings(gMin, n, expected):
    assert numberOfConcurrentMeetings(gMin, n) == expected


def test_generate_random_specific_t_shape_and_values():
    n, m, d = 3, 2, 4
    specificT = generateRandomSpecificT(n, m, d)

    assert len(specificT) == n
    for person in specificT:
        assert len(person) == d
        for day in person:
            assert len(day) == m
            assert all(value in (0, 1) for value in day)


def test_generate_random_specific_t_is_seedable():
    random.seed(7)
    first = generateRandomSpecificT(2, 3, 3)
    random.seed(7)
    second = generateRandomSpecificT(2, 3, 3)

    assert first == second


def test_returns_wall_time_by_default():
    specificT = [[[1, 1], [1, 1]] for _ in range(4)]
    wall_time = maximizeNewPeople(specificT, 4, 2, 2, 2, 4)

    assert isinstance(wall_time, float)
    assert wall_time >= 0


def test_returns_none_when_no_output_requested():
    specificT = [[[1, 1], [1, 1]] for _ in range(4)]

    assert maximizeNewPeople(specificT, 4, 2, 2, 2, 4, returnTime=False) is None


def test_schedule_respects_constraints_on_partial_availability():
    n, m, d, gMin, gMax = 4, 2, 3, 2, 3
    specificT = [
        [[1, 0], [0, 1], [1, 1]],
        [[1, 1], [0, 1], [1, 0]],
        [[0, 1], [1, 0], [1, 1]],
        [[1, 1], [1, 1], [0, 0]],
    ]
    schedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT)


def test_everyone_meets_everyone_when_group_can_hold_all():
    n, m, d, gMin, gMax = 4, 1, 1, 2, 4
    specificT = [[[1]] for _ in range(n)]
    schedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT)
    assert met_pairs(schedule) == {(a, b) for a in range(n) for b in range(a + 1, n)}


def test_pairs_up_everyone_over_several_days_with_small_groups():
    n, m, d, gMin, gMax = 4, 1, 3, 2, 2
    specificT = [[[1] for _ in range(d)] for _ in range(n)]
    schedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT)
    # 3 days of two disjoint pairs covers all 6 pairs of 4 people
    assert met_pairs(schedule) == {(a, b) for a in range(n) for b in range(a + 1, n)}


def test_nobody_is_scheduled_when_everyone_is_unavailable():
    n, m, d, gMin, gMax = 3, 2, 2, 2, 3
    specificT = [[[0, 0] for _ in range(d)] for _ in range(n)]
    schedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert attendee_count(schedule) == 0
    assert met_pairs(schedule) == set()


def test_disjoint_availability_prevents_meetings():
    n, m, d, gMin, gMax = 2, 1, 2, 2, 2
    specificT = [
        [[1], [0]],
        [[0], [1]],
    ]
    schedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert met_pairs(schedule) == set()


def test_print_output_lists_pairings_attendees_and_wall_time(capsys):
    n, m, d, gMin, gMax = 3, 1, 1, 2, 3
    specificT = [[[1]] for _ in range(n)]
    maximizeNewPeople(specificT, n, m, d, gMin, gMax,
                      printOutput=True, returnAllValues=True)

    printed = capsys.readouterr().out
    assert '0 1 1' in printed  # person 0 and person 1 met
    assert 'Day #0 Shift #0 Meeting #' in printed
    assert 'Person #0' in printed
    assert 'wall time' in printed
