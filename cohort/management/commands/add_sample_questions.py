from django.core.management.base import BaseCommand
from django.utils import timezone
from cohort.models import SATTest, Question, Choice
from datetime import timedelta

class Command(BaseCommand):
    help = 'Add sample questions to existing tests'

    def handle(self, *args, **kwargs):
        # Get or create tests
        now = timezone.now()
        
        # Update test dates
        for test in SATTest.objects.all():
            test.release_date = now - timedelta(days=1)
            test.deadline = now + timedelta(days=7)
            test.save()
            
            # Add questions if needed
            if test.question_set.count() < 20:
                modules = ['english_1', 'english_2', 'math_1', 'math_2']
                questions_per_module = 5
                
                for module in modules:
                    existing_count = test.question_set.filter(module=module).count()
                    needed_count = questions_per_module - existing_count
                    
                    for i in range(needed_count):
                        number = test.question_set.filter(module=module).count() + 1
                        
                        # Create question
                        question = Question.objects.create(
                            test=test,
                            module=module,
                            number=number,
                            text=f"Sample {module.title()} Question {number}"
                        )
                        
                        # Create choices
                        Choice.objects.create(
                            question=question,
                            text="Correct Answer",
                            is_correct=True
                        )
                        
                        for j in range(3):
                            Choice.objects.create(
                                question=question,
                                text=f"Wrong Answer {j+1}",
                                is_correct=False
                            )
        
        self.stdout.write(self.style.SUCCESS('Successfully added sample questions'))
