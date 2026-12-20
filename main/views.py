import logging
import os

from django.conf import settings
from django.core.cache import cache
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _, get_language

import requests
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
                    name = form.cleaned_data['name']
                    email = form.cleaned_data['email']
                    subject = form.cleaned_data['subject']
                    message = form.cleaned_data['message']

                    recaptcha_token = request.POST.get('recaptcha_token')

                    data = {
                        'secret': settings.RECAPTCHA_PRIVATE_KEY,
                        'response': recaptcha_token
                    }

                    r = requests.post(
                        'https://www.google.com/recaptcha/api/siteverify',
                        data=data,
                        timeout=5
                    )
                    r.raise_for_status()

                    result = r.json()

                    if result.get('success') and result.get('score', 0) >= 0.5:
                        send_letter(name, email, message, subject)
                        logger.info('Contact form sent from %s (%s)', name, email)

                        return JsonResponse({
                            'status': 'success',
                            'message': _('Ваше сообщение успешно отправлено')
                        })

                    else:
                        logger.warning(
                            'reCAPTCHA failed for %s: score=%s, errors=%s',
                            email,
                            result.get('score'),
                            result.get('error-codes'),
                        )
                        return JsonResponse({
                            'status': 'error',
                            'message': _('Проверка безопасности не пройдена. Попробуйте еще раз.'),
                            'errors': {
                                'recaptcha': [{'message': _('Низкий рейтинг reCAPTCHA. Попробуйте обновить страницу.')}]
                            }
                        }, status=400)

                else:
                    logger.warning('Contact form validation error: %s', form.errors.as_json())
                    return JsonResponse({
                        'status': 'error',
                        'message': _('Проверьте правильность заполнения полей.'),
                        'errors': form.errors.get_json_data()
                    }, status=400)

            form = ContactForm()

            skills = Skill.objects.filter(is_published=True).select_related('category', 'image').order_by('order_by')
            certificates = []
            frontendSkills = []
            backendSkills = []
            tools = []

            for skill in skills:
                encoded = skill.to_dict()

                match skill.category.name:
                    case 'Certificate':
                        certificates.append(encoded)

                    case 'Frontend':
                        frontendSkills.append(encoded)

                    case 'Backend':
                        backendSkills.append(encoded)

                    case 'Tools':
                        tools.append(encoded)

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
                'categories': [
                    item.to_dict() for item in SkillCategory.objects.filter(is_published=True).prefetch_related(
                        Prefetch('skills', queryset=Skill.objects.filter(is_published=True).select_related(
                            'category',
                            'image'))
                    )
                ],
                'certificates': certificates,
                'frontendSkills': frontendSkills,
                'backendSkills': backendSkills,
                'tools': tools,
                'experience': [
                    item.to_dict() for item in Experience.objects.filter(is_published=True).prefetch_related(
                        Prefetch('skills', queryset=Skill.objects.select_related('category', 'image')))
                ],
                'projects': [
                    item.to_dict() for item in Project.objects.filter(is_published=True).prefetch_related(
                        Prefetch('technologies', queryset=Skill.objects.select_related(
                            'category',
                            'image')),
                        Prefetch(
                            'images', queryset=ProjectImage.objects.filter(is_published=True).select_related('image'),
                        )
                    ).order_by('order_by')
                ],
                'form': {
                    field.name: {
                        'label': str(field.label),
                        'required': field.field.required,
                        'input_type': getattr(field.field.widget, 'input_type', 'textarea'),
                        'initial': field.value() or '',
                        'help_text': str(field.field.help_text),
                        'choices': getattr(field.field, 'choices', None)
                    } for field in form
                }
            })

        except requests.RequestException:
            logger.exception('reCAPTCHA verification request failed')
            return JsonResponse({
                'status': 'error',
                'message': _('Не удалось связаться с сервисом проверки reCAPTCHA. Попробуйте позже.')
            }, status=503)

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
