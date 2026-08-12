# Copyright 2021 Hillel Koslowe

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.



from ortools.sat.python import cp_model


class SchedulingError(Exception):
    """Base class for errors raised while building or solving a schedule."""


class InvalidInputError(SchedulingError, ValueError):
    """The scheduling inputs are inconsistent or out of range."""


class NoScheduleFoundError(SchedulingError):
    """The solver could not produce a schedule for the given inputs."""


def validateSchedulingInputs(specificT, people, meetings, days, gMin, gMax):
    if people <= 0:
        raise InvalidInputError('number of people must be positive, got %r' % people)
    if meetings <= 0:
        raise InvalidInputError('number of meetings per day must be positive, got %r' % meetings)
    if days <= 0:
        raise InvalidInputError('number of days must be positive, got %r' % days)
    if gMin <= 0:
        raise InvalidInputError('minimum group size must be positive, got %r' % gMin)
    if gMax < gMin:
        raise InvalidInputError(
            'maximum group size (%r) must be at least the minimum group size (%r)' % (gMax, gMin))

    if len(specificT) != people:
        raise InvalidInputError(
            'availability matrix has %d rows but %d people were declared' % (len(specificT), people))
    for n in range(people):
        if len(specificT[n]) != days:
            raise InvalidInputError(
                'availability for person #%d covers %d days but %d days were declared'
                % (n, len(specificT[n]), days))
        for d in range(days):
            if len(specificT[n][d]) != meetings:
                raise InvalidInputError(
                    'availability for person #%d on day #%d covers %d meetings but %d were declared'
                    % (n, d, len(specificT[n][d]), meetings))


def solveOrRaise(solver, model):
    """Solves the model, raising instead of leaving an unusable solver behind."""
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise NoScheduleFoundError(
            'solver did not find a schedule (status: %s)' % solver.StatusName(status))
    return status
