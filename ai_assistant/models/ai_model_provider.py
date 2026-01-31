# -*- coding: utf-8 -*-

from odoo import models, fields


class AIModelProvider(models.Model):
  _inherit = 'ai.model.provider'

  is_assistant_provider = fields.Boolean(
      string="Is Assistant Provider",
      help="Indicates if this model provider is an assistant provider",
      compute="_compute_is_assistant_provider"
  )

  def _compute_is_assistant_provider(self):
    ai_assistant_provider = self.env['ir.config_parameter'].sudo().get_param('ai_assistant.ai_model_provider')
    for record in self:
      record.is_assistant_provider = record.id == int(ai_assistant_provider) if ai_assistant_provider else False
