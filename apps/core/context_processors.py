from django.db.utils import OperationalError, ProgrammingError

from .models import InformationsSite


def site(request):
    """Rend les coordonnées disponibles dans tous les templates via {{ site }}."""
    try:
        infos = InformationsSite.load()
    except (OperationalError, ProgrammingError):  # base pas encore migrée
        infos = InformationsSite()
    return {"site": infos}
