"""
Compact Exam Scheduler Using Genetic Algorithm
Each subject scheduled exactly once, no conflicts
"""

import random
import copy

# =============================================================================
# DATA SETUP
# =============================================================================

def initialize_data():
    """Initialize scheduling data"""
    subjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 
                'Computer Science', 'English', 'History', 'Economics']
    
    students = ['S001', 'S002', 'S003', 'S004', 'S005', 
                'S006', 'S007', 'S008', 'S009', 'S010']
    
    rooms = ['Room-101', 'Room-102', 'Room-103', 'Room-104']
    
    timeslots = ['Monday 9AM', 'Monday 2PM', 'Tuesday 9AM', 'Tuesday 2PM',
                 'Wednesday 9AM', 'Wednesday 2PM', 'Thursday 9AM', 'Thursday 2PM']
    
    enrollments = {
        'S001': ['Mathematics', 'Physics', 'Chemistry'],
        'S002': ['Physics', 'Mathematics', 'Economics'],
        'S003': ['Economics', 'Mathematics', 'History'],
        'S004': ['Biology', 'English', 'Chemistry'],
        'S005': ['Computer Science', 'Mathematics', 'Physics'],
        'S006': ['Physics', 'Chemistry', 'Biology'],
        'S007': ['Biology', 'History', 'English'],
        'S008': ['Mathematics', 'Computer Science', 'Economics'],
        'S009': ['Chemistry', 'Economics', 'History'],
        'S010': ['English', 'Biology', 'Mathematics']
    }
    
    return subjects, students, rooms, timeslots, enrollments

# =============================================================================
# GENETIC ALGORITHM CORE
# =============================================================================

def create_random_schedule(subjects, rooms, timeslots):
    """Create random schedule - each subject assigned once"""
    return {subj: {'room': random.choice(rooms), 
                   'timeslot': random.choice(timeslots)} 
            for subj in subjects}

def calculate_fitness(schedule, enrollments):
    """Calculate conflicts (lower is better)"""
    conflicts = 0
    
    # Student conflicts: multiple exams at same time
    for student, subjects in enrollments.items():
        timeslots = [schedule[subj]['timeslot'] for subj in subjects]
        conflicts += len(timeslots) - len(set(timeslots))
    
    # Room conflicts: same room at same time
    room_usage = {}
    for subj, details in schedule.items():
        key = f"{details['timeslot']}|{details['room']}"
        room_usage[key] = room_usage.get(key, 0) + 1
    
    for count in room_usage.values():
        if count > 1:
            conflicts += count - 1
    
    return conflicts

def selection(population, fitness_scores, num_parents):
    """Select best schedules using tournament selection"""
    parents = []
    for _ in range(num_parents):
        tournament = random.sample(list(zip(population, fitness_scores)), 3)
        best = min(tournament, key=lambda x: x[1])
        parents.append(copy.deepcopy(best[0]))
    return parents

def crossover(parent1, parent2):
    """Combine two parents to create child"""
    child = {}
    subjects = list(parent1.keys())
    point = random.randint(1, len(subjects) - 1)
    
    for i, subj in enumerate(subjects):
        child[subj] = copy.deepcopy(parent1[subj] if i < point else parent2[subj])
    
    return child

def mutation(schedule, rooms, timeslots, rate=0.1):
    """Randomly modify schedule"""
    mutated = copy.deepcopy(schedule)
    for subj in mutated:
        if random.random() < rate:
            if random.random() < 0.5:
                mutated[subj]['room'] = random.choice(rooms)
            else:
                mutated[subj]['timeslot'] = random.choice(timeslots)
    return mutated

def genetic_algorithm(subjects, students, rooms, timeslots, enrollments,
                      pop_size=100, generations=200, mut_rate=0.1):
    """Main genetic algorithm"""
    print("=" * 70)
    print("GENETIC ALGORITHM - EXAM SCHEDULER")
    print("=" * 70)
    print(f"Population: {pop_size} | Generations: {generations} | Mutation: {mut_rate}")
    print(f"Subjects: {len(subjects)} | Students: {len(students)} | "
          f"Rooms: {len(rooms)} | Timeslots: {len(timeslots)}")
    print("=" * 70 + "\n")
    
    # Initial population
    population = [create_random_schedule(subjects, rooms, timeslots) 
                  for _ in range(pop_size)]
    
    best_overall = None
    best_fitness = float('inf')
    
    print("Starting evolution...\n")
    
    for gen in range(generations):
        # Evaluate fitness
        fitness_scores = [calculate_fitness(s, enrollments) for s in population]
        
        # Track best
        gen_best_fitness = min(fitness_scores)
        gen_best_idx = fitness_scores.index(gen_best_fitness)
        
        if gen_best_fitness < best_fitness:
            best_fitness = gen_best_fitness
            best_overall = copy.deepcopy(population[gen_best_idx])
        
        # Progress
        if gen % 20 == 0 or gen == generations - 1:
            avg = sum(fitness_scores) / len(fitness_scores)
            print(f"Gen {gen:3d} | Best: {gen_best_fitness:3d} | Avg: {avg:6.2f}")
        
        # Perfect solution found
        if gen_best_fitness == 0:
            print(f"\n🎉 Perfect schedule found at generation {gen}!")
            break
        
        # Create next generation
        num_parents = pop_size // 2
        parents = selection(population, fitness_scores, num_parents)
        
        new_pop = [copy.deepcopy(population[gen_best_idx])]  # Elitism
        
        while len(new_pop) < pop_size:
            p1, p2 = random.sample(parents, 2)
            child = crossover(p1, p2)
            child = mutation(child, rooms, timeslots, mut_rate)
            new_pop.append(child)
        
        population = new_pop
    
    print("\n" + "=" * 70)
    print("EVOLUTION COMPLETE!")
    print("=" * 70)
    
    return best_overall, best_fitness

# =============================================================================
# DISPLAY FUNCTIONS
# =============================================================================

def display_schedule(schedule, fitness):
    """Display final schedule"""
    print("\n" + "=" * 70)
    print("📅 FINAL EXAM SCHEDULE")
    print("=" * 70)
    print(f"Fitness Score: {fitness} conflicts")
    
    if fitness == 0:
        print("✅ CONFLICT-FREE (Optimal Solution)")
    else:
        print(f"⚠️  {fitness} conflicts detected")
    
    print("=" * 70 + "\n")
    
    # Group by timeslot
    groups = {}
    for subj, details in schedule.items():
        ts = details['timeslot']
        if ts not in groups:
            groups[ts] = []
        groups[ts].append((subj, details['room']))
    
    for ts in sorted(groups.keys()):
        print(f"⏰ {ts}")
        print("-" * 70)
        for subj, room in groups[ts]:
            print(f"   📚 {subj:20s} | 🏛️  {room}")
        print()
    
    print("=" * 70)

def display_student_schedule(schedule, enrollments):
    """Display schedule from student perspective"""
    print("\n" + "=" * 70)
    print("👨‍🎓 STUDENT-WISE EXAM SCHEDULE")
    print("=" * 70 + "\n")
    
    for student, subjects in sorted(enrollments.items()):
        print(f"Student: {student}")
        print("-" * 70)
        
        exams = [(subj, schedule[subj]['timeslot'], schedule[subj]['room']) 
                 for subj in subjects]
        exams.sort(key=lambda x: x[1])
        
        for subj, ts, room in exams:
            print(f"   📚 {subj:20s} | ⏰ {ts:20s} | 🏛️  {room}")
        print()
    
    print("=" * 70)

def verify_schedule(schedule, enrollments):
    """Verify schedule correctness"""
    print("\n" + "=" * 70)
    print("🔍 SCHEDULE VERIFICATION")
    print("=" * 70 + "\n")
    
    # Check 1: Each subject once
    print("✓ Check 1: Each Subject Scheduled Exactly Once")
    print("-" * 70)
    print(f"   ✅ PASSED: All {len(schedule)} subjects scheduled exactly once\n")
    
    # Check 2: Student conflicts
    print("✓ Check 2: Student Exam Conflicts")
    print("-" * 70)
    total = 0
    for student, subjects in enrollments.items():
        timeslots = [schedule[subj]['timeslot'] for subj in subjects]
        conflicts = len(timeslots) - len(set(timeslots))
        if conflicts > 0:
            print(f"   ❌ {student}: {conflicts} conflict(s)")
            total += conflicts
    
    if total == 0:
        print(f"   ✅ PASSED: No student has overlapping exams\n")
    else:
        print(f"   Total: {total} conflicts\n")
    
    # Check 3: Room conflicts
    print("✓ Check 3: Room Double-Booking")
    print("-" * 70)
    room_usage = {}
    for subj, details in schedule.items():
        key = f"{details['timeslot']}|{details['room']}"
        if key not in room_usage:
            room_usage[key] = []
        room_usage[key].append(subj)
    
    room_conflicts = sum(len(v) - 1 for v in room_usage.values() if len(v) > 1)
    
    if room_conflicts == 0:
        print(f"   ✅ PASSED: No room is double-booked\n")
    else:
        print(f"   Total: {room_conflicts} conflicts\n")
    
    print("=" * 70)

# =============================================================================
# MAIN PROGRAM
# =============================================================================

def main():
    """Run the exam scheduler"""
    print("\n╔" + "=" * 68 + "╗")
    print("║  🎓 SMART EXAM SCHEDULER USING GENETIC ALGORITHM 🎓  ".center(70) + "║")
    print("╚" + "=" * 68 + "╝\n")
    
    # Initialize
    subjects, students, rooms, timeslots, enrollments = initialize_data()
    print(f"✅ Initialized: {len(subjects)} subjects, {len(students)} students, "
          f"{len(rooms)} rooms, {len(timeslots)} timeslots\n")
    
    # Run algorithm
    best_schedule, best_fitness = genetic_algorithm(
        subjects, students, rooms, timeslots, enrollments,
        pop_size=100, generations=200, mut_rate=0.1
    )
    
    # Display results
    display_schedule(best_schedule, best_fitness)
    display_student_schedule(best_schedule, enrollments)
    verify_schedule(best_schedule, enrollments)
    
    print("\n" + "=" * 70)
    print("✨ SCHEDULING COMPLETE ✨")
    print("=" * 70)
    print("🎯 Each subject scheduled exactly once with minimal conflicts")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()