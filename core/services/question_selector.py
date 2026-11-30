import random

from django.db.models import QuerySet

from ..models import Question


def get_available_questions(
    *,
    exam_year=None,
    subject=None,
    topic=None,
    subtopic=None,
    source_type="all",
    source_year=None,
    difficulty=None,
) -> QuerySet:
    """
    Return published questions matching the selected filters.
    """

    questions = (
        Question.objects
        .filter(status="published")
        .select_related(
            "subtopic",
            "subtopic__topic",
            "subtopic__topic__subject",
        )
    )

    if exam_year is not None:
        questions = questions.filter(
            subtopic__topic__subject__syllabus_versions__year=exam_year.year
        )

    if subject is not None:
        questions = questions.filter(
            subtopic__topic__subject=subject
        )

    if topic is not None:
        questions = questions.filter(
            subtopic__topic=topic
        )

    if subtopic is not None:
        questions = questions.filter(
            subtopic=subtopic
        )

    if source_type == "past":
        questions = questions.filter(
            source_type="past_question"
        )

    elif source_type == "model":
        questions = questions.filter(
            source_type="model_question"
        )

    if source_year is not None:
        questions = questions.filter(
            source_year=source_year
        )

    if difficulty:
        questions = questions.filter(
            difficulty=difficulty
        )

    return questions.distinct()


def select_questions(
    *,
    exam_year=None,
    subject=None,
    topic=None,
    subtopic=None,
    source_type="all",
    source_year=None,
    difficulty=None,
    question_count=20,
    order="sequential",
):
    """
    Select the requested number of questions.

    Returns a list of Question objects.
    Raises ValueError when there are not enough questions.
    """

    questions = get_available_questions(
        exam_year=exam_year,
        subject=subject,
        topic=topic,
        subtopic=subtopic,
        source_type=source_type,
        source_year=source_year,
        difficulty=difficulty,
    )

    available_count = questions.count()

    if available_count < question_count:
        raise ValueError(
            f"Only {available_count} questions are available "
            f"for the selected criteria."
        )

    if order == "random":

        question_ids = list(
            questions.values_list(
                "id",
                flat=True,
            )
        )

        selected_ids = random.sample(
            question_ids,
            question_count,
        )

        questions_by_id = {
            question.id: question
            for question in questions.filter(
                id__in=selected_ids
            )
        }

        return [
            questions_by_id[question_id]
            for question_id in selected_ids
        ]

    return list(
        questions.order_by("id")[:question_count]
    )


def build_session_questions(
    session,
    questions,
):
    """
    Create the PracticeSessionQuestion records for a session.

    Positions always begin at 1.
    """

    from ..models import PracticeSessionQuestion

    session_questions = []

    for position, question in enumerate(
        questions,
        start=1,
    ):
        session_questions.append(
            PracticeSessionQuestion(
                session=session,
                question=question,
                position=position,
            )
        )

    PracticeSessionQuestion.objects.bulk_create(
        session_questions
    )

    return session_questions