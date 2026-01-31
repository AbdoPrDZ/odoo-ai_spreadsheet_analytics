# -*- coding: utf-8 -*-

from odoo import models, fields


class ResConfigSettings(models.TransientModel):
  _inherit = 'res.config.settings'

  ai_assistant_ai_model_provider = fields.Many2one(
    'ai.model.provider',
    string='AI Assistant Provider',
    help="Select the AI Assistant provider to use.",
    config_parameter='ai_assistant.ai_model_provider',
  )
