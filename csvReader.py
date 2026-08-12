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
from maximizeTotalAttendees import maximizeTotalPeople, generateRandomSpecificT
from maximizeNewPeopleMet import maximizeNewPeople

# The scheduling problem grows as people * days * meetings * concurrent meetings,
# so cap the inputs to keep an oversized spreadsheet from exhausting memory.
MAX_PEOPLE = 200
MAX_DAYS = 366
MAX_MEETINGS_PER_DAY = 24
FORMULA_PREFIXES = ('=', '+', '-', '@', '\t', '\r')


def parseCount(value, label, maximum, minimum = 1):
    try:
        count = int(value.strip())
    except (AttributeError, ValueError):
        raise ValueError('%s must be an integer, got %r' % (label, value))
    if count < minimum or count > maximum:
        raise ValueError('%s must be between %i and %i, got %i' % (label, minimum, maximum, count))
    return count


def sanitizeCell(value):
    """Neutralize spreadsheet formulas so untrusted names cannot execute in the output file."""
    text = value.strip()
    if text.startswith(FORMULA_PREFIXES):
        return "'" + text
    return text


def readRow(thisFile, expectedLength, label):
    row = thisFile.readline().split(',')
    if len(row) < expectedLength:
        raise ValueError('%s has %i columns, expected at least %i' % (label, len(row), expectedLength))
    return row


with open('schedulingTemplate.csv', 'r') as thisFile:
    thisFile.readline()
    header = readRow(thisFile, 7, 'Configuration row')
    n = parseCount(header[1], 'Number of people', MAX_PEOPLE)
    d = parseCount(header[2], 'Number of days', MAX_DAYS)
    m = parseCount(header[3], 'Meetings per day', MAX_MEETINGS_PER_DAY)
    gMin = parseCount(header[4], 'Minimum group size', n)
    gMax = parseCount(header[5], 'Maximum group size', n, minimum = gMin)
    objective = header[6]

    thisFile.readline()
    dateRow = readRow(thisFile, d * m + 2, 'Date row')
    dates = [sanitizeCell(dateRow[i]) for i in range(2, d * m + 2, m)]

    timeRow = readRow(thisFile, d * m + 2, 'Time row')
    times = [sanitizeCell(timeRow[i]) for i in range(2, len(timeRow))]

    thisFile.readline()
    thisFile.readline()
    names = []
    specificT = []
    for i in range(n):
        thisPerson = readRow(thisFile, d * m + 2, 'Row for person #%i' % (i + 1))
        names.append(sanitizeCell(thisPerson[1]))
        personList = []
        for j in range(d):
            dayList = []
            for k in range(m):
                if len(thisPerson[j * m + k + 2].strip()) > 0:
                    dayList.append(1)
                else:
                    dayList.append(0)
            personList.append(dayList)
        specificT.append(personList)

if len(set(names)) != len(names):
    raise ValueError('Each person must have a unique name')

if objective.strip().lower() == 'new':
    fullSchedule = maximizeNewPeople(specificT, n, m, d, gMin, gMax, printOutput=True, returnAllValues=True)
else:
    fullSchedule = maximizeTotalPeople(specificT, n, m, d, gMin, gMax, printOutput=True, returnAllValues=True)

def dim(a):
    if type(a) != list:
        return []
    return [len(a)] + dim(a[0])

dimensions = dim(fullSchedule)

with open('outputTemplate.csv', 'w') as writeFile:
    withBlanks = ['Date', 'Time']
    withBlanks.extend(names)
    writer = csv.DictWriter(writeFile, fieldnames = withBlanks)
    writer.writeheader()

    days = dimensions[0]
    meetingTimes = dimensions[1]
    concurrentMeetings = dimensions[2]
    attendance = dimensions[3]

    for d in range(days):
        for m in range(meetingTimes):
            for c in range(concurrentMeetings):
                if sum(fullSchedule[d][m][c]) == 0: # nobody attends this meeting
                    continue
                row = {}
                row['Date'] = dates[d]
                row['Time'] = times[d * meetingTimes + m]
                for person in range(attendance):
                    if fullSchedule[d][m][c][person] == 1:
                        row[names[person]] = 1
                writer.writerow(row)




    

