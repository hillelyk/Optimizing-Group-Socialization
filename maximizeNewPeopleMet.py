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



from schedulingCommon import (SchedulingProblem, generateRandomSpecificT,
                              numberOfConcurrentMeetings)


def maximizeNewPeople(specificT, people, meetings, days, gMin, gMax, printOutput = False, returnTime = True, returnAllValues = False):
    problem = SchedulingProblem(specificT, people, meetings, days, gMin, gMax)
    model = problem.model
    shifts = problem.shifts

    # create and define 'A has met B' variables
    aHasMetB = {}
    for i in problem.all_people:
        for j in range(i + 1, people, 1):
            aHasMetB[(i, j)] = model.NewIntVar(0, 1, 'met_%ii%ij' % (i, j)) # i and j meet at some point

    for d in problem.all_days:
        for s in problem.all_shifts:
            for c in problem.all_concurrent_meetings:
                for i in problem.all_people:
                    for j in range(i + 1, people, 1):
                        aHasMetB[(d, s, c, i, j)] = model.NewIntVar(0, 1, 'met_%i%i%i%i%i' % (d, s, c, i, j)) # i and j meet at day d, shift s, meeting c

                        # if both i and j are at the same meeting, then aHasMetB[(d, s, c, i, j)] = 1 * 1 = 1                
                        model.AddMultiplicationEquality(aHasMetB[(d, s, c, i, j)], [shifts[(i, d, s, c)], shifts[(j, d, s, c)]])

    # aHasMetB[(i, j)] is true (1) so long as i and j met at least once
    for i in problem.all_people:
        for j in range(i + 1, people, 1):
            model.AddMaxEquality(aHasMetB[(i, j)], [aHasMetB[(d, s, c, i, j)] for d in problem.all_days
                    for s in problem.all_shifts for c in problem.all_concurrent_meetings])

    model.Maximize(
        sum(aHasMetB[i, j] for i in problem.all_people for j in range(i + 1, people, 1)))

    solver = problem.solve()

    if printOutput:
        # Print who has met whom
        for i in problem.all_people:
            for j in range(i + 1, people, 1):
                print(i, j, solver.Value(aHasMetB[(i, j)]))

    return problem.result(solver, printOutput, returnTime, returnAllValues)


if __name__ == '__main__':  
    n = 7
    m = 2
    d = 20
    gMin = 2
    gMax = 13
    maximizeNewPeople(generateRandomSpecificT(n, m, d), n, m, d, gMin, gMax, printOutput=True, returnTime = False, returnAllValues=True)
