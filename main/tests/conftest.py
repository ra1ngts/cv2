from datetime import date

import pytest
from filer.models import Image

from main.models import Profile, Skill, SkillCategory, Experience, Project, ProjectImage
from main.tests.utils import make_fake_get_thumb


@pytest.fixture
def fake_image(db):
    return Image.objects.create(original_filename='test.jpg', file='test.jpg')


@pytest.fixture
def thumb_params(monkeypatch):
    params = {}
    monkeypatch.setattr('main.models.get_thumb', make_fake_get_thumb(params))
    return params


@pytest.fixture
def profile(db):
    return Profile.objects.create(
        name='TestFirstName',
        lastname='TestLastName',
        occupation='TestOccupation',
        description='Test Description',
        phone='+1234567890',
        email='test@test.com',
    )


@pytest.fixture
def published_category(db):
    return SkillCategory.objects.create(name='Category 1', is_published=True)


@pytest.fixture
def another_published_category(db):
    return SkillCategory.objects.create(name='Category 2', is_published=True)


@pytest.fixture
def unpublished_category(db):
    return SkillCategory.objects.create(name='Unpublished Category', is_published=False)


@pytest.fixture
def certificate_category(db):
    return SkillCategory.objects.create(name='Certificate', is_published=True)


@pytest.fixture
def skill_factory(published_category):
    def create_skill(**kwargs):
        defaults = {
            'name': 'Skill 1',
            'category': published_category,
            'is_published': True,
        }
        defaults.update(kwargs)
        return Skill.objects.create(**defaults)

    return create_skill


@pytest.fixture
def experience_factory(db):
    def create_experience(skills=None, **kwargs):
        defaults = {
            'company': 'Test Company',
            'company_url': 'https://example.com',
            'position': 'Test Position',
            'start_date': date(2024, 1, 1),
            'end_date': date(2024, 12, 31),
            'is_current': False,
            'achievements': 'Test achievements',
            'is_published': True,
        }
        defaults.update(kwargs)
        experience = Experience.objects.create(**defaults)
        if skills is not None:
            experience.skills.set(skills)
        return experience

    return create_experience


@pytest.fixture
def project_factory(db):
    def create_project(technologies=None, **kwargs):
        defaults = {
            'title': 'Project 1',
            'description': 'Project description',
            'github_url': 'https://github.com',
            'live_demo_url': 'https://example.com',
            'is_published': True,
        }
        defaults.update(kwargs)
        project = Project.objects.create(**defaults)
        if technologies is not None:
            project.technologies.set(technologies)
        return project

    return create_project


@pytest.fixture
def project_image_factory(db, fake_image):
    def create_project_image(project, **kwargs):
        defaults = {
            'project': project,
            'image': fake_image,
            'is_published': True,
        }
        defaults.update(kwargs)
        return ProjectImage.objects.create(**defaults)

    return create_project_image
