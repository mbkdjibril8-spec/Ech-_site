import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def notifier_equipe(sujet, lignes):
    """Envoie un e-mail à l'équipe. Une panne SMTP ne doit jamais bloquer le visiteur."""
    if not settings.NOTIFICATION_EMAILS:
        return
    try:
        send_mail(
            subject=f"[Site] {sujet}",
            message="\n".join(lignes),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=settings.NOTIFICATION_EMAILS,
        )
    except Exception:  # noqa: BLE001
        logger.exception("Échec d'envoi de la notification « %s »", sujet)
