from django.utils.translation import gettext as _


def getTranslateDict():
    TranslateDict = {
        'app': {
            'sectionTitle': {
                'about': _('ОБО МНЕ'),
                'experience': _('ОПЫТ'),
                'projects': _('ПРОЕКТЫ'),
                'contact': _('КОНТАКТЫ')
            },
            'copyright': _('Давид Хурцидзе. Все права защищены.')
        },
        'profile': {
            'technologies': _('Технологии'),
            'frontend': _('Фронтенд'),
            'backend': _('Бэкенд'),
            'tools': _('Инструменты'),
            'info': _('Список навыков пуст')
        },
        'experience': {
            'info': _('Нет доступных записей')
        },
        'projects': {
            'info': _('Нет доступных проектов')
        },
        'contact': {
            'post': {
                'success': _('Сообщение успешно отправлено!'),
                'sending': _('Отправляем...'),
                'submit': _('Отправить сообщение')
            }
        },
        'utils': {
            'present': _('по настоящее время')
        }
    }

    return TranslateDict
