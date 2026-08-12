import random

import pytest
from conftest import assert_valid_schedule, attendee_count

from maximizeTotalAttendees import (generateRandomSpecificT,
                                    maximizeTotalPeople,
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
    n, m, d = 4, 3, 5
    specificT = generateRandomSpecificT(n, m, d)

    assert len(specificT) == n
    for person in specificT:
        assert len(person) == d
        for day in person:
            assert len(day) == m
            assert all(value in (0, 1) for value in day)


def test_generate_random_specific_t_is_seedable():
    random.seed(1234)
    first = generateRandomSpecificT(3, 2, 4)
    random.seed(1234)
    second = generateRandomSpecificT(3, 2, 4)

    assert first == second


def test_returns_wall_time_by_default():
    specificT = [[[1, 1], [1, 1]] for _ in range(4)]
    wall_time = maximizeTotalPeople(specificT, 4, 2, 2, 2, 4)

    assert isinstance(wall_time, float)
    assert wall_time >= 0


def test_return_all_values_takes_precedence_over_return_time():
    specificT = [[[1, 1], [1, 1]] for _ in range(4)]
    schedule = maximizeTotalPeople(specificT, 4, 2, 2, 2, 4,
                                   returnTime=True, returnAllValues=True)

    assert isinstance(schedule, list)
    assert_valid_schedule(schedule, 4, 2, 2, 2, 4, specificT)


def test_returns_none_when_no_output_requested():
    specificT = [[[1, 1], [1, 1]] for _ in range(4)]

    assert maximizeTotalPeople(specificT, 4, 2, 2, 2, 4, returnTime=False) is None


def test_schedule_respects_constraints_on_partial_availability():
    n, m, d, gMin, gMax = 5, 2, 3, 2, 3
    specificT = [
        [[1, 0], [0, 1], [1, 1]],
        [[1, 1], [0, 1], [1, 0]],
        [[0, 1], [1, 0], [1, 1]],
        [[1, 1], [1, 1], [0, 0]],
        [[0, 0], [1, 1], [1, 1]],
    ]
    schedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT)


def test_fully_available_group_meets_every_day():
    n, m, d, gMin, gMax = 4, 2, 3, 2, 4
    specificT = [[[1, 1] for _ in range(d)] for _ in range(n)]
    schedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT)
    # every person can attend one meeting on each of the d days
    assert attendee_count(schedule) == n * d


def test_nobody_is_scheduled_when_everyone_is_unavailable():
    n, m, d, gMin, gMax = 3, 2, 2, 2, 3
    specificT = [[[0, 0] for _ in range(d)] for _ in range(n)]
    schedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert attendee_count(schedule) == 0


def test_single_available_person_cannot_reach_minimum_group_size():
    n, m, d, gMin, gMax = 3, 1, 1, 2, 3
    specificT = [[[1]], [[0]], [[0]]]
    schedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, returnAllValues=True)

    assert attendee_count(schedule) == 0


def test_print_output_lists_attendees_and_wall_time(capsys):
    n, m, d, gMin, gMax = 4, 1, 1, 2, 4
    specificT = [[[1]] for _ in range(n)]
    maximizeTotalPeople(specificT, n, m, d, gMin, gMax,
                        printOutput=True, returnAllValues=True)

    printed = capsys.readouterr().out
    assert 'Day #0 Shift #0 Meeting #' in printed
    assert 'Person #0' in printed
    assert 'wall time' in printed
