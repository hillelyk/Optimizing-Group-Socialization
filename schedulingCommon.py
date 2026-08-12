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
import math
import random


def numberOfConcurrentMeetings(gMin, n):
    return math.ceil(n / gMin)


def generateRandomSpecificT(n, m, d):
    specificT = []
    for i in range(n):
        outerList = []
        for j in range(d):
            innerList = []
            for k in range(m):
                if random.random() < 0.5:
                    if random.random() < 0.2:
                        innerList.append(1)
                    else:
                        innerList.append(0)
                else:
                    if random.random() < 0.5:
                        innerList.append(1)
                    else:
                        innerList.append(0)
            outerList.append(innerList)
        specificT.append(outerList)
    return specificT


class SchedulingProblem:
    """Shared CP-SAT formulation of the meeting scheduling problem.

    Holds the model, the shift variables and the index ranges used by both
    objectives (maximizing total attendees and maximizing new people met).
    """

    def __init__(self, specificT, people, meetings, days, gMin, gMax):
        self.people = people
        self.meetings = meetings
        self.days = days
        self.gMin = gMin
        self.gMax = gMax

        self.all_people = range(people)
        self.all_shifts = range(meetings)
        self.all_days = range(days)
        self.all_concurrent_meetings = range(
            numberOfConcurrentMeetings(gMin, people))

        self.model = cp_model.CpModel()
        self.shifts = {}
        for n in self.all_people:
            for d in self.all_days:
                for s in self.all_shifts:
                    for c in self.all_concurrent_meetings:
                        self.shifts[(n, d, s, c)] = self.model.NewBoolVar(
                            'shift_%i%i%i%i' % (n, d, s, c))

        self._addAtMostOneMeetingPerDay()
        self._addMeetingSizeConstraints()
        self._addUnavailabilities(specificT)

    def _addAtMostOneMeetingPerDay(self):
        for n in self.all_people:
            for d in self.all_days:
                self.model.Add(
                    sum([self.shifts[(n, d, s, c)] for s in self.all_shifts
                         for c in self.all_concurrent_meetings]) <= 1)

    def _addMeetingSizeConstraints(self):
        # Each meeting must have either 0 or between gMin and gMax attendees
        possibleValues = [[0]]
        for i in range(self.gMin, self.gMax + 1, 1):
            possibleValues.append([i])

        for d in self.all_days:
            for s in self.all_shifts:
                for c in self.all_concurrent_meetings:
                    thisSum = self.model.NewIntVar(0, self.gMax,
                                                   'sum%i%i%i' % (d, s, c))
                    self.model.Add(thisSum == sum(
                        self.shifts[(n, d, s, c)] for n in self.all_people))
                    self.model.AddAllowedAssignments([thisSum], possibleValues)

    def _addUnavailabilities(self, specificT):
        for n in self.all_people:
            for d in self.all_days:
                for s in self.all_shifts:
                    if specificT[n][d][s] == 0:
                        for c in self.all_concurrent_meetings:
                            self.model.Add(self.shifts[(n, d, s, c)] == 0)

    def solve(self):
        solver = cp_model.CpSolver()
        solver.Solve(self.model)
        return solver

    def printSchedule(self, solver):
        for d in self.all_days:
            for s in self.all_shifts:
                for c in self.all_concurrent_meetings:
                    if sum(solver.Value(self.shifts[(n, d, s, c)])
                           for n in self.all_people) == 0:
                        continue
                    print('Day #' + str(d) + ' Shift #' + str(s) +
                          ' Meeting #' + str(c) + ' Attendees:')
                    for n in self.all_people:
                        if solver.Value(self.shifts[(n, d, s, c)]) == 1:
                            print('Person #' + str(n))
                    print()

        print()
        print('  - wall time       : %f s' % solver.WallTime())

    def attendanceMatrix(self, solver):
        """Returns attendance indexed as [day][shift][concurrent meeting][person]."""
        fullMatrix = []
        for d in self.all_days:
            dayList = []
            for s in self.all_shifts:
                shiftList = []
                for c in self.all_concurrent_meetings:
                    shiftList.append([
                        1 if solver.Value(self.shifts[(n, d, s, c)]) == 1 else 0
                        for n in self.all_people
                    ])
                dayList.append(shiftList)
            fullMatrix.append(dayList)
        return fullMatrix

    def result(self, solver, printOutput, returnTime, returnAllValues):
        if printOutput:
            self.printSchedule(solver)
        if returnAllValues:
            return self.attendanceMatrix(solver)
        if returnTime:
            return solver.WallTime()
