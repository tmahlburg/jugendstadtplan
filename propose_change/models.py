from django.db import models
from django.utils.translation import gettext_lazy as _
from tagging.fields import TagField

from map.models import Location

class ChangeProposal(models.Model):
    """
    Data model for proposals to change existing places.
    """

    location_to_change = models.ForeignKey(Location, on_delete=models.CASCADE, verbose_name=_('ID des zu ändernden Ortes'))

    change_proposal = models.TextField(verbose_name=_('Was sollte hier anders sein?'))
