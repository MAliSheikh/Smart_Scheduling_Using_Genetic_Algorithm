import random
import copy

# =============================================================================
# DATA SETUP
# =============================================================================

def initialize_data():
    """Initialize scheduling data"""
    subjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 
                'Computer Science', 'English', 'History', 'Economics']
    
    # 30 students
    students = [f'S{i:03d}' for i in range(1, 31)]
    
    # Each room has 25 seats
    rooms = {
        'Room-101': 25,
        'Room-102': 25,
        'Room-103': 25,
        'Room-104': 25
    }
    
    timeslots = ['Monday 9AM', 'Monday 2PM', 'Tuesday 9AM', 'Tuesday 2PM',
                 'Wednesday 9AM', 'Wednesday 2PM', 'Thursday 9AM', 'Thursday 2PM']
    
    # Each student enrolled in at least 4 subjects
    enrollments = {
        'S001': ['Mathematics', 'Physics', 'Chemistry', 'Biology'],
        'S002': ['Physics', 'Mathematics', 'Economics', 'Computer Science'],
        'S003': ['Economics', 'Mathematics', 'History', 'English'],
        'S004': ['Biology', 'English', 'Chemistry', 'Physics'],
        'S005': ['Computer Science', 'Mathematics', 'Physics', 'Chemistry'],
        'S006': ['Physics', 'Chemistry', 'Biology', 'Mathematics'],
        'S007': ['Biology', 'History', 'English', 'Economics'],
        'S008': ['Mathematics', 'Computer Science', 'Economics', 'History'],
        'S009': ['Chemistry', 'Economics', 'History', 'English'],
        'S010': ['English', 'Biology', 'Mathematics', 'Physics'],
        'S011': ['Mathematics', 'Physics', 'Chemistry', 'Computer Science'],
        'S012': ['Biology', 'Chemistry', 'Physics', 'English'],
        'S013': ['Computer Science', 'Mathematics', 'Economics', 'Physics'],
        'S014': ['History', 'English', 'Economics', 'Biology'],
        'S015': ['Mathematics', 'Chemistry', 'Biology', 'Physics'],
        'S016': ['Physics', 'Computer Science', 'Mathematics', 'Chemistry'],
        'S017': ['Economics', 'History', 'English', 'Mathematics'],
        'S018': ['Biology', 'Chemistry', 'Mathematics', 'English'],
        'S019': ['Computer Science', 'Physics', 'Mathematics', 'Economics'],
        'S020': ['Chemistry', 'Biology', 'Physics', 'History'],
        'S021': ['Mathematics', 'English', 'Economics', 'Computer Science'],
        'S022': ['Physics', 'Chemistry', 'Biology', 'History'],
        'S023': ['Computer Science', 'Mathematics', 'Physics', 'English'],
        'S024': ['Biology', 'Chemistry', 'Economics', 'Mathematics'],
        'S025': ['History', 'English', 'Mathematics', 'Physics'],
        'S026': ['Chemistry', 'Physics', 'Computer Science', 'Biology'],
        'S027': ['Mathematics', 'Economics', 'History', 'Chemistry'],
        'S028': ['Biology', 'English', 'Physics', 'Computer Science'],
        'S029': ['Mathematics', 'Chemistry', 'Physics', 'Economics'],
        'S030': ['Computer Science', 'Biology', 'English', 'Mathematics']
    }
    
    return subjects, students, rooms, timeslots, enrollments

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def count_students_per_subject(enrollments):
    """Count how many students enrolled in each subject"""
    subject_counts = {}
    for student, subjects in enrollments.items():
        for subj in subjects:
            subject_counts[subj] = subject_counts.get(subj, 0) + 1
    return subject_counts

# =============================================================================
# GENETIC ALGORITHM
# =============================================================================

def create_random_schedule(subjects, rooms, timeslots, enrollments):
    """Create random schedule with multiple rooms if needed"""
    room_list = list(rooms.keys()) if isinstance(rooms, dict) else rooms
    subject_counts = count_students_per_subject(enrollments)
    
    schedule = {}
    for subj in subjects:
        students_needed = subject_counts.get(subj, 0)
        room_capacity = 25  # Each room has 25 seats
        
        # If more students than one room, allocate multiple rooms
        rooms_needed = (students_needed + room_capacity - 1) // room_capacity
        rooms_needed = min(rooms_needed, len(room_list))  # Can't exceed available rooms
        
        selected_rooms = random.sample(room_list, rooms_needed)
        schedule[subj] = {
            'rooms': selected_rooms,  # Now a list of rooms
            'timeslot': random.choice(timeslots)
        }
    
    return schedule

def calculate_fitness(schedule, enrollments, rooms):
    """Calculate conflicts (lower = better)"""
    conflicts = 0
    subject_counts = count_students_per_subject(enrollments)
    
    # Student conflicts: same student, multiple exams at same time
    for student, subjects in enrollments.items():
        timeslots = [schedule[subj]['timeslot'] for subj in subjects]
        conflicts += len(timeslots) - len(set(timeslots))
    
    # Room conflicts: same room used by multiple exams at same time
    room_usage = {}
    for subj, details in schedule.items():
        for room in details['rooms']:
            key = f"{details['timeslot']}|{room}"
            room_usage[key] = room_usage.get(key, 0) + 1
    
    for count in room_usage.values():
        if count > 1:
            conflicts += count - 1
    
    # Capacity check: total capacity of allocated rooms
    for subj, details in schedule.items():
        students_needed = subject_counts.get(subj, 0)
        total_capacity = sum(rooms[r] for r in details['rooms'])
        if students_needed > total_capacity:
            conflicts += students_needed - total_capacity
    
    return conflicts

def selection(population, fitness_scores, num_parents):
    """Tournament selection"""
    parents = []
    for _ in range(num_parents):
        tournament = random.sample(list(zip(population, fitness_scores)), 3)
        best = min(tournament, key=lambda x: x[1])
        parents.append(copy.deepcopy(best[0]))
    return parents

def crossover(parent1, parent2):
    """Combine two parents"""
    child = {}
    subjects = list(parent1.keys())
    point = random.randint(1, len(subjects) - 1)
    
    for i, subj in enumerate(subjects):
        child[subj] = {
            'rooms': parent1[subj]['rooms'][:] if i < point else parent2[subj]['rooms'][:],
            'timeslot': parent1[subj]['timeslot'] if i < point else parent2[subj]['timeslot']
        }
    
    return child

def mutation(schedule, rooms, timeslots, rate=0.1):
    """Randomly modify schedule"""
    mutated = copy.deepcopy(schedule)
    room_list = list(rooms.keys()) if isinstance(rooms, dict) else rooms
    
    for subj in mutated:
        if random.random() < rate:
            if random.random() < 0.5:
                # Change rooms
                num_rooms = len(mutated[subj]['rooms'])
                mutated[subj]['rooms'] = random.sample(room_list, min(num_rooms, len(room_list)))
            else:
                # Change timeslot
                mutated[subj]['timeslot'] = random.choice(timeslots)
    return mutated

def genetic_algorithm(subjects, students, rooms, timeslots, enrollments,
                      pop_size=100, generations=200, mut_rate=0.1):
    """Main genetic algorithm"""
    print("=" * 70)
    print("GENETIC ALGORITHM - EXAM SCHEDULER WITH ROOM CAPACITY")
    print("=" * 70)
    print(f"Population: {pop_size} | Generations: {generations}")
    print(f"Subjects: {len(subjects)} | Students: {len(students)} | Rooms: {len(rooms)}")
    print("=" * 70 + "\n")
    
    # Initial population
    population = [create_random_schedule(subjects, rooms, timeslots, enrollments) 
                  for _ in range(pop_size)]
    
    best_overall = None
    best_fitness = float('inf')
    
    print("Starting evolution...\n")
    
    for gen in range(generations):
        fitness_scores = [calculate_fitness(s, enrollments, rooms) for s in population]
        
        gen_best_fitness = min(fitness_scores)
        gen_best_idx = fitness_scores.index(gen_best_fitness)
        
        if gen_best_fitness < best_fitness:
            best_fitness = gen_best_fitness
            best_overall = copy.deepcopy(population[gen_best_idx])
        
        if gen % 20 == 0 or gen == generations - 1:
            avg = sum(fitness_scores) / len(fitness_scores)
            print(f"Gen {gen:3d} | Best: {gen_best_fitness:3d} | Avg: {avg:6.2f}")
        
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

def display_schedule(schedule, fitness, enrollments, rooms):
    """Display final schedule with capacity info"""
    print("\n" + "=" * 70)
    print("📅 FINAL EXAM SCHEDULE")
    print("=" * 70)
    print(f"Fitness Score: {fitness} conflicts")
    
    if fitness == 0:
        print("✅ CONFLICT-FREE (Optimal Solution)")
    else:
        print(f"⚠️  {fitness} conflicts detected")
    
    print("=" * 70 + "\n")
    
    subject_counts = count_students_per_subject(enrollments)
    
    # Group by timeslot
    groups = {}
    for subj, details in schedule.items():
        ts = details['timeslot']
        if ts not in groups:
            groups[ts] = []
        rooms_str = ', '.join(details['rooms'])
        groups[ts].append((subj, rooms_str, subject_counts.get(subj, 0)))
    
    for ts in sorted(groups.keys()):
        print(f"⏰ {ts}")
        print("-" * 70)
        for subj, rooms_str, students_count in groups[ts]:
            total_capacity = sum(rooms[r] for r in schedule[subj]['rooms'])
            status = "✅" if students_count <= total_capacity else "❌"
            print(f"   {status} {subj:20s} | 🏛️  {rooms_str:30s} | 👥 {students_count}/{total_capacity}")
        print()
    
    print("=" * 70)

def display_student_schedule(schedule, enrollments):
    """Display each student's exam schedule"""
    print("\n" + "=" * 70)
    print("👨‍🎓 INDIVIDUAL STUDENT SCHEDULES")
    print("=" * 70 + "\n")
    
    for student in sorted(enrollments.keys()):
        subjects = enrollments[student]
        print(f"Student: {student}")
        print("-" * 70)
        
        # Get student's exams and sort by timeslot
        exams = []
        for subj in subjects:
            ts = schedule[subj]['timeslot']
            rooms_str = ', '.join(schedule[subj]['rooms'])
            exams.append((subj, ts, rooms_str))
        
        exams.sort(key=lambda x: x[1])
        
        for subj, ts, rooms_str in exams:
            print(f"   📚 {subj:20s} | ⏰ {ts:15s} | 🏛️  {rooms_str}")
        print()
    
    print("=" * 70)

def verify_schedule(schedule, enrollments, rooms):
    """Verify schedule correctness"""
    print("\n" + "=" * 70)
    print("🔍 SCHEDULE VERIFICATION")
    print("=" * 70 + "\n")
    
    subject_counts = count_students_per_subject(enrollments)
    
    # Student conflicts
    print("✓ Student Exam Conflicts:")
    total_conflicts = 0
    for student, subjects in enrollments.items():
        timeslots = [schedule[subj]['timeslot'] for subj in subjects]
        conflicts = len(timeslots) - len(set(timeslots))
        total_conflicts += conflicts
    
    if total_conflicts == 0:
        print(f"   ✅ No student conflicts\n")
    else:
        print(f"   ❌ {total_conflicts} student conflicts\n")
    
    # Room capacity
    print("✓ Room Capacity Check:")
    capacity_violations = 0
    for subj, details in schedule.items():
        students_needed = subject_counts.get(subj, 0)
        total_capacity = sum(rooms[r] for r in details['rooms'])
        if students_needed > total_capacity:
            print(f"   ❌ {subj}: {students_needed} students > {total_capacity} capacity")
            capacity_violations += 1
    
    if capacity_violations == 0:
        print(f"   ✅ All rooms have sufficient capacity\n")
    else:
        print(f"   ❌ {capacity_violations} capacity violations\n")
    
    print("=" * 70)

# =============================================================================
# MAIN
# =============================================================================

def main():
    """Run the exam scheduler"""
    print("\n╔" + "=" * 68 + "╗")
    print("║      🎓 EXAM SCHEDULER WITH ROOM CAPACITY 🎓      ".center(70) + "║")
    print("╚" + "=" * 68 + "╝\n")
    
    subjects, students, rooms, timeslots, enrollments = initialize_data()
    
    print(f"✅ Initialized: {len(subjects)} subjects, {len(students)} students")
    print(f"   Rooms: {len(rooms)} (each with 25 seats)\n")
    
    best_schedule, best_fitness = genetic_algorithm(
        subjects, students, rooms, timeslots, enrollments,
        pop_size=100, generations=200, mut_rate=0.1
    )
    
    display_schedule(best_schedule, best_fitness, enrollments, rooms)
    display_student_schedule(best_schedule, enrollments)
    verify_schedule(best_schedule, enrollments, rooms)
    
    print("\n" + "=" * 70)
    print("✨ SCHEDULING COMPLETE ✨")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()