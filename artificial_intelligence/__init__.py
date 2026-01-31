# -*- coding: utf-8 -*-

from . import models
from . import wizard

def on_installing_hook(cr, registry):
  try:
    import openai
    import pydantic
  except ImportError:
    from odoo.exceptions import ValidationError

    raise ValidationError(
        "The 'openai' package is required for the AI Assistant module. "
        "Please install it using 'pip install openai' and restart the Odoo server."
    )

