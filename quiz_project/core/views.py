from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login, logout
from .models import (
    Category,
    Quiz,
    Question,
    Result
)


from .models import Category


def home(request):

    categories = Category.objects.all()

    return render(
        request,
        'core/home.html',
        {
            'categories': categories
        }
    )


def register(request):

    if request.method == 'POST':

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm = request.POST['confirm_password']

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )

        messages.success(request, "Account created successfully")
        return redirect('register')

    return render(request, 'core/register.html')


def login_view(request):

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                f"Welcome {username}"
            )

            return redirect('home')

        else:

            messages.error(
                request,
                "Invalid username or password"
            )

            return redirect('login')

    return render(request, 'core/login.html')


def logout_view(request):

    logout(request)

    messages.success(
        request,
        "Logged out successfully"
    )

    return redirect('login')


def category_quizzes(request, category_id):

    quizzes = Quiz.objects.filter(
        category_id=category_id
    )

    return render(
        request,
        'core/quizzes_by_category.html',
        {
            'quizzes': quizzes
        }
    )
    
    
def quiz_detail(request, quiz_id):

    quiz = Quiz.objects.get(id=quiz_id)

    questions = Question.objects.filter(
        quiz=quiz
    )

    score = None
    
    results = {}

    if request.method == 'POST':

        score = 0

        for question in questions:

            selected = request.POST.get(
                f'question_{question.id}'
            )

            correct_option = question.options.get(
                is_correct=True
            )

            if selected == str(correct_option.id):
                score += 1
                
                results[question.id] = {
    'selected': selected,
    'correct': correct_option.id
}
        if request.user.is_authenticated:

         Result.objects.create(
    user=request.user,
    quiz=quiz,
    score=score,
    total=questions.count()
)
    context = {
    'quiz': quiz,
    'questions': questions,
    'score': score,
    'results': results
}

    return render(
        request,
        'core/quiz_detail.html',
        context
    )
    
def profile(request):

    results = Result.objects.filter(
        user=request.user
    )

    total_attempts = results.count()

    highest_score = 0

    for result in results:

        if result.score > highest_score:

            highest_score = result.score

    context = {

        'total_attempts': total_attempts,

        'highest_score': highest_score

    }

    return render(
        request,
        'core/profile.html',
        context
    )