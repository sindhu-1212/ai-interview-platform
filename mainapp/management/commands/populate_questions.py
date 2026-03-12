from django.core.management.base import BaseCommand
from mainapp.models import Question
import random

class Command(BaseCommand):
    help = 'Populates the database with sample interview questions for Iteration 3'

    def handle(self, *args, **kwargs):
        Question.objects.all().delete() # Clear existing to start fresh
        
        # --- 500+ Aptitude Questions ---
        aptitude_data = set()
        apt_list = []
        
        def add_q(q, a, b, c, d, correct):
            topic = None
            if q.startswith('['):
                topic_end = q.find(']')
                if topic_end != -1:
                    topic = q[1:topic_end]
                    q = q[topic_end+1:].strip()
                    
            if q not in aptitude_data:
                aptitude_data.add(q)
                apt_list.append((q, a, b, c, d, correct, topic))

        # 1. Quantitative aptitude
        for i in range(1, 101):
            ans = i * 4 + 7
            add_q(f"[Quantitative aptitude] What is {i * 4} + 7?", str(ans-2), str(ans), str(ans+2), str(ans+4), "B")

        # 2. Percentage and ratios
        for i in range(1, 101):
            val = i * 10
            ans = int((10 / 100) * val)
            add_q(f"[Percentage and ratios] What is 10% of {val}?", str(ans-2), str(ans-1), str(ans), str(ans+1), "C")

        # 3. Analytical reasoning / Algebra
        for i in range(1, 101):
            ans = 3 * i - 2
            add_q(f"[Analytical reasoning] If y = {i}, what is 3y - 2?", str(ans-1), str(ans), str(ans+1), str(ans+2), "B")

        # 4. Pattern recognition
        for i in range(1, 101):
            ans = i + 5
            add_q(f"[Pattern recognition] What comes next: {i}, {i+1}, {i+2}, {i+3}, {i+4}, ...?", str(ans-1), str(ans), str(ans+1), str(ans+2), "B")

        # 5. Probability
        for i in range(1, 51):
            add_q(f"[Probability] A bag has {i} red balls and {i} blue balls. What is the probability of picking a red ball?", "1/4", "1/3", "1/2", "1", "C")

        # 6. Time and work
        for i in range(1, 51):
            ans = i * 2
            add_q(f"[Time and work] If {i} machines finish a job in 4 hours, how many machines are needed for 2 hours?", str(ans-1), str(ans), str(ans+1), str(ans+2), "B")

        # 7. Verbal reasoning & Logical reasoning
        for i in range(1, 51):
            add_q(f"[Verbal reasoning] Identify the odd one out (Set {i}): Apple, Banana, Carrot, Orange", "Apple", "Banana", "Carrot", "Orange", "C")
            
        # 8. Data interpretation
        for i in range(1, 51):
            add_q(f"[Data interpretation] If a company's revenue doubles every year and was ${i}M in year 1, what is it in year 2?", f"${i}M", f"${i * 1.5}M", f"${i * 2}M", f"${i * 3}M", "C")
        
        # Add a few manual ones
        manual_apt = [
            ("Which number is prime?", "9", "15", "21", "29", "D"),
            ("Solve for x: 3x - 5 = 16", "5", "6", "7", "8", "C"),
            ("What is the square root of 144?", "10", "12", "14", "16", "B"),
            ("Find the average of 10, 20, 30, 40, 50.", "20", "25", "30", "35", "C")
        ]
        for q, a, b, c, d, correct in manual_apt:
            add_q(f"[Logical reasoning] {q}", a, b, c, d, correct)

        for q_text, a, b, c, d, correct, topic in apt_list:
            Question.objects.create(
                category='aptitude',
                topic=topic,
                question_text=q_text,
                option_a=a, option_b=b, option_c=c, option_d=d, correct_option=correct
            )

        # --- Technical Questions (50 per role) ---
        roles = [
            "Python Developer", "Web Developer", "Data Analyst", "Full Stack Developer", "Machine Learning Engineer",
            "Business Analyst", "Digital Marketing Executive", "HR Associate", "Operations Analyst", "Project Coordinator",
            "Mechanical Design Engineer", "Electrical Systems Engineer", "Quality Control Engineer", "Electronics and Communication Engineer"
        ]
        
        for role in roles:
            for i in range(1, 51):
                # We'll use a mix of generic technical prompts templated for the role
                templates = [
                    f"Explain a deeply complex concept related to {role}.",
                    f"What is the most challenging problem you would face as a {role} and how would you solve it?",
                    f"Describe the architecture of a standard application built by a {role}.",
                    f"How do you ensure optimization and performance in your role as a {role}?",
                    f"What are the top 3 tools a {role} must master and why?"
                ]
                q_text = f"Technical Question {i}: {random.choice(templates)}"
                Question.objects.create(category='technical', role=role, question_text=q_text)

        # --- 50 HR Questions ---
        hr_templates = [
            "Tell me about a time you had to overcome a significant challenge.",
            "Where do you see yourself in 5 years?",
            "Describe a situation where you disagreed with a manager.",
            "How do you handle tight deadlines?",
            "What makes you unique for this position?",
            "Tell me about a time you failed and what you learned.",
            "How do you prioritize multiple tasks?",
            "Describe a time you showed extreme leadership.",
            "Why do you want to work here?",
            "What is your greatest weakness and how are you fixing it?"
        ]
        
        for i in range(1, 51):
            q_text = f"Behavioral Question {i}: {random.choice(hr_templates)}"
            Question.objects.create(category='hr', question_text=q_text)


        total_apt = Question.objects.filter(category='aptitude').count()
        total_tech = Question.objects.filter(category='technical').count()
        total_hr = Question.objects.filter(category='hr').count()

        self.stdout.write(self.style.SUCCESS(
            f'Successfully populated {total_apt} aptitude, {total_tech} technical, and {total_hr} HR questions!\nTotal questions: {Question.objects.count()}'
        ))
