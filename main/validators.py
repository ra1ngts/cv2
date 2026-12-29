from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

phone_validator = RegexValidator(
    regex=r'^\+?[\d\s\-\(\)]{9,20}$',
    message=_('Введите корректный номер телефона (от 9 до 20 символов: цифры, +, пробелы, скобки или дефисы).')
)
