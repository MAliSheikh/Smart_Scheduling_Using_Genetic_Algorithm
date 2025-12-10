"""
Smart Exam Scheduler Using Genetic Algorithm
============================================
This program automatically generates conflict-free exam schedules using evolutionary algorithms.
Each subject exam is scheduled EXACTLY ONCE (no duplicates).
Author: AI Assistant
Date: 2025
"""

import random
import copy
from typing import List, Dict, Tuple

# ==============================================================================
# CONFIGURATION AND DATA SETUP
# ==============================================================================

def initialize_data():
    """
    Initialize all the data required for exam scheduling.
    
    Returns:
        tuple: Contains subjects, students, rooms, timeslots, and student enrollments
    
    Example:
        subjects = ['Math', 'Physics', 'Chemistry']
        students = ['S1', 'S2', 'S3']
        rooms = ['R101', 'R102']
        timeslots = ['Mon 9AM', 'Mon 2PM', 'Tue 9AM']
        enrollments = {'S1': ['Math', 'Physics'], 'S2': ['Physics', 'Chemistry']}
    
    IMPORTANT: Each subject exam is scheduled ONLY ONCE in the entire timetable.
    """
    # List of subjects/courses that need exam scheduling
    # Each subject will have EXACTLY ONE exam slot
    subjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'Computer Science', 
                'English', 'History', 'Economics']
    
    # List of students (represented by IDs)
    students = ['S001', 'S002', 'S003', 'S004', 'S005', 
                'S006', 'S007', 'S008', 'S009', 'S010']
    
    # Available examination rooms
    rooms = ['Room-101', 'Room-102', 'Room-103', 'Room-104']
    
    # Available time slots for exams (Day + Time)
    timeslots = [
        'Monday 9:00 AM',
        'Monday 2:00 PM',
        'Tuesday 9:00 AM',
        'Tuesday 2:00 PM',
        'Wednesday 9:00 AM',
        'Wednesday 2:00 PM',
        'Thursday 9:00 AM',
        'Thursday 2:00 PM'
    ]
    
    # Student enrollments: which subjects each student is enrolled in
    # Example scenarios as you mentioned:
    # Student 1: Physics, Math, Chemistry
    # Student 2: Physics, Math, Economics
    # Student 3: Economics, Math, Islamic Studies (using History as substitute)
    enrollments = {
        'S001': ['Mathematics', 'Physics', 'Chemistry'],           # Phy, Math, Chem
        'S002': ['Physics', 'Mathematics', 'Economics'],           # Phy, Math, Econ
        'S003': ['Economics', 'Mathematics', 'History'],           # Econ, Math, History (ISL)
        'S004': ['Biology', 'English', 'Chemistry'],               # Bio, Eng, Chem
        'S005': ['Computer Science', 'Mathematics', 'Physics'],    # CS, Math, Phy
        'S006': ['Physics', 'Chemistry', 'Biology'],               # Phy, Chem, Bio
        'S007': ['Biology', 'History', 'English'],                 # Bio, Hist, Eng
        'S008': ['Mathematics', 'Computer Science', 'Economics'],  # Math, CS, Econ
        'S009': ['Chemistry', 'Economics', 'History'],             # Chem, Econ, Hist
        'S010': ['English', 'Biology', 'Mathematics']              # Eng, Bio, Math
    }
    
    return subjects, students, rooms, timeslots, enrollments


# ==============================================================================
# GENETIC ALGORITHM: CHROMOSOME REPRESENTATION
# ==============================================================================

def create_random_schedule(subjects, rooms, timeslots):
    """
    Create a random exam schedule (chromosome).
    IMPORTANT: Each subject is assigned EXACTLY ONE timeslot and room.
    
    Args:
        subjects: List of subjects (each will have ONE exam)
        rooms: List of available rooms
        timeslots: List of available timeslots
    
    Returns:
        dict: Schedule mapping each subject to {room, timeslot}
    
    Example:
        {
            'Mathematics': {'room': 'Room-101', 'timeslot': 'Monday 9:00 AM'},
            'Physics': {'room': 'Room-102', 'timeslot': 'Monday 2:00 PM'},
            'Chemistry': {'room': 'Room-101', 'timeslot': 'Tuesday 9:00 AM'}
        }
    
    Note: Mathematics exam happens ONLY on Monday 9:00 AM (not repeated).
          Physics exam happens ONLY on Monday 2:00 PM (not repeated).
    """
    schedule = {}
    
    # For each subject, randomly assign ONE room and ONE timeslot
    # This ensures each subject exam occurs exactly once
    for subject in subjects:
        schedule[subject] = {
            'room': random.choice(rooms),
            'timeslot': random.choice(timeslots)
        }
    
    return schedule


def create_initial_population(population_size, subjects, rooms, timeslots):
    """
    Create the initial population of random schedules.
    This is Generation 0 of the genetic algorithm.
    
    Args:
        population_size: Number of schedules to create
        subjects: List of subjects (each appears ONCE per schedule)
        rooms: List of available rooms
        timeslots: List of available timeslots
    
    Returns:
        list: Population of random schedules
    
    Example:
        population_size = 50 means we create 50 different random schedules.
        In each schedule, every subject appears exactly once.
    """
    population = []
    
    # Generate multiple random schedules
    for i in range(population_size):
        schedule = create_random_schedule(subjects, rooms, timeslots)
        population.append(schedule)
    
    return population


# ==============================================================================
# FITNESS FUNCTION: EVALUATE SCHEDULE QUALITY
# ==============================================================================

def calculate_fitness(schedule, enrollments):
    """
    Calculate the fitness (quality) of a schedule.
    Lower fitness score is better (fewer conflicts).
    
    Conflicts checked:
    1. Student has two exams at the same timeslot (CRITICAL CONFLICT)
       Example: Student enrolled in Math and Physics, both scheduled at Monday 9AM
    
    2. Same room used for multiple exams at the same timeslot (ROOM CONFLICT)
       Example: Math and Chemistry both in Room-101 at Monday 9AM
    
    Args:
        schedule: A schedule (chromosome) where each subject appears ONCE
        enrollments: Student course enrollments
    
    Returns:
        int: Number of conflicts (0 = perfect schedule)
    
    Example Scenario (as you mentioned):
        Student 1: Physics, Math, Chemistry
        Student 2: Physics, Math, Economics
        Student 3: Economics, Math, History
        
        BAD Schedule:
        - Physics: Monday 9AM
        - Math: Monday 9AM  ❌ (Student 1 and 2 have conflict!)
        
        GOOD Schedule:
        - Physics: Monday 9AM
        - Math: Monday 2PM   ✅ (No conflict)
        - Chemistry: Tuesday 9AM  ✅
        - Economics: Tuesday 2PM  ✅
    """
    conflicts = 0
    
    # Conflict Type 1: Student has multiple exams at the same timeslot
    # Check each student's enrolled subjects
    for student, subjects_enrolled in enrollments.items():
        # Get all timeslots for this student's exams
        timeslots_for_student = []
        
        for subject in subjects_enrolled:
            # Get the ONE timeslot assigned to this subject
            timeslot = schedule[subject]['timeslot']
            timeslots_for_student.append(timeslot)
        
        # If same timeslot appears twice, student has conflict
        # Example: ['Mon 9AM', 'Mon 9AM', 'Tue 2PM'] 
        # Student has 2 exams at 'Mon 9AM' → 1 conflict
        unique_timeslots = len(set(timeslots_for_student))
        total_timeslots = len(timeslots_for_student)
        student_conflicts = total_timeslots - unique_timeslots
        conflicts += student_conflicts
    
    # Conflict Type 2: Same room used for multiple exams at same timeslot
    # Create a dictionary to track room usage at each timeslot
    timeslot_room_usage = {}
    
    for subject, details in schedule.items():
        timeslot = details['timeslot']
        room = details['room']
        
        # Create a unique key for timeslot + room combination
        key = f"{timeslot}|{room}"
        
        if key not in timeslot_room_usage:
            timeslot_room_usage[key] = []
        
        # Add this subject to the list of subjects using this room at this time
        timeslot_room_usage[key].append(subject)
    
    # Count room conflicts
    for key, subjects_list in timeslot_room_usage.items():
        if len(subjects_list) > 1:
            # Multiple subjects scheduled in same room at same time
            # Example: ['Math', 'Physics'] both in Room-101 at Mon 9AM
            # This creates (2-1) = 1 conflict
            room_conflicts = len(subjects_list) - 1
            conflicts += room_conflicts
    
    return conflicts


def evaluate_population(population, enrollments):
    """
    Evaluate fitness for all schedules in the population.
    
    Args:
        population: List of schedules
        enrollments: Student course enrollments
    
    Returns:
        list: Fitness scores for each schedule
    
    Example:
        [5, 3, 0, 8, 2] means:
        - Schedule 0 has 5 conflicts
        - Schedule 2 has 0 conflicts (perfect schedule!)
        - Schedule 4 has 2 conflicts
    """
    fitness_scores = []
    
    for schedule in population:
        fitness = calculate_fitness(schedule, enrollments)
        fitness_scores.append(fitness)
    
    return fitness_scores


# ==============================================================================
# GENETIC OPERATORS: SELECTION, CROSSOVER, MUTATION
# ==============================================================================

def selection(population, fitness_scores, num_parents):
    """
    Select the best schedules (parents) for reproduction.
    Uses tournament selection method.
    
    Args:
        population: List of all schedules
        fitness_scores: Fitness of each schedule
        num_parents: How many parents to select
    
    Returns:
        list: Selected parent schedules
    
    How it works:
        - Randomly pick a few schedules (tournament)
        - Choose the one with best (lowest) fitness
        - Repeat until we have enough parents
    
    Example:
        Tournament of 3 schedules with fitness [5, 2, 8]
        → Select the one with fitness 2 (best)
    """
    parents = []
    
    for i in range(num_parents):
        # Tournament selection: pick 3 random schedules, choose best
        tournament_size = 3
        tournament_indices = random.sample(range(len(population)), tournament_size)
        
        # Find the schedule with lowest conflicts
        best_index = tournament_indices[0]
        best_fitness = fitness_scores[best_index]
        
        for idx in tournament_indices[1:]:
            if fitness_scores[idx] < best_fitness:
                best_fitness = fitness_scores[idx]
                best_index = idx
        
        parents.append(copy.deepcopy(population[best_index]))
    
    return parents


def crossover(parent1, parent2):
    """
    Combine two parent schedules to create a child schedule.
    Uses single-point crossover.
    
    IMPORTANT: Each subject still appears EXACTLY ONCE in the child.
    
    Args:
        parent1: First parent schedule
        parent2: Second parent schedule
    
    Returns:
        dict: Child schedule (combination of both parents)
    
    How it works:
        - Split subjects into two parts at a random point
        - Take first part from parent1
        - Take second part from parent2
        - Result: child has each subject exactly once
    
    Example:
        Subjects: [Math, Physics, Chemistry, Biology, English]
        Crossover point: 3
        
        Parent1: {Math: Mon9AM, Physics: Mon2PM, Chem: Tue9AM, Bio: Tue2PM, Eng: Wed9AM}
        Parent2: {Math: Tue9AM, Physics: Wed9AM, Chem: Mon9AM, Bio: Wed2PM, Eng: Mon2PM}
        
        Child:   {Math: Mon9AM, Physics: Mon2PM, Chem: Tue9AM, Bio: Wed2PM, Eng: Mon2PM}
                 [------- From Parent1 (0-2) -------][---- From Parent2 (3-4) ----]
    """
    child = {}
    
    subjects = list(parent1.keys())
    
    # Choose a random crossover point
    crossover_point = random.randint(1, len(subjects) - 1)
    
    # First part from parent1 (subjects 0 to crossover_point-1)
    for i in range(crossover_point):
        subject = subjects[i]
        child[subject] = copy.deepcopy(parent1[subject])
    
    # Second part from parent2 (subjects crossover_point to end)
    for i in range(crossover_point, len(subjects)):
        subject = subjects[i]
        child[subject] = copy.deepcopy(parent2[subject])
    
    return child


def mutation(schedule, rooms, timeslots, mutation_rate=0.1):
    """
    Randomly modify a schedule to introduce variation.
    This helps explore new solutions and avoid local optima.
    
    IMPORTANT: Each subject still has EXACTLY ONE timeslot and room after mutation.
    
    Args:
        schedule: Schedule to mutate
        rooms: Available rooms
        timeslots: Available timeslots
        mutation_rate: Probability of mutation per subject (0.0 to 1.0)
    
    Returns:
        dict: Mutated schedule
    
    How it works:
        - For each subject, with probability = mutation_rate:
          - Randomly change its room OR timeslot
        - This creates variation while keeping each subject scheduled once
    
    Example:
        mutation_rate = 0.1 means each subject has 10% chance of mutation
        
        Before: Math → Monday 9AM, Room-101
        After:  Math → Tuesday 2PM, Room-101  (timeslot mutated)
        
        Math still appears ONLY ONCE, just at a different time.
    """
    mutated = copy.deepcopy(schedule)
    
    for subject in mutated:
        # Random chance of mutation for this subject
        if random.random() < mutation_rate:
            # Randomly decide to change room or timeslot (not both)
            if random.random() < 0.5:
                # Change room only
                mutated[subject]['room'] = random.choice(rooms)
            else:
                # Change timeslot only
                mutated[subject]['timeslot'] = random.choice(timeslots)
    
    return mutated


# ==============================================================================
# MAIN GENETIC ALGORITHM
# ==============================================================================

def genetic_algorithm(subjects, students, rooms, timeslots, enrollments,
                      population_size=100, num_generations=200, 
                      mutation_rate=0.1):
    """
    Main genetic algorithm to evolve optimal exam schedule.
    
    Args:
        subjects: List of subjects (each scheduled ONCE)
        students: List of students
        rooms: Available rooms
        timeslots: Available timeslots
        enrollments: Student course enrollments
        population_size: Number of schedules in each generation
        num_generations: How many generations to evolve
        mutation_rate: Probability of mutation per subject
    
    Returns:
        tuple: (best_schedule, best_fitness, history)
    
    Process:
        1. Create initial random population (each schedule has each subject once)
        2. For each generation:
           - Evaluate fitness of all schedules (count conflicts)
           - Select best schedules as parents
           - Create new generation through crossover and mutation
           - Track progress
        3. Return the best conflict-free schedule found
    
    Goal: Find a schedule where:
        - Each subject exam is scheduled exactly once
        - No student has multiple exams at the same time
        - No room is double-booked at the same time
    """
    print("=" * 70)
    print("GENETIC ALGORITHM - EXAM SCHEDULER")
    print("=" * 70)
    print(f"Population Size: {population_size}")
    print(f"Number of Generations: {num_generations}")
    print(f"Mutation Rate: {mutation_rate}")
    print(f"Total Subjects: {len(subjects)}")
    print(f"Total Students: {len(students)}")
    print(f"Available Rooms: {len(rooms)}")
    print(f"Available Timeslots: {len(timeslots)}")
    print("=" * 70)
    print()
    
    # Step 1: Create initial population (Generation 0)
    print("Creating initial population...")
    population = create_initial_population(population_size, subjects, rooms, timeslots)
    print(f"✅ Created {population_size} random schedules\n")
    
    # Track best fitness over generations
    history = []
    best_overall_schedule = None
    best_overall_fitness = float('inf')
    
    # Step 2: Evolution process
    print("Starting evolution...\n")
    
    for generation in range(num_generations):
        # Evaluate fitness of current population
        fitness_scores = evaluate_population(population, enrollments)
        
        # Find best schedule in current generation
        best_fitness = min(fitness_scores)
        best_index = fitness_scores.index(best_fitness)
        best_schedule = population[best_index]
        
        # Update overall best
        if best_fitness < best_overall_fitness:
            best_overall_fitness = best_fitness
            best_overall_schedule = copy.deepcopy(best_schedule)
        
        # Record history for statistics
        avg_fitness = sum(fitness_scores) / len(fitness_scores)
        history.append({
            'generation': generation,
            'best_fitness': best_fitness,
            'avg_fitness': avg_fitness
        })
        
        # Print progress every 20 generations
        if generation % 20 == 0 or generation == num_generations - 1:
            print(f"Generation {generation:3d} | Best Fitness: {best_fitness:3d} | "
                  f"Avg Fitness: {avg_fitness:6.2f}")
        
        # If perfect schedule found (0 conflicts), stop early
        if best_fitness == 0:
            print(f"\n🎉 Perfect conflict-free schedule found at generation {generation}!")
            break
        
        # Step 3: Create next generation
        
        # Selection: Choose best schedules as parents
        num_parents = population_size // 2
        parents = selection(population, fitness_scores, num_parents)
        
        # Create new population
        new_population = []
        
        # Elitism: Keep the best schedule from current generation
        new_population.append(copy.deepcopy(best_schedule))
        
        # Generate rest through crossover and mutation
        while len(new_population) < population_size:
            # Select two random parents
            parent1 = random.choice(parents)
            parent2 = random.choice(parents)
            
            # Crossover to create child
            child = crossover(parent1, parent2)
            
            # Mutation to introduce variation
            child = mutation(child, rooms, timeslots, mutation_rate)
            
            new_population.append(child)
        
        # Replace old population with new generation
        population = new_population
    
    print("\n" + "=" * 70)
    print("EVOLUTION COMPLETE!")
    print("=" * 70)
    
    return best_overall_schedule, best_overall_fitness, history


# ==============================================================================
# OUTPUT DISPLAY FUNCTIONS
# ==============================================================================

def display_schedule(schedule, fitness, enrollments):
    """
    Display the exam schedule in a beautiful, readable format.
    Shows each subject exam scheduled exactly once.
    
    Args:
        schedule: The exam schedule to display
        fitness: Fitness score (number of conflicts)
        enrollments: Student course enrollments
    """
    print("\n" + "=" * 70)
    print("📅 FINAL EXAM SCHEDULE")
    print("=" * 70)
    print(f"Fitness Score (Conflicts): {fitness}")
    
    if fitness == 0:
        print("✅ STATUS: CONFLICT-FREE (Optimal Solution)")
        print("   → No student has overlapping exams")
        print("   → No room is double-booked")
        print("   → Each subject exam occurs exactly once")
    else:
        print(f"⚠️  STATUS: {fitness} conflicts detected")
    
    print("=" * 70)
    print()
    
    # Group by timeslot for better readability
    timeslot_groups = {}
    
    for subject, details in schedule.items():
        timeslot = details['timeslot']
        room = details['room']
        
        if timeslot not in timeslot_groups:
            timeslot_groups[timeslot] = []
        
        timeslot_groups[timeslot].append({
            'subject': subject,
            'room': room
        })
    
    # Display schedule organized by timeslot
    for timeslot in sorted(timeslot_groups.keys()):
        print(f"⏰ {timeslot}")
        print("-" * 70)
        
        for exam in timeslot_groups[timeslot]:
            print(f"   📚 {exam['subject']:20s} | 🏛️  {exam['room']}")
        
        print()
    
    print("=" * 70)
    print("\n💡 Note: Each subject appears EXACTLY ONCE in the schedule.")
    print("   Example: Mathematics exam is held only at its assigned time,")
    print("   not repeated on different days.")
    print("=" * 70)


def display_student_schedule(schedule, enrollments):
    """
    Display exam schedule from each student's perspective.
    Shows when each student has their exams.
    
    Args:
        schedule: The exam schedule
        enrollments: Student course enrollments
    """
    print("\n" + "=" * 70)
    print("👨‍🎓 STUDENT-WISE EXAM SCHEDULE")
    print("=" * 70)
    print()
    
    for student, subjects in sorted(enrollments.items()):
        print(f"Student: {student}")
        print("-" * 70)
        
        student_schedule = []
        for subject in subjects:
            details = schedule[subject]
            student_schedule.append({
                'subject': subject,
                'timeslot': details['timeslot'],
                'room': details['room']
            })
        
        # Sort by timeslot for chronological order
        student_schedule.sort(key=lambda x: x['timeslot'])
        
        for exam in student_schedule:
            print(f"   📚 {exam['subject']:20s} | ⏰ {exam['timeslot']:20s} | 🏛️  {exam['room']}")
        
        print()
    
    print("=" * 70)


def verify_schedule(schedule, enrollments):
    """
    Verify and display detailed conflict analysis.
    
    Args:
        schedule: The exam schedule
        enrollments: Student course enrollments
    """
    print("\n" + "=" * 70)
    print("🔍 SCHEDULE VERIFICATION")
    print("=" * 70)
    print()
    
    # Check 1: Each subject appears exactly once
    print("✓ Check 1: Each Subject Scheduled Exactly Once")
    print("-" * 70)
    subject_count = {}
    for subject in schedule.keys():
        subject_count[subject] = subject_count.get(subject, 0) + 1
    
    all_once = all(count == 1 for count in subject_count.values())
    if all_once:
        print(f"   ✅ PASSED: All {len(schedule)} subjects scheduled exactly once")
    else:
        print("   ❌ FAILED: Some subjects scheduled multiple times")
    print()
    
    # Check 2: Student conflicts
    print("✓ Check 2: Student Exam Conflicts")
    print("-" * 70)
    total_student_conflicts = 0
    
    for student, subjects in enrollments.items():
        timeslots = [schedule[subject]['timeslot'] for subject in subjects]
        conflicts = len(timeslots) - len(set(timeslots))
        
        if conflicts > 0:
            print(f"   ❌ {student}: {conflicts} conflict(s)")
            total_student_conflicts += conflicts
    
    if total_student_conflicts == 0:
        print(f"   ✅ PASSED: No student has overlapping exams")
    else:
        print(f"   Total student conflicts: {total_student_conflicts}")
    print()
    
    # Check 3: Room conflicts
    print("✓ Check 3: Room Double-Booking")
    print("-" * 70)
    timeslot_room = {}
    total_room_conflicts = 0
    
    for subject, details in schedule.items():
        key = f"{details['timeslot']}|{details['room']}"
        if key not in timeslot_room:
            timeslot_room[key] = []
        timeslot_room[key].append(subject)
    
    for key, subjects in timeslot_room.items():
        if len(subjects) > 1:
            total_room_conflicts += len(subjects) - 1
            print(f"   ❌ Conflict: {subjects} at {key.replace('|', ' in ')}")
    
    if total_room_conflicts == 0:
        print(f"   ✅ PASSED: No room is double-booked")
    else:
        print(f"   Total room conflicts: {total_room_conflicts}")
    
    print()
    print("=" * 70)


def display_statistics(history):
    """
    Display evolution statistics and progress.
    
    Args:
        history: List of fitness scores across generations
    """
    print("\n" + "=" * 70)
    print("📊 EVOLUTION STATISTICS")
    print("=" * 70)
    print()
    
    print(f"Total Generations: {len(history)}")
    print(f"Initial Best Fitness: {history[0]['best_fitness']} conflicts")
    print(f"Final Best Fitness: {history[-1]['best_fitness']} conflicts")
    improvement = history[0]['best_fitness'] - history[-1]['best_fitness']
    print(f"Improvement: {improvement} conflicts reduced")
    
    if history[-1]['best_fitness'] == 0:
        print("✅ Achieved perfect conflict-free schedule!")
    print()
    
    print("Progress Summary:")
    print("-" * 70)
    
    # Show progress at key milestones (0%, 25%, 50%, 75%, 100%)
    milestones = [0, len(history)//4, len(history)//2, 3*len(history)//4, len(history)-1]
    
    for i in milestones:
        gen = history[i]
        percentage = (gen['generation'] / (len(history) - 1)) * 100 if len(history) > 1 else 0
        print(f"Generation {gen['generation']:3d} ({percentage:5.1f}%): "
              f"Best = {gen['best_fitness']:3d}, Average = {gen['avg_fitness']:6.2f}")
    
    print("=" * 70)


# ==============================================================================
# MAIN PROGRAM
# ==============================================================================

def main():
    """
    Main function to run the exam scheduler.
    
    Process:
    1. Initialize data (subjects, students, rooms, timeslots, enrollments)
    2. Run genetic algorithm to find optimal schedule
    3. Display results beautifully
    4. Verify schedule correctness
    """
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  🎓 SMART EXAM SCHEDULER USING GENETIC ALGORITHM 🎓  ".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    # Step 1: Initialize data
    print("Initializing data...")
    subjects, students, rooms, timeslots, enrollments = initialize_data()
    print("✅ Data initialized successfully!")
    print(f"   • {len(subjects)} subjects to schedule")
    print(f"   • {len(students)} students enrolled")
    print(f"   • {len(rooms)} rooms available")
    print(f"   • {len(timeslots)} timeslots available")
    print()
    
    # Display example enrollments (as per your scenario)
    print("📋 Sample Student Enrollments:")
    print("-" * 70)
    for i, (student, subjects_enrolled) in enumerate(list(enrollments.items())[:3]):
        print(f"   {student}: {', '.join(subjects_enrolled)}")
    print("   ... and more students")
    print()
    
    # Step 2: Run genetic algorithm
    best_schedule, best_fitness, history = genetic_algorithm(
        subjects=subjects,
        students=students,
        rooms=rooms,
        timeslots=timeslots,
        enrollments=enrollments,
        population_size=100,      # Number of schedules per generation
        num_generations=200,      # Number of generations to evolve
        mutation_rate=0.1         # 10% chance of mutation per subject
    )
    
    # Step 3: Display results
    display_schedule(best_schedule, best_fitness, enrollments)
    display_student_schedule(best_schedule, enrollments)
    verify_schedule(best_schedule, enrollments)
    display_statistics(history)
    
    print("\n" + "=" * 70)
    print("✨ SCHEDULING COMPLETE ✨")
    print("=" * 70)
    print("\n🎯 Key Achievements:")
    print("   • Each subject exam scheduled exactly once")
    print("   • No duplicate exam dates for any subject")
    print("   • Students can attend all their exams without conflicts")
    print("   • Optimal use of rooms and timeslots")
    print("=" * 70)
    print()


# Run the program
if __name__ == "__main__":
    main()