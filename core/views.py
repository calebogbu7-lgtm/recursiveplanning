from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    StudentLoginForm,
    StudentRegistrationForm,
    PracticeSelectionForm,
)
from .models import (
    ExamYear,
    PracticeSession,
    PracticeSessionQuestion,
    QuestionBookmark,
    StudentProfile,
)
from .services.question_selector import (
    build_session_questions,
    select_questions,
)


def get_profile(user):
    profile, _ = StudentProfile.objects.get_or_create(
        user=user
    )

    return profile


def home(request):
    return render(
        request,
        "core/home.html",
    )


def student_login(request):
    if request.user.is_authenticated:
        return redirect("student_dashboard")

    if request.method == "POST":

        form = StudentLoginForm(
            request,
            data=request.POST,
        )

        if form.is_valid():

            user = form.get_user()

            login(
                request,
                user,
            )

            return redirect("student_dashboard")

    else:

        form = StudentLoginForm()

    return render(
        request,
        "core/student_login.html",
        {
            "form": form,
        },
    )


@login_required(login_url="student_login")
def student_logout(request):

    if request.method == "POST":

        logout(request)

        return redirect("home")

    return redirect("home")


def register(request):

    if request.user.is_authenticated:
        return redirect("student_dashboard")

    if request.method == "POST":

        form = StudentRegistrationForm(
            request.POST
        )

        if form.is_valid():

            with transaction.atomic():

                user = form.save()

                StudentProfile.objects.create(
                    user=user,
                    exam_year=form.cleaned_data.get(
                        "exam_year"
                    ),
                )

            login(
                request,
                user,
            )

            return redirect("student_dashboard")

    else:

        form = StudentRegistrationForm()

    return render(
        request,
        "core/register.html",
        {
            "form": form,
        },
    )


@login_required(login_url="student_login")
def student_dashboard(request):

    profile = get_profile(
        request.user
    )

    sessions = (
        PracticeSession.objects
        .filter(
            student=request.user,
            status="submitted",
        )
        .select_related(
            "subject",
            "topic",
            "subtopic",
        )
        .order_by(
            "-submitted_at"
        )
    )

    completed_attempts = sessions.count()

    questions_practised = sum(
        session.question_count
        for session in sessions
    )

    correct_answers = sum(
        session.correct_count
        for session in sessions
    )

    total_answered = sum(
        session.correct_count
        + session.incorrect_count
        for session in sessions
    )

    if total_answered:
        accuracy = round(
            (
                correct_answers
                / total_answered
            )
            * 100
        )
    else:
        accuracy = 0

    practice_history = []

    for session in sessions:

        answered = (
            session.correct_count
            + session.incorrect_count
        )

        if answered:
            session.accuracy = round(
                (
                    session.correct_count
                    / answered
                )
                * 100
            )
        else:
            session.accuracy = 0

        practice_history.append(
            session
        )

    return render(
        request,
        "core/student_dashboard.html",
        {
            "profile": profile,
            "completed_attempts": completed_attempts,
            "questions_practised": questions_practised,
            "correct_answers": correct_answers,
            "accuracy": accuracy,
            "practice_history": practice_history,
        },
    )


@login_required(login_url="student_login")
def practice_setup(request):

    profile = get_profile(
        request.user
    )

    if request.method == "POST":

        form = PracticeSelectionForm(
            request.POST
        )

        if form.is_valid():

            data = form.cleaned_data

            exam_year = data.get(
                "exam_year"
            )

            subject = data.get(
                "subject"
            )

            topic = data.get(
                "topic"
            )

            subtopic = data.get(
                "subtopic"
            )

            source_type = data.get(
                "source_type"
            )

            source_year = data.get(
                "source_year"
            )

            difficulty = data.get(
                "difficulty"
            )

            question_count = data.get(
                "question_count"
            )

            order = data.get(
                "order"
            )

            mode = data.get(
                "mode"
            )

            duration_minutes = data.get(
                "duration_minutes"
            )

            try:

                questions = select_questions(
                    exam_year=exam_year,
                    subject=subject,
                    topic=topic,
                    subtopic=subtopic,
                    source_type=source_type,
                    source_year=source_year,
                    difficulty=difficulty,
                    question_count=question_count,
                    order=order,
                )

            except ValueError as exc:

                form.add_error(
                    "question_count",
                    str(exc),
                )

            else:

                now = timezone.now()

                ends_at = None

                if mode == "normal_exam":

                    ends_at = (
                        now
                        + timezone.timedelta(
                            minutes=duration_minutes
                        )
                    )

                with transaction.atomic():

                    session = PracticeSession.objects.create(
                        student=request.user,
                        mode=mode,
                        exam_year=exam_year,
                        subject=subject,
                        topic=topic,
                        subtopic=subtopic,
                        source_type=source_type,
                        source_year=source_year,
                        difficulty=difficulty,
                        question_count=question_count,
                        order_mode=order,
                        duration_minutes=duration_minutes,
                        ends_at=ends_at,
                        started_at=now,
                        status="in_progress",
                    )

                    build_session_questions(
                        session,
                        questions,
                    )

                return redirect(
                    "practice_session_question",
                    session_id=session.id,
                    position=1,
                )

    else:

        initial = {}

        if profile.exam_year:
            initial["exam_year"] = (
                profile.exam_year
            )

        form = PracticeSelectionForm(
            initial=initial
        )

    return render(
        request,
        "core/practice_setup.html",
        {
            "form": form,
        },
    )


def _get_owned_session(
    request,
    session_id,
):
    return get_object_or_404(
        PracticeSession,
        id=session_id,
        student=request.user,
    )


def _submit_session(session):

    if session.status == "submitted":
        return

    session_questions = (
        PracticeSessionQuestion.objects
        .filter(
            session=session
        )
        .select_related(
            "question"
        )
        .order_by(
            "position"
        )
    )

    correct_count = 0
    incorrect_count = 0
    unanswered_count = 0

    for item in session_questions:

        selected = item.selected_option

        if not selected:

            item.is_correct = False
            unanswered_count += 1

        elif selected == item.question.correct_option:

            item.is_correct = True
            correct_count += 1

        else:

            item.is_correct = False
            incorrect_count += 1

        item.save(
            update_fields=[
                "is_correct",
            ]
        )

    if session.question_count:

        score = round(
            (
                correct_count
                / session.question_count
            )
            * 100
        )

    else:

        score = 0

    session.correct_count = (
        correct_count
    )

    session.incorrect_count = (
        incorrect_count
    )

    session.unanswered_count = (
        unanswered_count
    )

    session.score = score

    session.status = "submitted"

    session.submitted_at = (
        timezone.now()
    )

    session.save(
        update_fields=[
            "correct_count",
            "incorrect_count",
            "unanswered_count",
            "score",
            "status",
            "submitted_at",
        ]
    )


@login_required(login_url="student_login")
def practice_session_question(
    request,
    session_id,
    position,
):

    session = _get_owned_session(
        request,
        session_id,
    )

    if session.status == "submitted":

        return redirect(
            "practice_session_results",
            session_id=session.id,
        )

    if session.status == "abandoned":

        raise Http404(
            "This session is no longer available."
        )

    session_question = get_object_or_404(
        PracticeSessionQuestion.objects
        .select_related(
            "question",
            "question__subtopic",
            "question__subtopic__topic",
        ),
        session=session,
        position=position,
    )

    if (
        session.mode == "normal_exam"
        and session.ends_at
        and timezone.now() >= session.ends_at
    ):

        with transaction.atomic():

            session_locked = (
                PracticeSession.objects
                .select_for_update()
                .get(
                    id=session.id
                )
            )

            if session_locked.status == "in_progress":

                _submit_session(
                    session_locked
                )

        return redirect(
            "practice_session_results",
            session_id=session.id,
        )

    if request.method == "POST":

        selected_option = (
            request.POST.get(
                "selected_option"
            )
        )

        if selected_option in {
            "A",
            "B",
            "C",
            "D",
        }:

            session_question.selected_option = (
                selected_option
            )

            session_question.answered_at = (
                timezone.now()
            )

            session_question.save(
                update_fields=[
                    "selected_option",
                    "answered_at",
                ]
            )

        action = request.POST.get(
            "action"
        )

        if action == "previous":

            if position > 1:

                return redirect(
                    "practice_session_question",
                    session_id=session.id,
                    position=position - 1,
                )

        if action == "next":

            if position < session.question_count:

                return redirect(
                    "practice_session_question",
                    session_id=session.id,
                    position=position + 1,
                )

        if action == "submit":

            if request.POST.get(
                "confirm_submit"
            ) == "yes":

                with transaction.atomic():

                    session_locked = (
                        PracticeSession.objects
                        .select_for_update()
                        .get(
                            id=session.id
                        )
                    )

                    if session_locked.status == "in_progress":

                        _submit_session(
                            session_locked
                        )

                return redirect(
                    "practice_session_results",
                    session_id=session.id,
                )

    session_questions = (
        PracticeSessionQuestion.objects
        .filter(
            session=session
        )
        .order_by(
            "position"
        )
    )

    answered_count = (
        session_questions
        .exclude(
            selected_option__isnull=True
        )
        .exclude(
            selected_option=""
        )
        .count()
    )

    unanswered_count = (
        session.question_count
        - answered_count
    )

    navigator = [
        {
            "position": item.position,
            "answered": bool(
                item.selected_option
            ),
        }
        for item in session_questions
    ]

    is_bookmarked = (
        QuestionBookmark.objects
        .filter(
            student=request.user,
            question=session_question.question,
        )
        .exists()
    )

    remaining_seconds = 0

    if (
        session.mode == "normal_exam"
        and session.ends_at
    ):

        remaining_seconds = max(
            int(
                (
                    session.ends_at
                    - timezone.now()
                ).total_seconds()
            ),
            0,
        )

    return render(
        request,
        "core/practice_session_question.html",
        {
            "session": session,
            "session_question": session_question,
            "total_questions": session.question_count,
            "answered_count": answered_count,
            "unanswered_count": unanswered_count,
            "navigator": navigator,
            "is_bookmarked": is_bookmarked,
            "remaining_seconds": remaining_seconds,
        },
    )


@login_required(login_url="student_login")
def submit_practice_session(
    request,
    session_id,
):

    session = _get_owned_session(
        request,
        session_id,
    )

    if session.status == "submitted":

        return redirect(
            "practice_session_results",
            session_id=session.id,
        )

    if request.method != "POST":

        return redirect(
            "practice_session_question",
            session_id=session.id,
            position=1,
        )

    with transaction.atomic():

        session_locked = (
            PracticeSession.objects
            .select_for_update()
            .get(
                id=session.id
            )
        )

        if session_locked.status == "in_progress":

            _submit_session(
                session_locked
            )

    return redirect(
        "practice_session_results",
        session_id=session.id,
    )


@login_required(login_url="student_login")
def practice_session_results(
    request,
    session_id,
):

    session = _get_owned_session(
        request,
        session_id,
    )

    if session.status != "submitted":

        return redirect(
            "practice_session_question",
            session_id=session.id,
            position=1,
        )

    session_questions = list(
        PracticeSessionQuestion.objects
        .filter(
            session=session
        )
        .select_related(
            "question"
        )
        .order_by(
            "position"
        )
    )

    answered_count = (
        session.correct_count
        + session.incorrect_count
    )

    if answered_count:

        accuracy = round(
            (
                session.correct_count
                / answered_count
            )
            * 100
        )

    else:

        accuracy = 0

    bookmarked_question_ids = set(
        QuestionBookmark.objects
        .filter(
            student=request.user,
            question_id__in=[
                item.question_id
                for item in session_questions
            ],
        )
        .values_list(
            "question_id",
            flat=True,
        )
    )

    return render(
        request,
        "core/practice_session_results.html",
        {
            "session": session,
            "session_questions": session_questions,
            "accuracy": accuracy,
            "bookmarked_question_ids": bookmarked_question_ids,
        },
    )


@login_required(login_url="student_login")
def toggle_bookmark(
    request,
    question_id,
):

    question = get_object_or_404(
        __import__(
            "core.models",
            fromlist=["Question"],
        ).Question,
        id=question_id,
    )

    bookmark, created = (
        QuestionBookmark.objects.get_or_create(
            student=request.user,
            question=question,
        )
    )

    if created:

        messages.success(
            request,
            "Question bookmarked.",
        )

    else:

        bookmark.delete()

        messages.success(
            request,
            "Question removed from bookmarks.",
        )

    next_url = request.POST.get(
        "next"
    )

    if next_url:
        return redirect(next_url)

    return redirect(
        "practice_setup"
    )