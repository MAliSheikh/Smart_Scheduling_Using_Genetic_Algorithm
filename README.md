Setup Parameters:

Population: 100 = Creates 100 different random schedules to test at once
Generations: 200 = Maximum 200 rounds of evolution/improvement
Mutation: 0.1 = 10% chance to randomly change each exam's time/room
Subjects: 8 = 8 courses need exam scheduling
Students: 10 = 10 students enrolled in various courses
Rooms: 4 = 4 rooms available for exams
Timeslots: 8 = 8 time slots available (Monday 9AM, Monday 2PM, etc.)

Evolution Results:

Gen 0 = Generation/Round 0 (the very first set of random schedules)
    Gen 0 = Generation/Round 0
    Think of it like evolution in nature:

    Generation 0 = The "parent" generation (first random schedules created)
    Generation 1 = Their "children" (new schedules created by combining best parents)
    Generation 2 = "Grandchildren" (even better schedules)
    And so on...

    Each generation tries to improve on the previous one by:

    Keeping the best schedules
    Combining good schedules (crossover)
    Making small random changes (mutation)

    In your case, Gen 0 found a perfect schedule right away, so no need for Gen 1, 2, 3... etc!
Best: 0 = Best schedule has 0 conflicts (perfect!)
Avg: 4.04 = Average schedule has ~4 conflicts
Perfect schedule found at generation 0! = Got lucky! Found a conflict-free schedule immediately in the first random batch

Final Result:

Fitness Score: 0 conflicts = No students have overlapping exams, no rooms double-booked
CONFLICT-FREE = Every student can attend all their exams without issues

Basically, the algorithm creates 100 random schedules, and by pure luck, one of them was already perfect on the first try! Usually it takes many generations to evolve a good schedule.