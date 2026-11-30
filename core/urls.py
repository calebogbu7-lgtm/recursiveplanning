from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.home,
        name="home",
    ),

    path(
        "login/",
        views.student_login,
        name="student_login",
    ),

    path(
        "register/",
        views.register,
        name="register",
    ),

    path(
        "logout/",
        views.student_logout,
        name="student_logout",
    ),

    path(
        "dashboard/",
        views.student_dashboard,
        name="student_dashboard",
    ),

    path(
        "practice/",
        views.practice_setup,
        name="practice_setup",
    ),

    path(
        "practice/session/<int:session_id>/question/<int:position>/",
        views.practice_session_question,
        name="practice_session_question",
    ),

    path(
        "practice/session/<int:session_id>/submit/",
        views.submit_practice_session,
        name="submit_practice_session",
    ),

    path(
        "practice/session/<int:session_id>/results/",
        views.practice_session_results,
        name="practice_session_results",
    ),

    path(
        "practice/bookmark/<int:question_id>/",
        views.toggle_bookmark,
        name="toggle_bookmark",
    ),
]