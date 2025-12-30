import random
import copy

print("=" * 70)
print("DRY RUN: EXAM SCHEDULER GENETIC ALGORITHM (2 ITERATIONS)")
print("=" * 70)

# =============================================================================
# STEP 1: SETUP DATA
# =============================================================================
print("\n📚 STEP 1: SETUP DATA")
print("-" * 70)

subjects = ['Math', 'Physics', 'Chemistry']
students = ['S1', 'S2', 'S3', 'S4', 'S5']
rooms = {'R1': 3, 'R2': 3}  # 3 seats each
timeslots = ['Mon-9AM', 'Mon-2PM', 'Tue-9AM']

enrollments = {
    'S1': ['Math', 'Physics'],
    'S2': ['Math', 'Chemistry'],
    'S3': ['Physics', 'Chemistry'],
    'S4': ['Math', 'Physics'],
    'S5': ['Chemistry', 'Physics']
}

print(f"Subjects: {subjects}")
print(f"Students: {students}")
print(f"Rooms: {rooms}")
print(f"Timeslots: {timeslots}")
print(f"\nEnrollments:")
for student, subs in enrollments.items():
    print(f"  {student}: {subs}")

# Count students per subject
subject_counts = {}
for subs in enrollments.values():
    for s in subs:
        subject_counts[s] = subject_counts.get(s, 0) + 1

print(f"\nStudents per subject: {subject_counts}")

# =============================================================================
# STEP 2: CREATE INITIAL POPULATION
# =============================================================================
print("\n\n📊 STEP 2: CREATE INITIAL POPULATION (3 schedules)")
print("-" * 70)

random.seed(42)

def create_schedule():
    schedule = {}
    for subj in subjects:
        needed = subject_counts[subj]
        rooms_needed = 1 if needed <= 3 else 2
        schedule[subj] = {
            'rooms': random.sample(list(rooms.keys()), rooms_needed),
            'time': random.choice(timeslots)
        }
    return schedule

population = [create_schedule() for _ in range(3)]

for i, schedule in enumerate(population):
    print(f"\nSchedule {i+1}:")
    for subj, details in schedule.items():
        print(f"  {subj:10s} -> {details['time']:10s} in {','.join(details['rooms'])}")

# =============================================================================
# TRACE TABLE HEADER
# =============================================================================
print("\n\n📋 TRACE TABLE")
print("=" * 70)
print(f"{'Iteration':<10} {'Schedule':<10} {'Math':<15} {'Physics':<15} {'Chemistry':<15} {'Fitness':<10}")
print("-" * 70)

def print_trace_row(iteration, schedule_num, schedule, fitness):
    math_str = f"{schedule['Math']['time']},{','.join(schedule['Math']['rooms'])}"
    physics_str = f"{schedule['Physics']['time']},{','.join(schedule['Physics']['rooms'])}"
    chem_str = f"{schedule['Chemistry']['time']},{','.join(schedule['Chemistry']['rooms'])}"
    print(f"{iteration:<10} {schedule_num:<10} {math_str:<15} {physics_str:<15} {chem_str:<15} {fitness:<10}")

# =============================================================================
# FITNESS CALCULATION FUNCTION
# =============================================================================
def calculate_fitness(schedule, show_details=False):
    conflicts = 0
    
    if show_details:
        print("\nStudent conflicts:")
    
    for student, subs in enrollments.items():
        times = [schedule[s]['time'] for s in subs]
        student_conflicts = len(times) - len(set(times))
        conflicts += student_conflicts
        if show_details and student_conflicts > 0:
            print(f"  ❌ {student}: {subs} -> {times} (CONFLICT!)")
    
    if show_details:
        print("\nRoom conflicts:")
    
    usage = {}
    for subj, details in schedule.items():
        for room in details['rooms']:
            key = f"{details['time']}|{room}"
            usage[key] = usage.get(key, 0) + 1
    
    for key, count in usage.items():
        if count > 1:
            if show_details:
                print(f"  ❌ {key} used {count} times (CONFLICT!)")
            conflicts += count - 1
    
    if show_details:
        print(f"\n→ Total Conflicts: {conflicts}")
    
    return conflicts

# =============================================================================
# ITERATION 0: INITIAL POPULATION
# =============================================================================
print("\n" + "=" * 70)
print("ITERATION 0: INITIAL POPULATION")
print("=" * 70)

fitness_scores = []
for i, schedule in enumerate(population):
    fitness = calculate_fitness(schedule)
    fitness_scores.append(fitness)
    print_trace_row("Initial", f"Sch-{i+1}", schedule, fitness)

print("\n🔍 Detailed fitness check for Schedule 1:")
calculate_fitness(population[0], show_details=True)

best_idx = fitness_scores.index(min(fitness_scores))
print(f"\n✅ Best Schedule: Sch-{best_idx+1} with fitness {fitness_scores[best_idx]}")

# =============================================================================
# ITERATION 1
# =============================================================================
print("\n\n" + "=" * 70)
print("ITERATION 1: SELECTION → CROSSOVER → MUTATION")
print("=" * 70)

print("\n🎯 SELECTION: Choose best schedules as parents")
parent1 = copy.deepcopy(population[best_idx])
parent2 = copy.deepcopy(population[best_idx])
print(f"Parent 1 = Schedule {best_idx+1}")
print(f"Parent 2 = Schedule {best_idx+1}")

print("\n🔀 CROSSOVER: Combine parents at point 1")
child1 = {}
crossover_point = 1
for i, subj in enumerate(subjects):
    if i < crossover_point:
        child1[subj] = copy.deepcopy(parent1[subj])
        print(f"  {subj} <- Parent 1")
    else:
        child1[subj] = copy.deepcopy(parent2[subj])
        print(f"  {subj} <- Parent 2")

print("\n🔬 MUTATION: Change Physics timeslot")
print(f"  Before: Physics -> {child1['Physics']['time']}")
child1['Physics']['time'] = 'Tue-9AM'
print(f"  After:  Physics -> {child1['Physics']['time']}")

# Create new population
new_population = [
    copy.deepcopy(population[best_idx]),  # Keep best (elitism)
    child1,
    create_schedule()  # Random new schedule
]

print("\n📊 NEW POPULATION:")
new_fitness_scores = []
for i, schedule in enumerate(new_population):
    fitness = calculate_fitness(schedule)
    new_fitness_scores.append(fitness)
    print_trace_row("Iter-1", f"Sch-{i+1}", schedule, fitness)

print("\n🔍 Detailed fitness check for new Schedule 2:")
calculate_fitness(new_population[1], show_details=True)

new_best_idx = new_fitness_scores.index(min(new_fitness_scores))
print(f"\n✅ Best Schedule: Sch-{new_best_idx+1} with fitness {new_fitness_scores[new_best_idx]}")

# =============================================================================
# ITERATION 2
# =============================================================================
print("\n\n" + "=" * 70)
print("ITERATION 2: SELECTION → CROSSOVER → MUTATION")
print("=" * 70)

population = new_population
fitness_scores = new_fitness_scores
best_idx = new_best_idx

print("\n🎯 SELECTION: Choose best schedules as parents")
parent1 = copy.deepcopy(population[best_idx])
parent2 = copy.deepcopy(population[(best_idx + 1) % 3])
print(f"Parent 1 = Schedule {best_idx+1}")
print(f"Parent 2 = Schedule {(best_idx + 1) % 3 + 1}")

print("\n🔀 CROSSOVER: Combine parents at point 2")
child2 = {}
crossover_point = 2
for i, subj in enumerate(subjects):
    if i < crossover_point:
        child2[subj] = copy.deepcopy(parent1[subj])
        print(f"  {subj} <- Parent 1")
    else:
        child2[subj] = copy.deepcopy(parent2[subj])
        print(f"  {subj} <- Parent 2")

print("\n🔬 MUTATION: Change Math timeslot")
print(f"  Before: Math -> {child2['Math']['time']}")
child2['Math']['time'] = 'Mon-2PM'
print(f"  After:  Math -> {child2['Math']['time']}")

# Create new population
final_population = [
    copy.deepcopy(population[best_idx]),  # Keep best
    child2,
    create_schedule()  # Random
]

print("\n📊 NEW POPULATION:")
final_fitness_scores = []
for i, schedule in enumerate(final_population):
    fitness = calculate_fitness(schedule)
    final_fitness_scores.append(fitness)
    print_trace_row("Iter-2", f"Sch-{i+1}", schedule, fitness)

print("\n🔍 Detailed fitness check for new Schedule 2:")
calculate_fitness(final_population[1], show_details=True)

final_best_idx = final_fitness_scores.index(min(final_fitness_scores))
print(f"\n✅ Best Schedule: Sch-{final_best_idx+1} with fitness {final_fitness_scores[final_best_idx]}")

# =============================================================================
# COMPLETE TRACE TABLE
# =============================================================================
print("\n\n" + "=" * 70)
print("📊 COMPLETE TRACE TABLE SUMMARY")
print("=" * 70)
print(f"{'Iteration':<10} {'Schedule':<10} {'Math':<15} {'Physics':<15} {'Chemistry':<15} {'Fitness':<10}")
print("-" * 70)

# Initial
for i, schedule in enumerate([population[0], population[1], population[2]]):
    fitness = calculate_fitness(schedule)
    print_trace_row("Initial", f"Sch-{i+1}", schedule, fitness)

print("-" * 70)

# Iteration 1
for i, schedule in enumerate(new_population):
    fitness = calculate_fitness(schedule)
    print_trace_row("Iter-1", f"Sch-{i+1}", schedule, fitness)

print("-" * 70)

# Iteration 2
for i, schedule in enumerate(final_population):
    fitness = calculate_fitness(schedule)
    print_trace_row("Iter-2", f"Sch-{i+1}", schedule, fitness)

# =============================================================================
# FINAL SUMMARY
# =============================================================================
print("\n\n" + "=" * 70)
print("🎉 FINAL SUMMARY")
print("=" * 70)
print("\n📈 Fitness Progress:")
print(f"  Initial Best:     {min([calculate_fitness(s) for s in [population[0], population[1], population[2]]])} conflicts")
print(f"  After Iteration 1: {min(new_fitness_scores)} conflicts")
print(f"  After Iteration 2: {min(final_fitness_scores)} conflicts")

print("\n🏆 BEST FINAL SCHEDULE:")
best_final = final_population[final_best_idx]
for subj, details in best_final.items():
    print(f"  {subj:10s} -> {details['time']:10s} in {','.join(details['rooms'])}")
print(f"\n  Total Conflicts: {final_fitness_scores[final_best_idx]}")

if min(final_fitness_scores) == 0:
    print("\n✅ PERFECT! Zero conflicts found!")
else:
    print(f"\n⚠️  Still has conflicts. Need more iterations to improve.")

print("\n📝 HOW GENETIC ALGORITHM WORKS:")
print("  1. Start with random schedules")
print("  2. Calculate fitness (count conflicts)")
print("  3. Select best schedules as parents")
print("  4. Combine parents (crossover)")
print("  5. Apply random changes (mutation)")
print("  6. Repeat until perfect schedule found")
print("=" * 70)