import threading
import random
import time
import os


# STUDENT
class Student:
    def __init__(self, name, gender):
        self.name = name
        self.gender = "M" if gender == "М" else "F"
        self.status = "Очередь"
        self.correct = 0
        self.wrong = 0
        self.start_time = None
        self.end_time = None

    def choose_word(self, question):
        phi = 1.618
        words = question.words
        n = len(words)

        chances = []
        total = 0

        for _ in range(n - 1):
            chance = (1 - total) / phi
            total += chance
            chances.append(chance)

        chances.append(1 - sum(chances))

        if self.gender == "M":
            return random.choices(words, chances)[0]
        else:
            return random.choices(words, list(reversed(chances)))[0]


# QUESTION
class Question:
    def __init__(self, text):
        self.text = text
        self.words = text.split()
        self.success_count = 0


# EXAMINER
class Examiner(threading.Thread):
    def __init__(self, name, gender, exam):
        super().__init__()
        self.name = name
        self.gender = gender
        self.exam = exam

        self.total_students = 0
        self.failed_students = 0
        self.current_student = None

        self.work_time = 0
        self.last_start = None
        self.had_lunch = False

    def run(self):
        while True:
            student = self.get_next_student()
            if not student:
                break

            self.process_student(student)
            self.check_lunch()

    def get_next_student(self):
        with self.exam.lock:
            if not self.exam.queue:
                return None

            student = self.exam.queue.pop(0)
            student.status = "Сдача"
            student.start_time = time.time()

            self.current_student = student
            self.total_students += 1
            self.last_start = time.time()

            return student
    def process_student(self, student):
        self.ask_questions(student)
        self.simulate_exam_time()
        self.finish_exam(student)
    
    def ask_questions(self, student):
        for q in random.sample(self.exam.questions, 3):
            answer = student.choose_word(q)
            correct_words = self.generate_correct_words(q)

            if answer in correct_words:
                student.correct += 1
                q.success_count += 1
            else:
                student.wrong += 1
    
    def generate_correct_words(self, question):
        available = question.words.copy()
        correct_words = []

        word = random.choice(available)
        correct_words.append(word)
        available.remove(word)

        while available and random.random() < 1 / 3:
            word = random.choice(available)
            correct_words.append(word)
            available.remove(word)

        return correct_words

    def simulate_exam_time(self):
        time.sleep(random.uniform(len(self.name) - 1, len(self.name) + 1))

    def finish_exam(self, student):
        student.end_time = time.time()

        mood = random.choices(
            ["good", "neutral", "bad"],
            [1 / 4, 5 / 8, 1 / 8]
        )[0]

        if mood == "good":
            student.status = "Сдал"
        elif mood == "bad":
            student.status = "Провалил"
            self.failed_students += 1
        else:
            if student.correct > student.wrong:
                student.status = "Сдал"
            else:
                student.status = "Провалил"
                self.failed_students += 1

        self.work_time += time.time() - self.last_start
        self.current_student = None
    
    def check_lunch(self):
        if (not self.had_lunch) and (time.time() - self.exam.global_start >= 30):
            self.had_lunch = True
            time.sleep(random.uniform(12, 18))

# EXAM
class Exam:
    def __init__(self, students, examiners, questions):
        self.students = students
        self.questions = questions
        self.queue = students.copy()
        self.lock = threading.Lock()
        self.running = True
        self.global_start = time.time()
        self.global_end = None

        self.examiners = [
            Examiner(name, gender, self)
            for name, gender in examiners
        ]

    def status_priority(self, s):
        order = {
            "Очередь": 0,
            "Сдача": 1,
            "Сдал": 2,
            "Провалил": 3
        }
        return order[s.status]

    # LIVE DISPLAY
    def live_display(self):
        while self.running:
            os.system("cls" if os.name == "nt" else "clear")

            print("+------------+----------+")
            print("| Студент    |  Статус  |")
            print("+------------+----------+")

            for s in sorted(self.students, key=self.status_priority):
                print(f"| {s.name:<10} | {s.status:^8} |")

            print("+------------+----------+\n")

            print("+-------------+-----------------+-----------------+---------+--------------+")
            print("| Экзаменатор | Текущий студент | Всего студентов | Завалил | Время работы |")
            print("+-------------+-----------------+-----------------+---------+--------------+")

            for ex in self.examiners:
                current = ex.current_student.name if ex.current_student else "-"
                print(
                    f"| {ex.name:<11} | {current:<15} | "
                    f"{ex.total_students:^15} | "
                    f"{ex.failed_students:^7} | "
                    f"{ex.work_time:>12.2f} |"
                )

            print("+-------------+-----------------+-----------------+---------+--------------+")

            remaining = len([s for s in self.students if s.status == "Очередь"])

            print(f"\nОсталось в очереди: {remaining} из {len(self.students)}")
            print(f"Время с момента начала экзамена: {time.time() - self.global_start:.2f}")

            time.sleep(0.5)

    # START
    def start(self):
        monitor = threading.Thread(target=self.live_display)
        monitor.start()

        for ex in self.examiners:
            ex.start()

        for ex in self.examiners:
            ex.join()

        self.running = False
        monitor.join()

        self.global_end = time.time()
        self.print_final_results()

    # FINAL OUTPUT
    def print_final_results(self):
        os.system("cls" if os.name == "nt" else "clear")

        self.print_students_table()
        self.print_examiners_table()
        self.print_total_time()
        self.print_best_students()
        self.print_best_examiners()
        self.print_expelled_students()
        self.print_best_questions()
        self.print_exam_result()
    
    # Финальная таблица студентов
    def print_students_table(self):
        print("+------------+----------+")
        print("| Студент    |  Статус  |")
        print("+------------+----------+")

        final_students = sorted(
            self.students,
            key=lambda s: 0 if s.status == "Сдал" else 1
        )

        for s in final_students:
            print(f"| {s.name:<10} | {s.status:^8} |")

        print("+------------+----------+\n")
    # Финальная таблица экзаменаторов
    def print_examiners_table(self):
        print("+-------------+-----------------+---------+--------------+")
        print("| Экзаменатор | Всего студентов | Завалил | Время работы |")
        print("+-------------+-----------------+---------+--------------+")

        for ex in self.examiners:
            print(
                f"| {ex.name:<11} | "
                f"{ex.total_students:^15} | "
                f"{ex.failed_students:^7} | "
                f"{ex.work_time:>12.2f} |"
            )

        print("+-------------+-----------------+---------+--------------+")
    # Общее время
    def print_total_time(self):
        total_time = self.global_end - self.global_start
        print(f"\nВремя с момента начала экзамена и до момента его завершения: {total_time:.2f}")

    # Лучшие студенты
    def get_best_students(self):
        passed = [s for s in self.students if s.status == "Сдал"]
        if not passed:
            return []

        min_time = min(s.end_time - s.start_time for s in passed)

        return [
            s.name for s in passed
            if (s.end_time - s.start_time) == min_time
        ]
    
    def print_best_students(self):
        best_students = self.get_best_students()
        print(f"Имена лучших студентов: {', '.join(best_students)}")

    # Лучшие экзаменаторы
    def get_best_examiners(self):
        rates = [
            ex.failed_students / ex.total_students
            for ex in self.examiners
            if ex.total_students > 0
        ]

        if not rates:
            return []

        min_rate = min(rates)

        return [
            ex.name for ex in self.examiners
            if ex.total_students > 0 and
            (ex.failed_students / ex.total_students) == min_rate
        ]

    def print_best_examiners(self):
        print(f"Имена лучших экзаменаторов: {', '.join(self.get_best_examiners())}")

    # Отчисленные
    def get_expelled_students(self):
        failed = [s for s in self.students if s.status == "Провалил"]
        if not failed:
            return []

        failed.sort(key=lambda s: s.end_time)
        first_time = failed[0].end_time

        return [s.name for s in failed if s.end_time == first_time]

    def print_expelled_students(self):
        print(f"Имена студентов, которых после экзамена отчислят: {', '.join(self.get_expelled_students())}")

    # Лучшие вопросы
    def get_best_questions(self):
        if not self.questions:
            return []

        max_success = max(q.success_count for q in self.questions)

        return [
            q.text for q in self.questions
            if q.success_count == max_success
        ]

    def print_best_questions(self):
        print(f"Лучшие вопросы: {', '.join(self.get_best_questions())}")

    # Удался ли экзамен
    def print_exam_result(self):
        passed_count = len([s for s in self.students if s.status == "Сдал"])
        ratio = passed_count / len(self.students)

        result = "удался" if ratio > 0.85 else "не удался"
        print(f"Вывод: экзамен {result}")

# MAIN

def main():
    students = []
    with open("students.txt", encoding="utf-8") as f:
        for line in f:
            name, gender = line.strip().split()
            students.append(Student(name, gender))

    examiners = []
    with open("examiners.txt", encoding="utf-8") as f:
        for line in f:
            name, gender = line.strip().split()
            examiners.append((name, gender))

    questions = []
    with open("questions.txt", encoding="utf-8") as f:
        for line in f:
            questions.append(Question(line.strip()))

    exam = Exam(students, examiners, questions)
    exam.start()


if __name__ == "__main__":
    main()
