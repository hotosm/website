from datetime import date

import pytest
from django.test import RequestFactory
from wagtail.models import Locale, Page

from app.programs.models import IndividualProgramPage, ProgramOwnerPage
from app.projects.models import IndividualProjectPage, ProjectOwnerPage


@pytest.mark.django_db
def test_program_projects_sorted_by_start_date():
    root = Page.get_first_root_node()
    programs = root.add_child(instance=ProgramOwnerPage(title="Programs", slug="test-programs"))
    program = programs.add_child(
        instance=IndividualProgramPage(
            title="Disaster Response", slug="disaster-response", program_start_date=date(2013, 1, 1)
        )
    )
    other_program = programs.add_child(
        instance=IndividualProgramPage(
            title="Other Program", slug="other-program", program_start_date=date(2013, 1, 1)
        )
    )
    projects = root.add_child(instance=ProjectOwnerPage(title="Projects", slug="test-projects"))

    def add_project(title, start, owner=program, locale=None):
        return projects.add_child(
            instance=IndividualProjectPage(
                title=title,
                duration_start=start,
                owner_program=owner,
                locale=locale or program.locale,
            )
        )

    old = add_project("Old", date(2013, 1, 1))
    undated = add_project("Undated", None)
    new = add_project("New", date(2026, 1, 1))
    add_project("Other program project", date(2027, 1, 1), owner=other_program)
    french, _ = Locale.objects.get_or_create(language_code="fr")
    add_project("French project", date(2027, 1, 1), locale=french)

    context = program.get_context(RequestFactory().get("/programs/disaster-response/"))

    assert list(context["projects"]) == [new, old, undated]
