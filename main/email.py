from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


def send_letter(name, email, subject='', message=''):
    safe_name = name.replace('\n', ' ').replace('\r', ' ').strip()
    safe_subject = subject.replace('\n', ' ').replace('\r', ' ').strip()
    mail_subject = (
        f'Новое сообщение от {safe_name}: {safe_subject}'
        if safe_subject
        else f'Новое сообщение от {safe_name}'
    )
    html_body = render_to_string(
        'email/letter.html',
        {
            'name': safe_name,
            'email': email,
            'subject': safe_subject or mail_subject,
            'message': message,
        },
    )
    msg = EmailMessage(
        subject=mail_subject,
        body=html_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[settings.EMAIL_ADMIN],
        reply_to=[email],
    )
    msg.content_subtype = 'html'
    msg.send(fail_silently=False)
