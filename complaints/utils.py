import threading
from django.core.mail import send_mail
from django.conf import settings

def send_notification_email(subject, message, recipient_email):
    if not recipient_email:
        return

    def _send():
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            fail_silently=True,
        )

    threading.Thread(target=_send).start()