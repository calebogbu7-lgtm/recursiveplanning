from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )

    code = models.CharField(
        max_length=50,
        unique=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Subject(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="subjects",
    )

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class SyllabusVersion(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="syllabus_versions",
    )

    year = models.PositiveIntegerField()

    class Meta:
        ordering = ["-year"]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "year"],
                name="unique_subject_syllabus_year",
            )
        ]

    def __str__(self):
        return f"{self.subject.name} - {self.year}"


class Topic(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="topics",
    )

    name = models.CharField(
        max_length=200,
    )

    class Meta:
        ordering = [
            "subject__name",
            "name",
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "name"],
                name="unique_topic_per_subject",
            )
        ]

    def __str__(self):
        return f"{self.subject.name} - {self.name}"


class Subtopic(models.Model):
    topic = models.ForeignKey(
        Topic,
        on_delete=models.PROTECT,
        related_name="subtopics",
    )

    name = models.CharField(
        max_length=200,
    )

    class Meta:
        ordering = [
            "topic__subject__name",
            "topic__name",
            "name",
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["topic", "name"],
                name="unique_subtopic_per_topic",
            )
        ]

    def __str__(self):
        return f"{self.topic.name} - {self.name}"


class Question(models.Model):

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    SOURCE_TYPE_CHOICES = [
        ("past_question", "Past Question"),
        ("model_question", "Model Question"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("under_review", "Under Review"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    OPTION_CHOICES = [
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
    ]

    subtopic = models.ForeignKey(
        Subtopic,
        on_delete=models.PROTECT,
        related_name="questions",
    )

    text = models.TextField()

    option_a = models.TextField()

    option_b = models.TextField()

    option_c = models.TextField()

    option_d = models.TextField()

    correct_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES,
    )

    explanation = models.TextField(
        blank=True,
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default="medium",
    )

    source_type = models.CharField(
        max_length=30,
        choices=SOURCE_TYPE_CHOICES,
        default="model_question",
    )

    source_year = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        errors = {}

        if not self.text.strip():
            errors["text"] = "Question text is required."

        option_fields = [
            "option_a",
            "option_b",
            "option_c",
            "option_d",
        ]

        for field_name in option_fields:
            value = getattr(self, field_name, "")

            if not value or not value.strip():
                errors[field_name] = "This option is required."

        if self.source_type == "past_question":

            if self.source_year is None:
                errors["source_year"] = (
                    "Past questions must have a source year."
                )

            elif self.source_year < 1900:
                errors["source_year"] = (
                    "Source year must be 1900 or later."
                )

        elif self.source_type == "model_question":

            if self.source_year is not None:
                errors["source_year"] = (
                    "Model questions cannot have a source year."
                )

        if self.status == "published":

            if not self.explanation.strip():
                errors["explanation"] = (
                    "Published questions must have an explanation."
                )

        if errors:
            raise ValidationError(errors)

    def get_option_text(self, option):
        option_map = {
            "A": self.option_a,
            "B": self.option_b,
            "C": self.option_c,
            "D": self.option_d,
        }

        return option_map.get(option, "")

    def __str__(self):
        return self.text[:80]


class ExamYear(models.Model):
    year = models.PositiveIntegerField(
        unique=True,
    )

    class Meta:
        ordering = ["-year"]

    def __str__(self):
        return str(self.year)


class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )

    exam_year = models.ForeignKey(
        ExamYear,
        on_delete=models.PROTECT,
        related_name="students",
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.user.username


class PracticeSession(models.Model):

    MODE_CHOICES = [
        ("practice", "Practice Mode"),
        ("normal_exam", "Normal Exam Mode"),
    ]

    SOURCE_CHOICES = [
        ("all", "All Questions"),
        ("past", "Past Questions"),
        ("model", "Model Questions"),
    ]

    ORDER_CHOICES = [
        ("sequential", "Sequential"),
        ("random", "Random"),
    ]

    STATUS_CHOICES = [
        ("in_progress", "In Progress"),
        ("submitted", "Submitted"),
        ("abandoned", "Abandoned"),
    ]

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="practice_sessions",
    )

    exam_year = models.ForeignKey(
        ExamYear,
        on_delete=models.PROTECT,
        related_name="practice_sessions",
        null=True,
        blank=True,
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="practice_sessions",
        null=True,
        blank=True,
    )

    topic = models.ForeignKey(
        Topic,
        on_delete=models.PROTECT,
        related_name="practice_sessions",
        null=True,
        blank=True,
    )

    subtopic = models.ForeignKey(
        Subtopic,
        on_delete=models.PROTECT,
        related_name="practice_sessions",
        null=True,
        blank=True,
    )

    mode = models.CharField(
        max_length=20,
        choices=MODE_CHOICES,
        default="practice",
    )

    source_type = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default="all",
    )

    source_year = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        null=True,
        blank=True,
    )

    question_count = models.PositiveIntegerField(
        default=0,
    )

    order_mode = models.CharField(
        max_length=20,
        choices=ORDER_CHOICES,
        default="sequential",
    )

    duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    ends_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    started_at = models.DateTimeField(
        auto_now_add=True,
    )

    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    score = models.PositiveIntegerField(
        default=0,
    )

    correct_count = models.PositiveIntegerField(
        default=0,
    )

    incorrect_count = models.PositiveIntegerField(
        default=0,
    )

    unanswered_count = models.PositiveIntegerField(
        default=0,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="in_progress",
    )

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"{self.mode} - "
            f"{self.id}"
        )


class PracticeSessionQuestion(models.Model):

    OPTION_CHOICES = [
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
    ]

    session = models.ForeignKey(
        PracticeSession,
        on_delete=models.CASCADE,
        related_name="session_questions",
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.PROTECT,
        related_name="practice_session_questions",
    )

    position = models.PositiveIntegerField()

    selected_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES,
        null=True,
        blank=True,
    )

    answered_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_correct = models.BooleanField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["position"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "session",
                    "question",
                ],
                name="unique_question_per_practice_session",
            ),
            models.UniqueConstraint(
                fields=[
                    "session",
                    "position",
                ],
                name="unique_position_per_practice_session",
            ),
        ]

    def __str__(self):
        return (
            f"Session {self.session_id} - "
            f"Question {self.position}"
        )


class QuestionBookmark(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="question_bookmarks",
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "student",
                    "question",
                ],
                name="unique_student_question_bookmark",
            )
        ]

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"Question {self.question_id}"
        )