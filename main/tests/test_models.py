from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Prefetch

from main.models import (
    Profile,
    SkillCategory,
    Skill,
    Experience,
    Project,
    ProjectImage
)
from main.validators import phone_validator


# Profile tests
def test_profile_str(profile):
    assert str(profile) == 'TestFirstName'


def test_profile_str_unsaved():
    profile = Profile()
    assert str(profile) == 'Профиль #None'


def test_profile_title_with_occupation(profile):
    assert profile.title == 'TestFirstName TestLastName - TestOccupation'


def test_profile_title_without_occupation():
    profile = Profile(name='TestFirstName', lastname='TestLastName')
    assert profile.title == 'TestFirstName TestLastName'


def test_profile_get_data_returns_existing(profile):
    result = Profile.get_profile_data()

    assert result == profile
    assert Profile.objects.count() == 1


@pytest.mark.django_db
def test_profile_get_data_creates_default():
    assert Profile.objects.count() == 0

    result = Profile.get_profile_data()

    assert result.name == 'Мой профиль'
    assert Profile.objects.count() == 1


def test_profile_clean_duplicate_raises(profile):
    duplicate = Profile(name='AnotherName')

    with pytest.raises(ValidationError):
        duplicate.full_clean()


def test_profile_clean_update_valid(profile):
    profile.name = 'UpdatedName'
    profile.full_clean()


@pytest.mark.django_db
def test_profile_clean_new_valid():
    profile = Profile(name='TestFirstName')
    profile.full_clean()


def test_profile_email_unique(profile):
    duplicate_email_profile = Profile(name='AnotherName', email='test@test.com')

    with transaction.atomic():
        with pytest.raises(IntegrityError):
            duplicate_email_profile.save()


@pytest.mark.parametrize('value', [
    '+1234567890',
    '123456789',
    '+49 (123) 456-789',
])
def test_profile_phone_valid(value):
    phone_validator(value)


@pytest.mark.parametrize('value', [
    '12345',
    'abcdefghi',
    '+491234567890123456789',
])
def test_profile_phone_invalid(value):
    with pytest.raises(ValidationError):
        phone_validator(value)


def test_profile_to_dict(profile):
    assert profile.to_dict() == {
        'id': profile.id,
        'name': 'TestFirstName',
        'lastname': 'TestLastName',
        'image': None,
        'occupation': 'TestOccupation',
        'description': 'Test Description',
        'phone': '+1234567890',
        'email': 'test@test.com',
        'whatsapp': None,
        'telegram': None,
        'linkedin': None,
        'github': None,
        'cv': None,
    }


def test_profile_to_dict_with_image(profile, fake_image, thumb_params):
    profile.image = fake_image
    profile.save()

    data = profile.to_dict()

    assert data['image'] == 'fake_thumbnail'
    assert thumb_params['args'] == (fake_image,)
    assert thumb_params['kwargs'] == {'size': (300, 300), 'crop': True}


# Skill tests
def test_skill_published_manager(
        skill_factory,
        published_category,
        another_published_category,
        unpublished_category,
):
    published_skill = skill_factory(name='Skill 1', category=published_category, is_published=True)
    skill_factory(name='Skill 2', category=unpublished_category, is_published=True)
    skill_factory(name='Skill 3', category=unpublished_category, is_published=False)
    skill_factory(name='Skill 4', category=another_published_category, is_published=False)

    assert Skill.objects.count() == 4
    assert list(Skill.published.all()) == [published_skill]


def test_skill_objects_manager(
        skill_factory,
        published_category,
        another_published_category,
        unpublished_category,
):
    skill_factory(name='Skill 1', category=published_category, is_published=True)
    skill_factory(name='Skill 2', category=another_published_category, is_published=False)
    skill_factory(name='Skill 3', category=unpublished_category, is_published=False)

    names = set(Skill.objects.values_list('name', flat=True))

    assert Skill.objects.count() == 3
    assert names == {'Skill 1', 'Skill 2', 'Skill 3'}


def test_skill_ordering(skill_factory):
    skill_second = skill_factory(name='Skill 2', order_by=2.0)
    skill_first = skill_factory(name='Skill 1', order_by=1.0)
    skill_middle = skill_factory(name='Skill 1.5', order_by=1.5)

    assert list(Skill.objects.all()) == [skill_first, skill_middle, skill_second]


def test_skill_str(skill_factory):
    skill = skill_factory(name='Skill 1')

    assert str(skill) == 'Category 1: Skill 1'


def test_skill_str_without_name(skill_factory):
    skill = skill_factory(name=None)

    assert str(skill) == f'Category 1: Навык #{skill.id}'


@pytest.mark.django_db
def test_skill_str_without_category_name(skill_factory):
    nameless_category = SkillCategory.objects.create(name=None)
    skill = skill_factory(name='Skill 1', category=nameless_category)

    assert str(skill) == 'Без категории: Skill 1'


def test_skill_to_dict_without_image(skill_factory):
    skill = skill_factory(name='Skill 1', image=None, skill_url=None)

    assert skill.to_dict() == {
        'id': skill.id,
        'category': {'name': 'Category 1'},
        'name': 'Skill 1',
        'image': None,
        'skill_url': None,
    }


def test_skill_to_dict_with_image(skill_factory, fake_image, thumb_params):
    skill = skill_factory(name='Skill 1', image=fake_image)

    data = skill.to_dict()

    assert data['image'] == 'fake_thumbnail'
    assert thumb_params['args'] == (fake_image,)
    assert thumb_params['kwargs'] == {'size': (150, 150), 'crop': True}


def test_skill_to_dict_certificate_image(
        skill_factory,
        certificate_category,
        fake_image,
        thumb_params,
):
    cert = skill_factory(name='Cert 1', category=certificate_category, image=fake_image)

    data = cert.to_dict()

    assert data['image'] == 'fake_thumbnail'
    assert thumb_params['args'] == (fake_image,)
    assert thumb_params['kwargs'] == {'size': (1100, 0), 'crop': False}


# SkillCategory tests
def test_skill_category_str(published_category):
    assert str(published_category) == 'Category 1'


@pytest.mark.django_db
def test_skill_category_str_without_name():
    category = SkillCategory.objects.create(name=None)

    assert str(category) == f'Категория #{category.id}'


@pytest.mark.django_db
def test_skill_category_ordering():
    cat_second = SkillCategory.objects.create(name='Category 2', order_by=2.0)
    cat_first = SkillCategory.objects.create(name='Category 1', order_by=1.0)
    cat_middle = SkillCategory.objects.create(name='Category 1.5', order_by=1.5)

    assert list(SkillCategory.objects.all()) == [cat_first, cat_middle, cat_second]


def test_skill_category_to_dict_empty(published_category):
    assert published_category.to_dict() == {
        'id': published_category.id,
        'name': 'Category 1',
        'skills': [],
    }


def test_skill_category_to_dict_with_skills(published_category, skill_factory):
    skill_1 = skill_factory(name='Skill 1', category=published_category, is_published=True)
    skill_2 = skill_factory(name='Skill 2', category=published_category, is_published=True)

    assert published_category.to_dict() == {
        'id': published_category.id,
        'name': 'Category 1',
        'skills': [skill_1.to_dict(), skill_2.to_dict()],
    }


def test_skill_category_to_dict_filters_unpublished(published_category, skill_factory):
    skill_factory(name='Skill 1', category=published_category, is_published=True)
    skill_factory(name='Skill 2', category=published_category, is_published=False)
    skill_factory(name='Skill 3', category=published_category, is_published=False)

    data = published_category.to_dict()
    names = [item['name'] for item in data['skills']]

    assert names == ['Skill 1']


def test_skill_category_to_dict_uses_prefetched_published_skills(
        published_category,
        skill_factory,
):
    skill_factory(name='Skill 1', category=published_category, is_published=True)
    skill_factory(name='Skill 2', category=published_category, is_published=False)

    category = SkillCategory.objects.prefetch_related(
        Prefetch(
            'skills',
            queryset=Skill.published.all(),
            to_attr='published_skills',
        )
    ).get(pk=published_category.pk)

    data = category.to_dict()
    names = [item['name'] for item in data['skills']]

    assert names == ['Skill 1']


# Experience tests
def test_experience_published_manager(experience_factory):
    published_exp = experience_factory(company='Company 1', is_published=True)
    experience_factory(company='Company 2', is_published=False)

    assert Experience.objects.count() == 2
    assert list(Experience.published.all()) == [published_exp]


def test_experience_ordering(experience_factory):
    exp_old = experience_factory(company='Old Company', start_date=date(2022, 1, 1))
    exp_new = experience_factory(company='New Company', start_date=date(2024, 1, 1))
    exp_mid = experience_factory(company='Mid Company', start_date=date(2023, 1, 1))

    assert list(Experience.objects.all()) == [exp_new, exp_mid, exp_old]


def test_experience_str(experience_factory):
    exp = experience_factory(company='Test Company', position='Test Position')

    assert str(exp) == 'Test Company: Test Position'


def test_experience_str_without_company_and_position(experience_factory):
    exp = experience_factory(company=None, position=None)

    assert str(exp) == f'Без компании: Опыт #{exp.id}'


def test_experience_clean_valid(experience_factory):
    exp = experience_factory(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 1),
        is_current=False,
    )
    exp.full_clean()


def test_experience_clean_current_without_end_date_valid(experience_factory):
    exp = experience_factory(
        start_date=date(2024, 1, 1),
        end_date=None,
        is_current=True,
    )
    exp.full_clean()


def test_experience_clean_end_date_before_start_date_raises(experience_factory):
    exp = experience_factory(
        start_date=date(2024, 6, 1),
        end_date=date(2024, 1, 1),
    )

    with pytest.raises(ValidationError) as exc_info:
        exp.full_clean()

    assert 'end_date' in exc_info.value.message_dict


def test_experience_clean_is_current_with_end_date_raises(experience_factory):
    exp = experience_factory(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 1),
        is_current=True,
    )

    with pytest.raises(ValidationError) as exc_info:
        exp.full_clean()

    assert 'end_date' in exc_info.value.message_dict


def test_experience_to_dict(experience_factory, skill_factory):
    skill = skill_factory(name='Skill 1')
    exp = experience_factory(skills=[skill])

    assert exp.to_dict() == {
        'id': exp.id,
        'skills': [skill.to_dict()],
        'company': 'Test Company',
        'company_url': 'https://example.com',
        'position': 'Test Position',
        'start_date': '2024-01-01',
        'end_date': '2024-12-31',
        'is_current': False,
        'achievements': 'Test achievements',
    }


def test_experience_to_dict_without_end_date(experience_factory):
    exp = experience_factory(end_date=None, is_current=True)

    data = exp.to_dict()

    assert data['end_date'] is None
    assert data['is_current'] is True
    assert data['skills'] == []


def test_experience_to_dict_filters_unpublished_skills(
        experience_factory,
        skill_factory,
        published_category,
        unpublished_category,
):
    visible_skill = skill_factory(name='Skill 1', category=published_category, is_published=True)
    hidden_skill = skill_factory(name='Skill 2', category=published_category, is_published=False)
    hidden_cat_skill = skill_factory(name='Skill 3', category=unpublished_category, is_published=True)

    exp = experience_factory(skills=[visible_skill, hidden_skill, hidden_cat_skill])

    data = exp.to_dict()
    names = [item['name'] for item in data['skills']]

    assert names == ['Skill 1']


def test_experience_to_dict_uses_prefetched_published_skills(
        experience_factory,
        skill_factory,
        published_category,
        unpublished_category,
):
    visible_skill = skill_factory(name='Skill 1', category=published_category, is_published=True)
    hidden_skill = skill_factory(name='Skill 2', category=published_category, is_published=False)
    hidden_cat_skill = skill_factory(name='Skill 3', category=unpublished_category, is_published=True)

    created_exp = experience_factory(skills=[visible_skill, hidden_skill, hidden_cat_skill])

    exp = Experience.objects.prefetch_related(
        Prefetch(
            'skills',
            queryset=Skill.published.all(),
            to_attr='published_skills',
        )
    ).get(pk=created_exp.pk)

    data = exp.to_dict()
    names = [item['name'] for item in data['skills']]

    assert names == ['Skill 1']


# Project tests
def test_project_published_manager(project_factory):
    published_project = project_factory(title='Project 1', is_published=True)
    project_factory(title='Project 2', is_published=False)

    assert Project.objects.count() == 2
    assert list(Project.published.all()) == [published_project]


def test_project_ordering(project_factory):
    proj_second = project_factory(title='Project 2', order_by=2.0)
    proj_first = project_factory(title='Project 1', order_by=1.0)
    proj_mid = project_factory(title='Project 1.5', order_by=1.5)

    assert list(Project.objects.all()) == [proj_first, proj_mid, proj_second]


def test_project_str(project_factory):
    project = project_factory(title='Project 1')

    assert str(project) == 'Project 1'


def test_project_str_without_title(project_factory):
    project = project_factory(title=None)

    assert str(project) == f'Project {project.id}'


def test_project_to_dict_empty_relations(project_factory):
    project = project_factory()

    assert project.to_dict() == {
        'id': project.id,
        'title': 'Project 1',
        'description': 'Project description',
        'images': [],
        'technologies': [],
        'github_url': 'https://github.com',
        'live_demo_url': 'https://example.com',
    }


def test_project_to_dict_with_images_and_technologies(
        project_factory,
        project_image_factory,
        skill_factory,
        fake_image,
        thumb_params,
):
    tech_with_img = skill_factory(name='Skill 1', image=fake_image)
    tech_without_img = skill_factory(name='Skill 2', image=None)
    project = project_factory(technologies=[tech_with_img, tech_without_img])
    project_image_factory(project=project, image=fake_image)

    data = project.to_dict()

    assert data['images'] == ['fake_thumbnail']
    assert thumb_params['args'] == (fake_image,)
    assert thumb_params['kwargs'] == {'size': (1600, 0)}
    assert data['technologies'] == [
        {
            'category': {'name': 'Category 1'},
            'name': 'Skill 1',
            'image': fake_image.url,
        },
        {
            'category': {'name': 'Category 1'},
            'name': 'Skill 2',
            'image': None,
        },
    ]


def test_project_to_dict_filters_unpublished(
        project_factory,
        project_image_factory,
        skill_factory,
        published_category,
        unpublished_category,
        fake_image,
        thumb_params,
):
    visible_tech = skill_factory(name='Skill 1', category=published_category, is_published=True)
    hidden_tech = skill_factory(name='Skill 2', category=published_category, is_published=False)
    hidden_cat_tech = skill_factory(name='Skill 3', category=unpublished_category, is_published=True)

    project = project_factory(technologies=[visible_tech, hidden_tech, hidden_cat_tech])
    project_image_factory(project=project, image=fake_image, is_published=True)
    project_image_factory(project=project, image=fake_image, is_published=False)
    project_image_factory(project=project, image=None, is_published=True)

    data = project.to_dict()

    assert data['images'] == ['fake_thumbnail']
    assert [item['name'] for item in data['technologies']] == ['Skill 1']


def test_project_to_dict_uses_prefetched_relations(
        project_factory,
        project_image_factory,
        skill_factory,
        published_category,
        unpublished_category,
        fake_image,
        thumb_params,
):
    visible_tech = skill_factory(name='Skill 1', category=published_category, is_published=True)
    hidden_tech = skill_factory(name='Skill 2', category=published_category, is_published=False)
    hidden_cat_tech = skill_factory(name='Skill 3', category=unpublished_category, is_published=True)

    created_project = project_factory(technologies=[visible_tech, hidden_tech, hidden_cat_tech])
    project_image_factory(project=created_project, image=fake_image, is_published=True)
    project_image_factory(project=created_project, image=fake_image, is_published=False)

    project = Project.objects.prefetch_related(
        Prefetch(
            'images',
            queryset=ProjectImage.published.all(),
            to_attr='published_images',
        ),
        Prefetch(
            'technologies',
            queryset=Skill.published.all(),
            to_attr='published_techs',
        ),
    ).get(pk=created_project.pk)

    data = project.to_dict()

    assert data['images'] == ['fake_thumbnail']
    assert [item['name'] for item in data['technologies']] == ['Skill 1']


# ProjectImage tests
def test_project_image_published_manager(project_factory, project_image_factory):
    project = project_factory()
    published_img = project_image_factory(project=project, is_published=True)
    project_image_factory(project=project, is_published=False)

    assert ProjectImage.objects.count() == 2
    assert list(ProjectImage.published.all()) == [published_img]


def test_project_image_ordering(project_factory, project_image_factory):
    project = project_factory()
    img_1 = project_image_factory(project=project)
    img_2 = project_image_factory(project=project)

    assert list(ProjectImage.objects.all()) == [img_1, img_2]


def test_project_image_str(project_factory, project_image_factory):
    project = project_factory(title='Project 1')
    project_image = project_image_factory(project=project)

    assert str(project_image) == f'Фото #{project_image.id} для Project 1'


def test_project_image_str_unsaved():
    project_image = ProjectImage()

    assert str(project_image) == 'Фото #новое для проекта'
