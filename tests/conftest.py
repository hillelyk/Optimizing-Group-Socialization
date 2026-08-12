import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def assert_valid_schedule(schedule, n, m, d, gMin, gMax, specificT):
    """Check a returned schedule matrix against the problem's constraints.

    schedule is indexed as schedule[day][shift][concurrentMeeting][person].
    """
    assert len(schedule) == d
    for day in schedule:
        assert len(day) == m
        for shift in day:
            for meeting in shift:
                assert len(meeting) == n
                assert all(value in (0, 1) for value in meeting)
                size = sum(meeting)
                assert size == 0 or gMin <= size <= gMax

    for person in range(n):
        for day in range(d):
            attended = sum(schedule[day][shift][meeting][person]
                           for shift in range(m)
                           for meeting in range(len(schedule[day][shift])))
            assert attended <= 1
            for shift in range(m):
                if specificT[person][day][shift] == 0:
                    assert all(schedule[day][shift][meeting][person] == 0
                               for meeting in range(len(schedule[day][shift])))


def attendee_count(schedule):
    return sum(sum(meeting) for day in schedule for shift in day for meeting in shift)


def met_pairs(schedule):
    pairs = set()
    for day in schedule:
        for shift in day:
            for meeting in shift:
                attendees = [person for person, present in enumerate(meeting) if present]
                for i, a in enumerate(attendees):
                    for b in attendees[i + 1:]:
                        pairs.add((a, b))
    return pairs
