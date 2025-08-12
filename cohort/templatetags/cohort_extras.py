from django import template

register = template.Library()

@register.filter
def correct_count(answer_list):
    """Count correct answers in a list of answers"""
    return sum(1 for answer in answer_list if answer.selected_choice and answer.selected_choice.is_correct)
