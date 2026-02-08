# -*- coding: utf-8 -*-

from odoo import models


class AIChatMessage(models.Model):
  _inherit = 'ai.chat.message'

  def _prepare_values(self):
    return [
      {
          'id': message.id,
          'message': message.message,
          'create_date': message.create_date,
          'role': message.role,
      } for message in self
    ]
