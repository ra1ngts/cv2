import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from main.models import Profile, SkillCategory, Skill
from main.validators import phone_validator


# Profile tests
def test_profile_title_with_occupation():
    profile = Profile(
        name='TestName',
        lastname='TestLastName',
        occupation='TestOccupation',
    )

    assert profile.title == 'TestName TestLastName - TestOccupation'


def test_profile_title_without_occupation():
    profile = Profile(
        name='TestName',
        lastname='TestLastName',
    )

    assert profile.title == 'TestName TestLastName'


@pytest.mark.django_db
def test_profile_exists():
    Profile.objects.create(name='TestName')
    obj_exists = Profile.get_profile_data()

    assert obj_exists.name == 'TestName'


@pytest.mark.django_db
def test_profile_create():
    assert Profile.objects.count() == 0

    obj_exists = Profile.get_profile_data()

    assert obj_exists.name == 'Мой профиль'
    assert Profile.objects.count() == 1


@pytest.mark.django_db
def test_profile_count():
    Profile.objects.create(name='TestName')
    count = Profile.objects.count()

    assert count == 1


@pytest.mark.django_db
def test_profile_clean_not_valid():
    Profile.objects.create(name='TestName')
    profile = Profile(name='TestName')

    with pytest.raises(ValidationError):
        profile.full_clean()


@pytest.mark.django_db
def test_profile_clean_valid():
    profile = Profile(name='TestName')

    profile.full_clean()


@pytest.mark.django_db
def test_profile_email_unique():
    Profile.objects.create(name='TestName1', email='test@example.com')
    profile_2 = Profile(name='TestName2', email='test@example.com')

    with transaction.atomic():
        with pytest.raises(IntegrityError):
            profile_2.save()


@pytest.mark.parametrize('value', [
    '+49123456789',
    '123456789',
    '+49 (123) 456-789',
])
def test_profile_phone_valid(value):
    phone_validator(value)


@pytest.mark.parametrize('value', [
    '12345',
    'abcdefghi',
    '+491234567890123456789'
])
def test_profile_phone_invalid(value):
    with pytest.raises(ValidationError):
        phone_validator(value)


@pytest.mark.django_db
def test_profile_to_dict():
    profile = Profile.objects.create(
        name='TestName',
        lastname='TestLastName',
        occupation='TestOccupation',
        description='TestDescription',
        phone='+49123456789',
        email='test@example.com',
    )

    data = profile.to_dict()

    assert isinstance(data, dict)
    assert data['name'] == 'TestName'
    assert data['lastname'] == 'TestLastName'
    assert data['email'] == 'test@example.com'
    assert 'id' in data
    assert 'image' in data
    assert 'whatsapp' in data
    assert 'telegram' in data
    assert 'linkedin' in data
    assert 'github' in data
    assert 'cv' in data


@pytest.mark.django_db
def test_profile_to_dict_without_image():
    profile = Profile.objects.create(
        name='TestName',
        lastname='TestLastName',
        occupation='TestOccupation',
        description='TestDescription',
        phone='+49123456789',
        email='test@example.com',
    )

    data = profile.to_dict()

    assert isinstance(data, dict)
    assert data['image'] is None


# Skill tests
@pytest.mark.django_db
def test_skill_published_manager():
    programming = SkillCategory.objects.create(name='Programming', is_published=True)
    design = SkillCategory.objects.create(name='Design', is_published=False)

    Skill.objects.create(name='Python', category=programming, is_published=True)
    Skill.objects.create(name='JavaScript', category=programming, is_published=False)
    Skill.objects.create(name='Photoshop', category=design, is_published=True)

    assert Skill.objects.count() == 3
    assert Skill.published.count() == 1
    assert Skill.published.first().name == 'Python'


@pytest.mark.django_db
def test_skill_objects_manager():
    programming = SkillCategory.objects.create(name='Programming', is_published=True)
    design = SkillCategory.objects.create(name='Design', is_published=True)
    painting = SkillCategory.objects.create(name='Drawing', is_published=False)

    Skill.objects.create(name='Python', category=programming, is_published=True)
    Skill.objects.create(name='Photoshop', category=design, is_published=False)
    Skill.objects.create(name='Art', category=painting, is_published=False)

    names = set(Skill.objects.values_list('name', flat=True))

    assert Skill.objects.count() == 3
    assert names == {'Python', 'Photoshop', 'Art'}


@pytest.mark.django_db
def test_skill_str():
    programming = SkillCategory.objects.create(name='Programming')

    skill = Skill.objects.create(name='Python', category=programming, is_published=True)

    assert str(skill) == 'Programming: Python'


@pytest.mark.django_db
def test_skill_without_name():
    programming = SkillCategory.objects.create(name='Programming')

    skill = Skill.objects.create(name=None, category=programming, is_published=True)

    assert str(skill) == f"Programming: Навык #{skill.id}"


@pytest.mark.django_db
def test_skill_without_category_name():
    programming = SkillCategory.objects.create(name=None)

    skill = Skill.objects.create(name='Python', category=programming, is_published=True)

    assert str(skill) == "Без категории: Python"
