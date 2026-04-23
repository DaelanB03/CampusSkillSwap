from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Skill(models.Model):
    # These choices keep the form simple and prevent random values.
    CATEGORY_CHOICES = [
        ('Tutoring', 'Tutoring'),
        ('Tech', 'Tech'),
        ('Design', 'Design'),
        ('Writing', 'Writing'),
        ('Music', 'Music'),
        ('Fitness', 'Fitness'),
        ('Other', 'Other'),
    ]

    CONTACT_CHOICES = [
        ('Email', 'Email'),
        ('Phone', 'Phone'),
        ('Platform Message', 'Platform Message'),
    ]

    AVAILABILITY_CHOICES = [
        ('Open', 'Open'),
        ('Busy', 'Busy'),
        ('Closed', 'Closed'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    is_free = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    contact_preference = models.CharField(max_length=30, choices=CONTACT_CHOICES)
    availability_status = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='Open',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        # A post should either be free or have a price.
        if self.is_free:
            self.price = None
        elif self.price is None:
            raise ValidationError('Add a price or mark the skill as free.')

    def __str__(self):
        return self.title


class Review(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['skill', 'reviewer'],
                name='unique_skill_review',
            )
        ]

    def clean(self):
        # We keep ratings on a simple 1 to 5 scale.
        if self.rating < 1 or self.rating > 5:
            raise ValidationError('Rating must be between 1 and 5.')

    def __str__(self):
        return f'{self.skill.title} review by {self.reviewer.username}'


class BookingRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Declined', 'Declined'),
    ]

    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='booking_requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='booking_requests')
    message = models.TextField()
    preferred_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.requester.username} requested {self.skill.title}'

# Create your models here.
