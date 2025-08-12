from django.core.management.base import BaseCommand
from django.utils import timezone
from cohort.models import SATTest, Question, Choice
from datetime import timedelta

class Command(BaseCommand):
    help = 'Adds a full SAT test with 10 unique questions per module to the database'

    def handle(self, *args, **kwargs):
        test, created = SATTest.objects.get_or_create(
            name="Full SAT Test",
            defaults={
                'description': "A complete SAT test with questions from all four modules",
                'test_type': 'SAT',
                'release_date': timezone.now(),
                'deadline': timezone.now() + timedelta(days=7)
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created new test: {test.name}'))
        else:
            self.stdout.write(f'Using existing test: {test.name}')

        questions_data = {
            'english_1': [
                {"text": "Choose the correct word: The scientist's theory was based on ______ evidence.",
                 "choices": [("empirical", True), ("empiric", False), ("empiricism", False), ("empirically", False)]},
                {"text": "Identify the grammatically correct sentence:",
                 "choices": [("Neither of the books are interesting.", False), ("Neither of the books is interesting.", True),
                             ("Neither books is interesting.", False), ("Neither book are interesting.", False)]},
                # Add 8 more questions...
            ],
            'english_2': [
                {"text": "Which sentence uses correct parallel structure?",
                 "choices": [("She enjoys swimming, running, and to bike.", False),
                             ("She enjoys swimming, running, and biking.", True),
                             ("She enjoys to swim, running, and biking.", False),
                             ("She enjoys swimming, to run, and biking.", False)]},
                # Add 9 more questions...
            ],
            'math_1': [
                {"text": "Solve for x: 2x + 3 = 11",
                 "choices": [("x = 4", True), ("x = 5", False), ("x = 3", False), ("x = 6", False)]},
                {"text": "If f(x) = 3x + 2, what is f(5)?",
                 "choices": [("17", True), ("15", False), ("20", False), ("14", False)]},
                # Add 8 more questions...
            ],
            'math_2': [
                {"text": "Find the derivative of f(x) = x^2 + 3x - 5",
                 "choices": [("2x + 3", True), ("2x - 3", False), ("x + 3", False), ("x^2 + 3", False)]},
                {"text": "What is the integral of 2x?",
                 "choices": [("x^2 + C", True), ("2x + C", False), ("x^2 - C", False), ("2x^2 + C", False)]},
                # Add 8 more questions...
            ]
        }

        for module, questions in questions_data.items():
            for i, question_data in enumerate(questions, start=1):
                question, created = Question.objects.get_or_create(
                    test=test,
                    module=module,
                    number=i,
                    defaults={'text': question_data['text']}
                )
                if created:
                    self.stdout.write(f'Created question {module}-{i}')
                    for choice_text, is_correct in question_data['choices']:
                        Choice.objects.create(question=question, text=choice_text, is_correct=is_correct)

        self.stdout.write(self.style.SUCCESS('Successfully added full SAT test'))
