from datetime import timedelta

from autoslug import AutoSlugField
from cloudinary.models import CloudinaryField
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

JOB_LISTING_ACTIVE_DAYS = 60


class Job(models.Model):
    class EmploymentType(models.TextChoices):
        FULL_TIME = "FULL_TIME", "Full-time"
        PART_TIME = "PART_TIME", "Part-time"
        CONTRACTOR = "CONTRACTOR", "Contractor"
        TEMPORARY = "TEMPORARY", "Temporary"
        INTERN = "INTERN", "Internship"

    created_datetime = models.DateTimeField()
    updated_datetime = models.DateTimeField()
    submitted_datetime = models.DateTimeField(blank=True, null=True)

    source = models.CharField(max_length=100, blank=True)
    external_id = models.CharField(max_length=100, blank=True)

    title = models.CharField(max_length=100)
    slug = AutoSlugField(populate_from="title", always_update=True, default="django-developer")
    listing_url = models.URLField()
    description = models.TextField(blank=True, null=True)
    email = models.EmailField(blank=True)
    min_yearly_salary = models.IntegerField(blank=True, null=True)
    max_yearly_salary = models.IntegerField(blank=True, null=True)

    remote = models.BooleanField(default=False)
    time_zone = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=500, blank=True)

    # Google's job search needs a country, which the free-text location can't give it.
    employment_type = models.CharField(max_length=20, choices=EmploymentType.choices, blank=True)
    office_city = models.CharField(max_length=100, blank=True)
    office_region = models.CharField(max_length=100, blank=True)
    office_country = models.CharField(
        max_length=100,
        blank=True,
        help_text="Country of the office people work from, for example United States. "
        "Without an office country or an applicant country the job can't appear in Google's job search.",
    )
    applicant_country = models.CharField(
        max_length=100,
        blank=True,
        help_text="Remote jobs only: the country the employer says applicants must live in.",
    )

    company = models.ForeignKey(
        "Company",
        on_delete=models.CASCADE,
        related_name="jobs",
        blank=True,
        null=True,
    )

    # User Submitted
    company_name = models.CharField(max_length=100, blank=True)
    company_logo = CloudinaryField(
        "Image",
        overwrite=True,
        resource_type="image",
        folder=f"user-profile-image-{settings.ENVIRONMENT}",
        blank=True,
        null=True,
    )

    approved = models.BooleanField(default=False)
    paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_datetime"]

    def __str__(self):
        return f"{self.company_name} - {self.title} - {self.approved}"

    def get_absolute_url(self):
        return reverse("job_details", kwargs={"pk": self.id, "slug": self.slug})

    @classmethod
    def current_cutoff(cls):
        return timezone.now() - timedelta(days=JOB_LISTING_ACTIVE_DAYS)

    @property
    def expires_at(self):
        return self.created_datetime + timedelta(days=JOB_LISTING_ACTIVE_DAYS)

    @property
    def is_active_listing(self):
        return self.approved and self.created_datetime >= self.current_cutoff()

    def save(self, *args, **kwargs):
        """On save, update timestamps"""

        if not self.id and not self.created_datetime:
            self.created_datetime = timezone.now()

        if not self.updated_datetime:
            self.updated_datetime = timezone.now()

        return super(Job, self).save(*args, **kwargs)


class Company(models.Model):
    created_datetime = models.DateTimeField(auto_now_add=True)
    updated_datetime = models.DateTimeField(auto_now=True)

    name = models.CharField(max_length=100, unique=True)
    url = models.URLField(unique=True)
    slug = models.SlugField(null=True)
    logo = models.ImageField(upload_to="company_logo/")
    email = models.EmailField(blank=True)

    project = models.OneToOneField("projects.Project", on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name}"
