from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingRequestForm, ReviewForm, SkillForm
from .models import BookingRequest, Skill


def _build_skill_detail_context(request, skill, review_form=None, booking_form=None):
    existing_booking_request = None
    existing_review = None
    can_review = False

    if request.user.is_authenticated and request.user != skill.owner:
        existing_booking_request = (
            skill.booking_requests.filter(requester=request.user)
            .order_by('-created_at')
            .first()
        )
        existing_review = skill.reviews.filter(reviewer=request.user).first()
        can_review = existing_booking_request is not None and existing_review is None

    return {
        'skill': skill,
        'can_review': can_review,
        'existing_booking_request': existing_booking_request,
        'existing_review': existing_review,
        'review_form': review_form or ReviewForm(),
        'booking_form': booking_form or BookingRequestForm(),
    }


def skill_list(request):
    search_query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    availability = request.GET.get('availability', '')
    price_filter = request.GET.get('pricing', '')
    skills = (
        Skill.objects.select_related('owner')
        .annotate(
            review_count=Count('reviews', distinct=True),
            average_rating=Avg('reviews__rating'),
        )
    )

    if search_query:
        skills = skills.filter(
            Q(title__icontains=search_query)
            | Q(category__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(owner__username__icontains=search_query)
        )
    if category:
        skills = skills.filter(category=category)
    if availability:
        skills = skills.filter(availability_status=availability)
    if price_filter == 'free':
        skills = skills.filter(is_free=True)
    elif price_filter == 'paid':
        skills = skills.filter(is_free=False)

    context = {
        'skills': skills,
        'search_query': search_query,
        'selected_category': category,
        'selected_availability': availability,
        'selected_pricing': price_filter,
        'category_choices': Skill.CATEGORY_CHOICES,
        'availability_choices': Skill.AVAILABILITY_CHOICES,
    }
    return render(request, 'marketplace/skill_list.html', context)


def skill_detail(request, skill_id):
    skill = get_object_or_404(
        Skill.objects.select_related('owner').prefetch_related(
            'reviews__reviewer',
            'booking_requests__requester',
        ),
        id=skill_id,
    )
    context = _build_skill_detail_context(request, skill)
    return render(request, 'marketplace/skill_detail.html', context)


@login_required
def skill_create(request):
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            # commit=False lets us attach the logged-in user before saving.
            skill = form.save(commit=False)
            skill.owner = request.user
            skill.save()
            messages.success(request, 'Your skill post was created.')
            return redirect('marketplace:skill_detail', skill_id=skill.id)
    else:
        form = SkillForm()

    return render(request, 'marketplace/skill_form.html', {'form': form, 'page_title': 'Post a Skill'})


@login_required
def skill_update(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id, owner=request.user)

    if request.method == 'POST':
        form = SkillForm(request.POST, instance=skill)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your skill post was updated.')
            return redirect('marketplace:skill_detail', skill_id=skill.id)
    else:
        form = SkillForm(instance=skill)

    return render(request, 'marketplace/skill_form.html', {'form': form, 'page_title': 'Edit Skill'})


@login_required
def skill_delete(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id, owner=request.user)

    if request.method == 'POST':
        skill.delete()
        messages.success(request, 'Your skill post was deleted.')
        return redirect('marketplace:dashboard')

    return render(request, 'marketplace/skill_confirm_delete.html', {'skill': skill})


@login_required
def dashboard(request):
    user_skills = (
        Skill.objects.filter(owner=request.user)
        .annotate(
            review_count=Count('reviews', distinct=True),
            request_count=Count('booking_requests', distinct=True),
        )
    )
    incoming_booking_requests = (
        BookingRequest.objects.select_related('skill', 'requester')
        .filter(skill__owner=request.user)
        .order_by('status', '-created_at')
    )
    booking_requests = (
        request.user.booking_requests.select_related('skill', 'skill__owner')
        .order_by('-created_at')
    )
    context = {
        'user_skills': user_skills,
        'incoming_booking_requests': incoming_booking_requests,
        'booking_requests': booking_requests,
    }
    return render(request, 'marketplace/dashboard.html', context)


@login_required
def add_review(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    if request.method != 'POST':
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    if skill.owner == request.user:
        messages.error(request, 'You cannot review your own skill post.')
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    has_booking_request = skill.booking_requests.filter(requester=request.user).exists()
    if not has_booking_request:
        messages.error(request, 'Submit a booking request before leaving a review.')
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    if skill.reviews.filter(reviewer=request.user).exists():
        messages.error(request, 'You already reviewed this skill.')
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.skill = skill
        review.reviewer = request.user
        review.save()
        messages.success(request, 'Your review was added.')
    else:
        messages.error(request, 'Please correct the review form and try again.')
        context = _build_skill_detail_context(request, skill, review_form=form)
        return render(request, 'marketplace/skill_detail.html', context, status=400)

    return redirect('marketplace:skill_detail', skill_id=skill.id)


@login_required
def add_booking_request(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    if request.method != 'POST':
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    if skill.owner == request.user:
        messages.error(request, 'You cannot book your own skill post.')
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    if skill.availability_status == 'Closed':
        messages.error(request, 'This skill is currently closed for new booking requests.')
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    existing_request = (
        BookingRequest.objects.filter(skill=skill, requester=request.user)
        .exclude(status='Declined')
        .order_by('-created_at')
        .first()
    )
    if existing_request:
        messages.info(
            request,
            f'You already have a {existing_request.status.lower()} request for this skill.',
        )
        return redirect('marketplace:skill_detail', skill_id=skill.id)

    form = BookingRequestForm(request.POST)
    if form.is_valid():
        booking_request = form.save(commit=False)
        booking_request.skill = skill
        booking_request.requester = request.user
        booking_request.save()
        messages.success(request, 'Your booking request was sent.')
    else:
        messages.error(request, 'Please correct the booking form and try again.')
        context = _build_skill_detail_context(request, skill, booking_form=form)
        return render(request, 'marketplace/skill_detail.html', context, status=400)

    return redirect('marketplace:skill_detail', skill_id=skill.id)


@login_required
def update_booking_request_status(request, booking_request_id, status):
    booking_request = get_object_or_404(
        BookingRequest.objects.select_related('skill', 'requester'),
        id=booking_request_id,
        skill__owner=request.user,
    )

    if request.method != 'POST':
        return redirect('marketplace:dashboard')

    if status not in {'Approved', 'Declined'}:
        messages.error(request, 'That booking request action is not supported.')
        return redirect('marketplace:dashboard')

    booking_request.status = status
    booking_request.save(update_fields=['status'])
    messages.success(
        request,
        f'Booking request from {booking_request.requester.username} marked as {status.lower()}.',
    )
    return redirect('marketplace:dashboard')

# Create your views here.
