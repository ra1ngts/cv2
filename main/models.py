from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from filer.fields.image import FilerImageField

from main.utils import get_thumb
from main.validators import phone_validator


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_published=True)


class SkillPublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            is_published=True,
            category__is_published=True
        )


class Basic(models.Model):
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Создано')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Обновлено')
    )

    class Meta:
        abstract = True


class BaseModelPublished(models.Model):
    is_published = models.BooleanField(
        default=True,
        verbose_name=_('Опубликовано')
    )

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        abstract = True
        default_manager_name = 'objects'


class BaseModelOrderby(models.Model):
    order_by = models.FloatField(
        default=1.0,
        help_text=_(
            'Используйте дробные числа (например, 1.2), чтобы вставить запись между целыми числами без переименования остальных'
        ),
        verbose_name=_('Порядок')
    )

    class Meta:
        abstract = True


class Profile(Basic):
    name = models.CharField(
        max_length=30,
        help_text=_('Введите имя'),
        verbose_name=_('Имя')
    )
    lastname = models.CharField(
        null=True,
        blank=True,
        max_length=50,
        help_text=_('Введите фамилию'),
        verbose_name=_('Фамилия')
    )
    image = FilerImageField(
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        help_text=_('Загрузите изображение'),
        verbose_name=_('Изображение')
    )
    occupation = models.CharField(
        null=True,
        blank=True,
        max_length=255,
        help_text=_('Введите название профессии'),
        verbose_name=_('Профессия')
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text=_('Введите информацию о себе'),
        verbose_name=_('Описание')
    )
    phone = models.CharField(
        null=True,
        blank=True,
        max_length=20,
        validators=[phone_validator],
        help_text=_('Введите номер телефона'),
        verbose_name=_('Номер телефона')
    )
    email = models.EmailField(
        null=True,
        blank=True,
        unique=True,
        max_length=254,
        help_text=_('Введите адрес вашей электронной почты'),
        verbose_name=_('Электронная почта')
    )
    whatsapp = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на профиль WhatsApp'),
        verbose_name=_('WhatsApp')
    )
    telegram = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на профиль Telegram'),
        verbose_name=_('Telegram')
    )
    linkedin = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на профиль LinkedIn'),
        verbose_name=_('LinkedIn')
    )
    github = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на профиль GitHub'),
        verbose_name=_('GitHub')
    )
    cv = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на резюме'),
        verbose_name=_('Ссылка на резюме')
    )

    def __str__(self):
        return self.name or f'Профиль #{self.id}'

    @property
    def title(self):
        full_name = f'{self.name or ""} {self.lastname or ""}'.strip()
        return f'{full_name} - {self.occupation}' if self.occupation else full_name

    @classmethod
    def get_profile_data(cls):
        profile = cls.objects.first()
        if profile:
            return profile
        return cls.objects.create(name='Мой профиль')

    def clean(self):
        super().clean()
        if not self.pk and Profile.objects.exists():
            raise ValidationError(_('Профиль уже существует. Отредактируйте текущую запись.'))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'lastname': self.lastname,
            'image': get_thumb(self.image, size=(300, 300), crop=True) if self.image else None,
            'occupation': self.occupation,
            'description': self.description,
            'phone': self.phone,
            'email': self.email,
            'whatsapp': self.whatsapp,
            'telegram': self.telegram,
            'linkedin': self.linkedin,
            'github': self.github,
            'cv': self.cv
        }

    class Meta:
        verbose_name = _('Личная информация')
        verbose_name_plural = _('Личная информация')


class SkillCategory(Basic, BaseModelPublished, BaseModelOrderby):
    name = models.CharField(
        null=True,
        blank=True,
        unique=True,
        max_length=255,
        help_text=_('Введите категорию навыка'),
        verbose_name=_('Категория навыка')
    )

    def __str__(self):
        return self.name or f'Категория #{self.id}'

    def to_dict(self):
        skills = (
            self.published_skills
            if hasattr(self, 'published_skills')
            else self.skills.filter(is_published=True)
        )

        return {
            'id': self.id,
            'name': self.name,
            'skills': [item.to_dict() for item in skills]
        }

    class Meta:
        ordering = ['order_by']
        verbose_name = _('Категория навыков')
        verbose_name_plural = _('Категория навыков')


class Skill(Basic, BaseModelPublished, BaseModelOrderby):
    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name='skills',
        help_text=_('Выберите категорию навыка'),
        verbose_name=_('Категория навыка')
    )
    name = models.CharField(
        null=True,
        blank=True,
        unique=True,
        max_length=120,
        help_text=_('Введите название навыка'),
        verbose_name=_('Название навыка')
    )
    image = FilerImageField(
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        help_text=_('Загрузите иконку навыка'),
        verbose_name=_('Иконка навыка')
    )
    skill_url = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на сертификат'),
        verbose_name=_('Ссылка на сертификат')
    )

    published = SkillPublishedManager()

    def __str__(self):
        category_name = self.category.name if self.category_id else ''
        return f'{category_name or "Без категории"}: {self.name or f"Навык #{self.id}"}'

    def to_dict(self):
        is_cert = self.category.name == 'Certificate' if self.category_id else False

        return {
            'id': self.id,
            'category': {'name': self.category.name if self.category_id else None},
            'name': self.name,
            'image': get_thumb(
                self.image,
                size=(1100, 0) if is_cert else (150, 150),
                crop=not is_cert
            ) if self.image else None,
            'skill_url': self.skill_url
        }

    class Meta:
        ordering = ['order_by']
        verbose_name = _('Навык')
        verbose_name_plural = _('Навыки')


class Experience(Basic, BaseModelPublished, BaseModelOrderby):
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        limit_choices_to=~models.Q(category__name='Certificate'),
        related_name='experiences',
        verbose_name=_('Использованные навыки'),
        help_text=_('Выберите конкретные навыки, которые вы применяли')
    )
    company = models.CharField(
        null=True,
        blank=True,
        max_length=100,
        help_text=_('Введите название компании'),
        verbose_name=_('Название компании')
    )
    company_url = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на сайт компании'),
        verbose_name=_('Ссылка на сайт компании')
    )
    position = models.CharField(
        null=True,
        blank=True,
        max_length=255,
        help_text=_('Введите название своей позиции'),
        verbose_name=_('Название позиции')
    )
    start_date = models.DateField(verbose_name=_('Дата начала работы в компании'))
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('Дата окончания работы в компании')
    )
    is_current = models.BooleanField(
        default=False,
        help_text=_('Работаете ли в компании в настоящее время?'),
        verbose_name=_('Работа в настоящее время')
    )
    achievements = models.TextField(
        null=True,
        blank=True,
        help_text=_('Введите свои достижения в компании'),
        verbose_name=_('Достижения в компании')
    )

    def __str__(self):
        return f'{self.company or "Без компании"}: {self.position or f"Опыт #{self.id}"}'

    def to_dict(self):
        skills = (
            self.published_skills
            if hasattr(self, 'published_skills')
            else self.skills.filter(is_published=True, category__is_published=True)
        )

        return {
            'id': self.id,
            'skills': [item.to_dict() for item in skills],
            'company': self.company,
            'company_url': self.company_url,
            'position': self.position,
            'start_date': self.start_date.strftime('%Y-%m-%d') if self.start_date else None,
            'end_date': self.end_date.strftime('%Y-%m-%d') if self.end_date else None,
            'is_current': self.is_current,
            'achievements': self.achievements,
        }

    def clean(self):
        super().clean()
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValidationError({
                'end_date': _('Дата окончания не может быть раньше даты начала работы.')
            })
        if self.is_current and self.end_date:
            raise ValidationError({
                'end_date': _('Уберите дату окончания, если вы всё ещё работаете в этой компании.')
            })

    class Meta:
        ordering = ['-start_date']
        verbose_name = _('Опыт')
        verbose_name_plural = _('Опыт')


class Project(Basic, BaseModelPublished, BaseModelOrderby):
    title = models.CharField(
        null=True,
        blank=True,
        max_length=255,
        help_text=_('Введите название проекта'),
        verbose_name=_('Название проекта')
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text=_('Введите описание проекта'),
        verbose_name=_('Описание')
    )
    technologies = models.ManyToManyField(
        Skill,
        limit_choices_to=~models.Q(category__name='Certificate'),
        related_name='projects',
        help_text=_('Выбор навыка или технологии'),
        verbose_name=_('Навык или технология')
    )
    github_url = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на GitHub'),
        verbose_name=_('GitHub')
    )
    live_demo_url = models.URLField(
        null=True,
        blank=True,
        max_length=500,
        help_text=_('Введите ссылку на Live Demo'),
        verbose_name=_('Ссылка на Live Demo')
    )

    def __str__(self):
        return self.title or f'Project {self.id}'

    def to_dict(self):
        images = (
            self.published_images
            if hasattr(self, 'published_images')
            else self.images.filter(is_published=True)
        )
        techs = (
            self.published_techs
            if hasattr(self, 'published_techs')
            else self.technologies.filter(is_published=True, category__is_published=True)
        )

        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'images': [get_thumb(img.image, size=(1600, 0)) for img in images if img.image],
            'technologies': [
                {
                    'category': {'name': value.category.name if value.category_id else None},
                    'name': value.name,
                    'image': value.image.url if value.image else None,
                }
                for value in techs
            ],
            'github_url': self.github_url,
            'live_demo_url': self.live_demo_url,
        }

    class Meta:
        ordering = ['order_by']
        verbose_name = _('Проект')
        verbose_name_plural = _('Проекты')


class ProjectImage(Basic, BaseModelPublished):
    project = models.ForeignKey(
        Project,
        related_name='images',
        on_delete=models.CASCADE,
    )
    image = FilerImageField(
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name=_('Изображение')
    )

    def __str__(self):
        project_title = self.project.title if self.project_id else 'проекта'
        return f'Фото #{self.id or "новое"} для {project_title}'

    class Meta:
        ordering = ['created_at']
        verbose_name = _('Фотография')
        verbose_name_plural = _('Галерея проекта')
