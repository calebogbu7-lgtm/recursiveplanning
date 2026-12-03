from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User

from .models import (
    ExamYear,
    Subject,
    Topic,
    Subtopic,
)


# =========================================================
# STUDENT LOGIN FORM
# Login with username OR email address
# =========================================================

class StudentLoginForm(AuthenticationForm):

    username = forms.CharField(
        label="Username or email address",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter your username or email",
                "autocomplete": "username",
                "class": "form-control",
            }
        ),
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
                "class": "form-control",
            }
        ),
    )

    def clean(self):

        identifier = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")

        if not identifier or not password:
            return super().clean()

        identifier = identifier.strip()

        # Resolve email address to the account username.
        if "@" in identifier:

            user = User.objects.filter(
                email__iexact=identifier
            ).first()

            if not user:

                raise forms.ValidationError(
                    "No account was found with that email address."
                )

            identifier = user.username

        # Authenticate using the resolved username.
        self.cleaned_data["username"] = identifier

        return super().clean()


# =========================================================
# STUDENT REGISTRATION FORM
# =========================================================

class StudentRegistrationForm(forms.ModelForm):

    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "Enter your email address",
                "autocomplete": "email",
                "class": "form-control",
            }
        ),
    )

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Create a password",
                "autocomplete": "new-password",
                "class": "form-control",
            }
        ),
    )

    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Confirm your password",
                "autocomplete": "new-password",
                "class": "form-control",
            }
        ),
    )

    exam_year = forms.ModelChoiceField(
        queryset=ExamYear.objects.none(),
        required=False,
        empty_label="Select your JAMB exam year",
    )

    class Meta:

        model = User

        fields = (
            "username",
            "email",
            "password1",
            "password2",
            "exam_year",
        )

        widgets = {

            "username": forms.TextInput(
                attrs={
                    "placeholder": "Choose a username",
                    "autocomplete": "username",
                    "class": "form-control",
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["exam_year"].queryset = (
            ExamYear.objects.all().order_by("-year")
        )

    def clean_username(self):

        username = self.cleaned_data["username"].strip()

        if not username:

            raise forms.ValidationError(
                "Username is required."
            )

        if User.objects.filter(
            username__iexact=username
        ).exists():

            raise forms.ValidationError(
                "A user with this username already exists."
            )

        return username

    def clean_email(self):

        email = self.cleaned_data["email"].strip()

        if User.objects.filter(
            email__iexact=email
        ).exists():

            raise forms.ValidationError(
                "An account with this email address already exists."
            )

        return email

    def clean(self):

        cleaned_data = super().clean()

        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:

            self.add_error(
                "password2",
                "The passwords do not match.",
            )

        return cleaned_data

    def save(self, commit=True):

        user = super().save(commit=False)

        user.email = self.cleaned_data["email"]

        user.set_password(
            self.cleaned_data["password1"]
        )

        if commit:
            user.save()

        return user


# =========================================================
# PRACTICE SELECTION FORM
# =========================================================

class PracticeSelectionForm(forms.Form):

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

    DIFFICULTY_CHOICES = [
        ("", "All Difficulties"),
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    DURATION_CHOICES = [
        (15, "15 minutes"),
        (30, "30 minutes"),
        (45, "45 minutes"),
        (60, "60 minutes"),
        (90, "90 minutes"),
        (120, "120 minutes"),
    ]

    mode = forms.ChoiceField(
        choices=MODE_CHOICES,
        initial="practice",
        widget=forms.Select(),
    )

    exam_year = forms.ModelChoiceField(
        queryset=ExamYear.objects.none(),
        required=False,
        empty_label="All available years",
    )

    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        required=False,
        empty_label="All subjects",
    )

    topic = forms.ModelChoiceField(
        queryset=Topic.objects.none(),
        required=False,
        empty_label="All topics",
    )

    subtopic = forms.ModelChoiceField(
        queryset=Subtopic.objects.none(),
        required=False,
        empty_label="All subtopics",
    )

    source_type = forms.ChoiceField(
        choices=SOURCE_CHOICES,
        initial="all",
    )

    source_year = forms.IntegerField(
        required=False,
        min_value=1900,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "Example: 2025",
            }
        ),
    )

    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        required=False,
        initial="",
    )

    question_count = forms.IntegerField(
        min_value=1,
        max_value=200,
        initial=20,
    )

    order = forms.ChoiceField(
        choices=ORDER_CHOICES,
        initial="sequential",
    )

    duration_minutes = forms.TypedChoiceField(
        choices=DURATION_CHOICES,
        coerce=int,
        required=False,
        initial=30,
    )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["exam_year"].queryset = (
            ExamYear.objects.all().order_by("-year")
        )

        self.fields["subject"].queryset = (
            Subject.objects.all()
            .select_related("category")
            .order_by("name")
        )

        self.fields["topic"].queryset = (
            Topic.objects.all()
            .select_related("subject")
            .order_by("name")
        )

        self.fields["subtopic"].queryset = (
            Subtopic.objects.all()
            .select_related("topic")
            .order_by("name")
        )

    def clean(self):

        cleaned_data = super().clean()

        mode = cleaned_data.get("mode")
        subject = cleaned_data.get("subject")
        topic = cleaned_data.get("topic")
        subtopic = cleaned_data.get("subtopic")
        source_type = cleaned_data.get("source_type")
        source_year = cleaned_data.get("source_year")
        duration_minutes = cleaned_data.get("duration_minutes")

        if mode == "normal_exam" and not subject:

            self.add_error(
                "subject",
                "Select a subject for Normal Exam Mode.",
            )

        if mode == "normal_exam" and not duration_minutes:

            self.add_error(
                "duration_minutes",
                "Select an exam duration.",
            )

        if topic and subject:

            if topic.subject_id != subject.id:

                self.add_error(
                    "topic",
                    "The selected topic does not belong to the selected subject.",
                )

        if subtopic and topic:

            if subtopic.topic_id != topic.id:

                self.add_error(
                    "subtopic",
                    "The selected subtopic does not belong to the selected topic.",
                )

        if subtopic and not topic:

            self.add_error(
                "subtopic",
                "Select a topic before selecting a subtopic.",
            )

        if source_type == "past" and not source_year:

            self.add_error(
                "source_year",
                "Enter the year for past questions.",
            )

        if source_type != "past" and source_year:

            self.add_error(
                "source_year",
                "Source year can only be used with past questions.",
            )

        return cleaned_data
