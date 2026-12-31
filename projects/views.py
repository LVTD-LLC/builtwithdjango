from urllib.parse import urlsplit
from uuid import uuid4

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Q
from django.templatetags.static import static
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView
from django_filters.views import FilterView
from django_q.tasks import async_task

from builtwithdjango.analytics import capture
from newsletter.forms import NewsletterSignupForm

from .filters import ProjectFilter
from .forms import AddProject, ProjectUpdateViewForm
from .models import Project, ProjectTitleAlias
from .querysets import with_like_metadata
from blog.content import posts_featuring_project

from . import django_packages
from .django_examples import CHECKED_ON, EXAMPLES, example_for, listed_example_groups
from .reading_paths import reading_path_for
from .tasks import notify_of_new_project


def listed_example_slugs():
    return set(
        Project.objects.filter(slug__in=EXAMPLES, published=True, active=True, might_be_spam=False).values_list(
            "slug", flat=True
        )
    )


class ProjectListView(FilterView):
    model = Project
    template_name = "projects/all_projects.html"
    filterset_class = ProjectFilter
    paginate_by = 30

    def get_queryset(self):
        queryset = with_like_metadata(
            Project.objects.filter(published=True, active=True, might_be_spam=False),
            getattr(self.request, "user", None),
        )

        query = self.request.GET.get("q", "").strip()[:200]
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(short_description__icontains=query))

        if self.request.GET.get("order_by"):
            ordering = self.request.GET.get("order_by")

            if ordering == "like":
                return queryset.order_by("-is_featured", "-like_count")
            else:
                return queryset.order_by("-is_featured", "-updated_date")

        return queryset.order_by("-is_featured", "-updated_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm
        context["canonical_path"] = reverse("projects")

        query_params = self.request.GET.copy()
        query_params.pop("page", None)
        if not self.request.GET:
            context["example_groups"] = listed_example_groups(listed_example_slugs())
            context["examples_checked_on"] = CHECKED_ON

        if query_params:
            context["robots"] = "noindex,follow"
        elif context.get("page_obj") and context["page_obj"].number > 1:
            context["canonical_path"] = f"{reverse('projects')}?page={context['page_obj'].number}"

        if context.get("page_obj"):
            page = context["page_obj"]
            context["pagination_range"] = list(
                page.paginator.get_elided_page_range(page.number, on_each_side=2, on_ends=2)
            )

        return context


class DjangoPackagesView(TemplateView):
    template_name = "projects/django_packages.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm
        context["package_groups"] = django_packages.PACKAGE_GROUPS
        context["most_used"] = django_packages.most_used()
        context["package_count"] = len(django_packages.PACKAGES)
        context["minimum_projects"] = django_packages.MINIMUM_PROJECTS
        context["packages_checked_on"] = django_packages.CHECKED_ON
        context["examples_checked_on"] = CHECKED_ON
        context["project_count"] = len(EXAMPLES)
        context["listed_slugs"] = listed_example_slugs()
        return context


class InactiveProjectListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    login_url = "account_login"
    model = Project
    template_name = "projects/all_inactive_projects.html"

    def get_queryset(self):
        return with_like_metadata(
            Project.objects.filter(published=True, active=False, might_be_spam=False),
            self.request.user,
        )

    def test_func(self):
        return self.request.user.is_staff


class ProjectDetailView(DetailView):
    model = Project
    template_name = "projects/project_detail.html"

    def get_queryset(self):
        queryset = with_like_metadata(super().get_queryset(), self.request.user)
        if self.request.user.is_staff:
            return queryset

        public_queryset = queryset.filter(published=True, active=True, might_be_spam=False)
        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(published=True, active=True, might_be_spam=False)
                | Q(logged_in_maker=self.request.user)
                | Q(maker__user=self.request.user)
            ).distinct()
        return public_queryset

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        capture(
            request,
            "project viewed",
            properties={
                "project_id": self.object.id,
                "project_title": self.object.title,
                "project_slug": self.object.slug,
                "project_type": self.object.type,
                "project_sponsored": self.object.sponsored,
                "project_large_company": self.object.large_company,
                "project_is_open_source": self.object.is_open_source,
                "project_is_for_sale": self.object.is_for_sale,
                "project_has_github_url": bool(self.object.github_url),
                "project_has_twitter_url": bool(self.object.twitter_url),
            },
            groups={"project": str(self.object.id)},
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm
        context["source_reading_path"] = reading_path_for(self.object)
        example = example_for(self.object)
        context["django_example"] = example
        if example:
            context["example_packages"] = django_packages.packages_for(example)
            context["dependency_files"] = django_packages.dependency_file_urls(example)
        context["examples_checked_on"] = CHECKED_ON
        context["featuring_guides"] = posts_featuring_project(self.object.slug)
        context["project_screenshot_url"] = self.request.build_absolute_uri(static("vendors/images/logo.png"))

        try:
            if self.object.homepage_screenshot:
                context["project_screenshot_url"] = self.request.build_absolute_uri(self.object.homepage_screenshot.url)
        except ValueError:
            pass

        return context


class ProjectCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    login_url = "account_login"
    model = Project
    form_class = AddProject
    template_name = "projects/submit-project.html"
    success_url = reverse_lazy("projects")
    success_message = """
        Thanks for submitting your project! I'll let you know when it is up on the site!
    """

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Registration is handled by Django Allauth via account_signup URL
        return context

    def form_valid(self, form):
        form.instance.logged_in_maker = self.request.user
        hostname = urlsplit(form.cleaned_data["url"]).hostname
        form.instance.title = f"{hostname[:75]} - {uuid4().hex[:16]}"
        response = super().form_valid(form)

        async_task(notify_of_new_project, self.object)
        capture(
            self.request,
            "project submitted",
            properties={
                "project_id": self.object.id,
                "project_title": self.object.title,
                "project_slug": self.object.slug,
                "has_github_url": bool(self.object.github_url),
                "has_twitter_url": bool(self.object.twitter_url),
                "has_technology_suggestions": bool(self.object.technology_suggestions_by_user),
            },
            groups={"project": str(self.object.id)},
        )

        return response


class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    login_url = "account_login"
    model = Project
    form_class = ProjectUpdateViewForm
    template_name = "projects/project_detail_update.html"
    success_message = "Project updated successfully!"

    def test_func(self):
        project = self.get_object()
        user_id = self.request.user.id
        return project.logged_in_maker_id == user_id or (
            project.maker_id is not None and project.maker.user_id == user_id
        )

    def get_success_url(self):
        return reverse("project", kwargs={"slug": self.object.slug})

    def form_valid(self, form):
        url_changed = "url" in form.changed_data
        screenshot_uploaded = "homepage_screenshot" in form.changed_data

        if url_changed:
            for fieldname in [
                "page_content_markdown",
                "page_title",
                "page_description",
                "page_content_html",
                "target_audience",
                "content_summary",
                "key_features",
                "pain_points",
                "usage_instructions",
                "page_links",
                "content_language",
            ]:
                setattr(form.instance, fieldname, "")
            form.instance.date_scraped = None
            form.instance.might_be_spam = False
            if not screenshot_uploaded:
                form.instance.homepage_screenshot = ""

        with transaction.atomic():
            previous_title = (
                Project.objects.select_for_update().filter(id=form.instance.id).values_list("title", flat=True).get()
            )
            response = super().form_valid(form)
            if previous_title != self.object.title:
                ProjectTitleAlias.objects.get_or_create(
                    title=previous_title,
                    defaults={"project": self.object},
                )

        capture(
            self.request,
            "project updated",
            properties={
                "project_id": self.object.id,
                "project_title": self.object.title,
                "project_slug": self.object.slug,
                "project_is_for_sale": self.object.is_for_sale,
                "has_sale_link": bool(self.object.sale_link),
                "has_github_url": bool(self.object.github_url),
                "has_twitter_url": bool(self.object.twitter_url),
                "has_description": bool(self.object.description),
            },
            groups={"project": str(self.object.id)},
        )
        return response
