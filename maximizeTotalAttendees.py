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


def maximizeTotalPeople(specificT, people, meetings, days, gMin, gMax, printOutput = False, returnTime = True, returnAllValues = False):
    problem = SchedulingProblem(specificT, people, meetings, days, gMin, gMax)

    problem.model.Maximize(
        sum(problem.shifts[(n, d, s, c)] for n in problem.all_people
            for d in problem.all_days for s in problem.all_shifts
            for c in problem.all_concurrent_meetings))

    solver = problem.solve()
    return problem.result(solver, printOutput, returnTime, returnAllValues)


if __name__ == '__main__':  
    n = 10
    m = 2
    d = 20
    gMin = 4
    gMax = 10
    maximizeTotalPeople(generateRandomSpecificT(n, m, d), n, m, d, gMin, gMax, printOutput=True)
