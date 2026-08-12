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



import csv
import sys

from maximizeTotalAttendees import maximizeTotalPeople
from maximizeNewPeopleMet import maximizeNewPeople
from solverUtils import InvalidInputError, SchedulingError

INPUT_FILE = 'schedulingTemplate.csv'
OUTPUT_FILE = 'outputTemplate.csv'

OBJECTIVE_LABEL = 'total people (total) or new people (new)'
LABEL_ROW = 0
SETTINGS_ROW = 1
DATE_ROW = 3
TIME_ROW = 4
FIRST_PERSON_ROW = 7


def readRows(path):
    with open(path, 'r', newline='', encoding='utf-8-sig') as thisFile:
        return [row for row in csv.reader(thisFile)]


def cell(rows, row, column, description):
    if row >= len(rows):
        raise InvalidInputError('%s is missing: the file has only %d rows' % (description, len(rows)))
    if column >= len(rows[row]):
        raise InvalidInputError(
            '%s is missing: row %d has only %d columns' % (description, row + 1, len(rows[row])))
    return rows[row][column].strip()


def positiveInt(rows, row, column, description):
    value = cell(rows, row, column, description)
    if not value:
        raise InvalidInputError('%s is empty (row %d, column %d)' % (description, row + 1, column + 1))
    try:
        number = int(value)
    except ValueError:
        raise InvalidInputError(
            '%s must be a whole number, got %r (row %d, column %d)'
            % (description, value, row + 1, column + 1)) from None
    if number <= 0:
        raise InvalidInputError('%s must be positive, got %d' % (description, number))
    return number


def readObjective(rows):
    labels = [label.strip().lower() for label in rows[LABEL_ROW]] if LABEL_ROW < len(rows) else []
    if OBJECTIVE_LABEL not in labels:
        raise InvalidInputError(
            'could not find the %r column in the header row of %s' % (OBJECTIVE_LABEL, INPUT_FILE))
    objective = cell(rows, SETTINGS_ROW, labels.index(OBJECTIVE_LABEL), 'objective').lower()
    if objective not in ('new', 'total'):
        raise InvalidInputError(
            "objective must be 'New' or 'Total', got %r" % objective)
    return objective


def readSettings(rows):
    n = positiveInt(rows, SETTINGS_ROW, 1, 'number of people')
    d = positiveInt(rows, SETTINGS_ROW, 2, 'number of days')
    m = positiveInt(rows, SETTINGS_ROW, 3, 'meetings per day')
    gMin = positiveInt(rows, SETTINGS_ROW, 4, 'minimum group size')
    gMax = positiveInt(rows, SETTINGS_ROW, 5, 'maximum group size')
    if gMax < gMin:
        raise InvalidInputError(
            'maximum group size (%d) must be at least the minimum group size (%d)' % (gMax, gMin))
    return n, d, m, gMin, gMax


def readSchedule(rows, d, m):
    dates = [cell(rows, DATE_ROW, i, 'date for day #%d' % ((i - 2) // m)) for i in range(2, d * m + 2, m)]
    times = [cell(rows, TIME_ROW, i, 'time for meeting #%d' % (i - 2)) for i in range(2, d * m + 2)]
    for i, date in enumerate(dates):
        if not date:
            raise InvalidInputError('the date for day #%d is empty' % i)
    for i, time in enumerate(times):
        if not time:
            raise InvalidInputError('the time for meeting #%d is empty' % i)
    return dates, times


def readAvailabilities(rows, n, d, m):
    names = []
    specificT = []
    for i in range(n):
        row = FIRST_PERSON_ROW + i
        name = cell(rows, row, 1, 'name of person #%d' % i)
        if not name:
            raise InvalidInputError('the name of person #%d is empty (row %d)' % (i, row + 1))
        names.append(name)
        personList = []
        for j in range(d):
            dayList = []
            for k in range(m):
                availability = cell(
                    rows, row, j * m + k + 2,
                    "availability of %s on day #%d, meeting #%d" % (name, j, k))
                dayList.append(1 if availability else 0)
            personList.append(dayList)
        specificT.append(personList)
    if len(names) != len(set(names)):
        raise InvalidInputError('the input contains duplicate names, which the output cannot represent')
    return names, specificT


def writeSchedule(path, names, dates, times, fullSchedule, m):
    with open(path, 'w', newline='') as writeFile:
        withBlanks = ['Date', 'Time']
        withBlanks.extend(names)
        writer = csv.DictWriter(writeFile, fieldnames = withBlanks)
        writer.writeheader()

        for d, dayList in enumerate(fullSchedule):
            for s, shiftList in enumerate(dayList):
                for concurrentList in shiftList:
                    if sum(concurrentList) == 0: # nobody attends this meeting
                        continue
                    row = {'Date': dates[d], 'Time': times[d * m + s]}
                    for person, attending in enumerate(concurrentList):
                        if attending == 1:
                            row[names[person]] = 1
                    writer.writerow(row)


def main():
    try:
        rows = readRows(INPUT_FILE)
    except OSError as error:
        raise SchedulingError('could not read %s: %s' % (INPUT_FILE, error)) from error

    objective = readObjective(rows)
    n, d, m, gMin, gMax = readSettings(rows)
    dates, times = readSchedule(rows, d, m)
    names, specificT = readAvailabilities(rows, n, d, m)

    if objective == 'new':
        fullSchedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, printOutput=True, returnAllValues=True)
    else:
        fullSchedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, printOutput=True, returnAllValues=True)

    if not fullSchedule:
        raise SchedulingError('the solver returned an empty schedule')

    try:
        writeSchedule(OUTPUT_FILE, names, dates, times, fullSchedule, m)
    except OSError as error:
        raise SchedulingError('could not write %s: %s' % (OUTPUT_FILE, error)) from error


if __name__ == '__main__':
    try:
        main()
    except SchedulingError as error:
        print('Error: %s' % error, file=sys.stderr)
        sys.exit(1)
