from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TranslationAdmin

from tabbed_admin import TabbedModelAdmin

from .models import (
    Profile,
    SkillCategory,
    Skill,
    Experience,
    Project,
    ProjectImage
)


class TranslatedTabbedModelAdmin(TabbedModelAdmin, TranslationAdmin):
    group_fieldsets = True

    class Media:
        js = (
            'modeltranslation/js/tabbed_translation_fields.js',
        )
        css = {
            'screen': (
                'modeltranslation/css/tabbed_translation_fields.css',
            ),
        }


@admin.register(Profile)
class ProfileAdmin(TranslatedTabbedModelAdmin):
    list_display = (
        'id',
        'name',
        'lastname',
        'occupation',
        'phone',
        'email',
        'created_at',
        'updated_at'
    )
    list_display_links = (
        'id',
        'name'
    )

    tab_main = (
        (None, {
            'fields': (
                'name_ru', 'name_en',
                'lastname_ru', 'lastname_en',
                'image',
                'occupation',
                'description_ru', 'description_en'
            )
        }),
    )

    tab_contacts = (
        (None, {
            'fields': (
                'phone',
                'email',
                'whatsapp',
                'telegram',
                'linkedin',
                'github',
                'cv'
            )
        }),
    )

    tabs = [
        (_('Личные данные'), tab_main),
        (_('Контактные данные'), tab_contacts),
    ]


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order_by',
        'name',
        'created_at',
        'updated_at'
    )
    list_display_links = (
        'id',
        'name'
    )
    ordering = ('order_by',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order_by',
        'category',
        'name',
        'created_at',
        'updated_at'
    )
    list_display_links = (
        'id',
        'category'
    )
    list_filter = ('category',)
    search_fields = ('name',)
    ordering = ('order_by',)


@admin.register(Experience)
class ExperienceAdmin(TranslatedTabbedModelAdmin):
    list_display = (
        'id',
        'order_by',
        'company',
        'position',
        'is_current',
        'start_date',
        'end_date'
    )
    list_display_links = (
        'id',
        'company'
    )
    list_filter = ('is_current',)
    search_fields = (
        'company',
        'position'
    )
    ordering = ('order_by',)
    filter_horizontal = ('skills',)

    tab_main = (
        (None, {
            'fields': (
                'order_by',
                'company',
                'company_url',
                'position_ru', 'position_en',
                'start_date',
                'end_date',
                'is_current',
                'achievements_ru', 'achievements_en'
            )
        }),
    )

    tab_skills = (
        (None, {
            'fields': (
                'skills',
            )
        }),
    )

    tabs = [
        (_('Данные о компании'), tab_main),
        (_('Технологический стек'), tab_skills),
    ]


class ProjectImageInline(admin.StackedInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(TranslatedTabbedModelAdmin):
    inlines = [ProjectImageInline]

    list_display = (
        'id',
        'order_by',
        'title',
        'is_published'
    )
    list_display_links = (
        'id',
        'title'
    )
    list_filter = ('is_published',)
    search_fields = ('title',)
    ordering = ('order_by',)
    filter_horizontal = ('technologies',)

    tab_main = (
        (None, {
            'fields': (
                'order_by',
                'title_ru', 'title_en',
                'description_ru', 'description_en',
                'technologies',
                'github_url',
                'live_demo_url',
                'is_published'
            )
        }),
    )

    tab_image = (
        ProjectImageInline,
    )

    tabs = [
        (_('Настройки'), tab_main),
        (_('Изображения'), tab_image),
    ]
