from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from marketplace.models import BookingRequest, Review, Skill

from .forms import CustomUserCreationForm


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your account was created. You can log in now.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def account(request):
    context = {
        'posted_skill_count': Skill.objects.filter(owner=request.user).count(),
        'booking_request_count': BookingRequest.objects.filter(requester=request.user).count(),
        'review_count': Review.objects.filter(reviewer=request.user).count(),
    }
    return render(request, 'users/account.html', context)

# Create your views here.
