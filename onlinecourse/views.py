from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.urls import reverse
from django.views import generic
import logging
from .models import Course, Enrollment, Question, Choice, Submission

logger = logging.getLogger(__name__)


def extract_answers(request):
    submitted_anwsers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST[key]
            choice_id = int(value)
            submitted_anwsers.append(choice_id)
    return submitted_anwsers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment = Enrollment.objects.get(user=user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    choices = extract_answers(request)
    submission.choices.set(choices)
    submission_id = submission.id
    return HttpResponseRedirect(
        reverse(viewname='onlinecourse:exam_result', args=(course_id, submission_id,))
    )


def show_exam_result(request, course_id, submission_id):
    context = {}
    course = get_object_or_404(Course, pk=course_id)
    submission = Submission.objects.get(id=submission_id)
    choices = submission.choices.all()
    selected_ids = [choice.id for choice in choices]

    total_score = 0
    possible_score = 0
    questions = course.question_set.all()

    for question in questions:
        possible_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade

    grade = int((total_score / possible_score) * 100) if possible_score > 0 else 0

    context['course'] = course
    context['grade'] = grade
    context['total_score'] = total_score
    context['possible_score'] = possible_score
    context['choices'] = choices
    context['selected_ids'] = selected_ids

    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)