import logging
import re

import requests
from decouple import config
from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.forms.widgets import EmailInput
from django.utils.html import strip_tags
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


class ContactForm(forms.Form):
    name = forms.CharField(
        label=_('Имя'),
        min_length=2,
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': _('Имя')}),
    )
    email = forms.EmailField(
        label=_('Электронная почта'),
        max_length=254,
        required=True,
        widget=EmailInput(attrs={'placeholder': 'example@example.com'}),
    )
    subject = forms.CharField(
        label=_('Тема'),
        min_length=3,
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': _('Тема')}),
    )
    message = forms.CharField(
        label=_('Сообщение'),
        min_length=10,
        max_length=3000,
        required=True,
        widget=forms.Textarea(attrs={'placeholder': _('Ваше сообщение...'), 'rows': 4}),
    )
    captcha = forms.CharField(
        required=True,
        widget=forms.HiddenInput(),
    )

    def clean_name(self):
        cleaned = strip_tags(self.cleaned_data['name']).strip()
        if len(cleaned) < 2:
            raise ValidationError(_('Имя должно содержать минимум 2 символа.'))
        if not re.match(r"^[а-яА-ЯёЁa-zA-Z\s\-']+$", cleaned):
            raise ValidationError(
                _('Имя может содержать только буквы, пробелы, дефис и апостроф.')
            )
        return cleaned

    def clean_email(self):
        return self.cleaned_data['email'].lower().strip()

    def clean_subject(self):
        cleaned = strip_tags(self.cleaned_data['subject']).strip()
        if len(cleaned) < 3:
            raise ValidationError(_('Тема слишком короткая.'))
        return cleaned

    def clean_message(self):
        cleaned = strip_tags(self.cleaned_data['message']).strip()
        if len(cleaned) < 10:
            raise ValidationError(
                _('Сообщение слишком короткое после очистки от лишних символов.')
            )
        return cleaned

    @staticmethod
    def verify_recaptcha(token):
        response = requests.post(
            config('RECAPTCHA_URL'),
            data={
                'secret': settings.RECAPTCHA_PRIVATE_KEY,
                'response': token,
            },
            timeout=5,
        )
        response.raise_for_status()
        return response.json()

    def clean_captcha(self):
        value = self.cleaned_data['captcha']
        if settings.DEBUG and not settings.RECAPTCHA_PRIVATE_KEY:
            return value

        try:
            result = self.verify_recaptcha(value)

        except requests.RequestException as e:
            logger.exception('reCAPTCHA request failed: %s', e)
            raise ValidationError(
                _('Не удалось выполнить проверку безопасности. Попробуйте ещё раз.')
            ) from e

        if not result.get('success') or result.get('score', 0) < 0.5:
            logger.warning(
                'reCAPTCHA failed: score=%s, errors=%s',
                result.get('score'),
                result.get('error-codes'),
            )
            raise ValidationError(
                _('Проверка безопасности не пройдена. Обновите страницу и попробуйте снова.')
            )

        return value

    def clean(self):
        cleaned_data = super().clean()
        subject = cleaned_data.get('subject')
        message = cleaned_data.get('message')

        if subject and message and subject.lower() == message.lower():
            self.add_error('message', _('Сообщение не должно полностью дублировать тему.'))

        return cleaned_data
