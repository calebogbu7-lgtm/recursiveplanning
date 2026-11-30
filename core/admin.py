from django.contrib import admin

from .models import (
    Category,
    Subject,
    SyllabusVersion,
    Topic,
    Subtopic,
    Question,
    ExamYear,
    StudentProfile,
    PracticeSession,
    PracticeSessionQuestion,
    QuestionBookmark,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
    )

    search_fields = (
        "name",
        "code",
    )

    ordering = (
        "name",
    )


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
    )

    list_filter = (
        "category",
    )

    search_fields = (
        "name",
    )

    ordering = (
        "name",
    )


@admin.register(SyllabusVersion)
class SyllabusVersionAdmin(admin.ModelAdmin):
    list_display = (
        "subject",
        "year",
    )

    list_filter = (
        "year",
        "subject",
    )

    search_fields = (
        "subject__name",
    )

    ordering = (
        "-year",
        "subject__name",
    )


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "subject",
    )

    list_filter = (
        "subject",
    )

    search_fields = (
        "name",
        "subject__name",
    )

    ordering = (
        "subject__name",
        "name",
    )


@admin.register(Subtopic)
class SubtopicAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "topic",
    )

    list_filter = (
        "topic__subject",
        "topic",
    )

    search_fields = (
        "name",
        "topic__name",
        "topic__subject__name",
    )

    ordering = (
        "topic__subject__name",
        "topic__name",
        "name",
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "short_text",
        "subtopic",
        "correct_option",
        "difficulty",
        "source_type",
        "source_year",
        "status",
    )

    list_filter = (
        "status",
        "difficulty",
        "source_type",
        "source_year",
        "subtopic__topic__subject",
    )

    search_fields = (
        "text",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "explanation",
    )

    list_editable = (
        "status",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Question",
            {
                "fields": (
                    "subtopic",
                    "text",
                    "option_a",
                    "option_b",
                    "option_c",
                    "option_d",
                    "correct_option",
                    "explanation",
                )
            },
        ),
        (
            "Classification",
            {
                "fields": (
                    "difficulty",
                    "source_type",
                    "source_year",
                    "status",
                )
            },
        ),
        (
            "System Information",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Question")
    def short_text(self, obj):
        if len(obj.text) <= 80:
            return obj.text

        return f"{obj.text[:80]}..."


@admin.register(ExamYear)
class ExamYearAdmin(admin.ModelAdmin):
    list_display = (
        "year",
    )

    search_fields = (
        "year",
    )

    ordering = (
        "-year",
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "exam_year",
    )

    list_filter = (
        "exam_year",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    ordering = (
        "user__username",
    )


@admin.register(PracticeSession)
class PracticeSessionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "mode",
        "status",
        "question_count",
        "score",
        "correct_count",
        "incorrect_count",
        "unanswered_count",
        "started_at",
        "submitted_at",
    )

    list_filter = (
        "mode",
        "status",
        "source_type",
        "difficulty",
        "started_at",
        "submitted_at",
    )

    search_fields = (
        "student__username",
    )

    ordering = (
        "-started_at",
    )

    readonly_fields = (
        "started_at",
        "submitted_at",
    )


@admin.register(PracticeSessionQuestion)
class PracticeSessionQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "session",
        "position",
        "question",
        "selected_option",
        "is_correct",
        "answered_at",
    )

    list_filter = (
        "is_correct",
        "selected_option",
        "answered_at",
    )

    search_fields = (
        "session__student__username",
        "question__text",
    )

    ordering = (
        "-session__started_at",
        "position",
    )

    readonly_fields = (
        "answered_at",
    )


@admin.register(QuestionBookmark)
class QuestionBookmarkAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "question",
        "created_at",
    )

    search_fields = (
        "student__username",
        "question__text",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "created_at",
    )