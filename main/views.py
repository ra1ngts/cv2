import logging
import os

from django.conf import settings
from django.core.cache import cache
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _, get_language

from django.views.decorators.csrf import ensure_csrf_cookie

from .email import send_letter
from .forms import ContactForm
from .models import (
    Profile,
    SkillCategory,
    Skill,
    Experience,
    Project,
    ProjectImage
)
from .translation_dict import getTranslateDict
from .utils import get_svelte_manifest

logger = logging.getLogger(__name__)


@ensure_csrf_cookie
def index(request):
    lang = get_language()

    if 'application/json' in request.headers.get('Accept', '').lower():
        try:
            if request.method == 'POST':
                form = ContactForm(request.POST)

                if form.is_valid():
                    data = form.cleaned_data
                    name = data['name']
                    email = data['email']
                    subject = data['subject']
                    message = data['message']

                    send_letter(name, email, subject, message)
                    logger.info('Contact form sent from %s (%s)', name, email)

                    return JsonResponse({
                        'status': 'success',
                        'message': _('Ваше сообщение успешно отправлено')
                    }, status=200)

                else:
                    logger.warning('Contact form validation error: %s', form.errors.as_json())
                    errors_data = form.errors.get_json_data()

                    error_messages = []
                    for field_name, field_errors in errors_data.items():
                        field_label = form.fields[field_name].label if field_name in form.fields and form.fields[
                            field_name].label else ''
                        for err in field_errors:
                            if field_label:
                                error_messages.append(f"{field_label}: {err['message']}")
                            else:
                                error_messages.append(err['message'])

                    return JsonResponse({
                        'status': 'error',
                        'message': '\n'.join(error_messages) if error_messages else _(
                            'Проверьте правильность заполнения полей.'),
                        'errors': errors_data
                    }, status=400)

            form = ContactForm()

            categories_qs = SkillCategory.published.prefetch_related(
                Prefetch(
                    'skills',
                    queryset=Skill.published.select_related('category', 'image'),
                    to_attr='published_skills'
                )
            )
            categories = []
            certificates = []
            frontend_skills = []
            backend_skills = []
            tools = []

            for category in categories_qs:
                cat_dict = category.to_dict()
                categories.append(cat_dict)

                match category.name:
                    case 'Certificate':
                        certificates.extend(cat_dict['skills'])
                    case 'Frontend':
                        frontend_skills.extend(cat_dict['skills'])
                    case 'Backend':
                        backend_skills.extend(cat_dict['skills'])
                    case 'Tools':
                        tools.extend(cat_dict['skills'])

            cache_key = f'translations_{lang}'

            current_dict = cache.get(cache_key)

            if current_dict is None:
                current_dict = getTranslateDict()
                cache.set(cache_key, current_dict, 60 * 60)

            profile = Profile.get_profile_data()

            return JsonResponse({
                'status': 'success',
                'translation': current_dict,
                'profile': profile.to_dict(),
                'categories': categories,
                'certificates': certificates,
                'frontend_skills': frontend_skills,
                'backend_skills': backend_skills,
                'tools': tools,
                'experience': [
                    item.to_dict() for item in Experience.published.prefetch_related(
                        Prefetch(
                            'skills',
                            queryset=Skill.published.select_related('category', 'image'),
                            to_attr='published_skills'
                        )
                    )
                ],
                'projects': [
                    item.to_dict() for item in Project.published.prefetch_related(
                        Prefetch(
                            'technologies',
                            queryset=Skill.published.select_related('category', 'image'),
                            to_attr='published_techs'
                        ),
                        Prefetch(
                            'images',
                            queryset=ProjectImage.published.select_related('image'),
                            to_attr='published_images'
                        )
                    )
                ],
                'form': {
                    field.name: {
                        'label': str(field.label),
                        'placeholder': str(field.field.widget.attrs.get('placeholder', field.label)),
                        'rows': field.field.widget.attrs.get('rows'),
                        'min_length': getattr(field.field, 'min_length', None),
                        'max_length': getattr(field.field, 'max_length', None),
                        'required': field.field.required,
                        'input_type': getattr(field.field.widget, 'input_type', 'textarea'),
                        'initial': field.value() or '',
                        'help_text': str(field.field.help_text),
                        'choices': getattr(field.field, 'choices', None)
                    } for field in form if not field.is_hidden
                }
            })

        except Exception:
            logger.exception('Unexpected error in index view')
            return JsonResponse({
                'status': 'error',
                'message': _('Внутренняя ошибка сервера. Попробуйте позже.')
            }, status=500)

    manifest = get_svelte_manifest(
        os.path.join(
            settings.BASE_DIR,
            'main',
            'static',
            'svelte',
            'assets',
            '.vite'
        )
    ).get('index.html', {})

    profile = Profile.get_profile_data()

    ctx = {
        'site_key': settings.RECAPTCHA_PUBLIC_KEY,
        'manifest_css': manifest.get('css', []),
        'manifest_js': manifest.get('file', ''),
        'title': profile.title
    }

    return render(request, 'main/index.html', ctx)
