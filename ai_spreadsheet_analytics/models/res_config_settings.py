# -*- coding: utf-8 -*-

from odoo import models, fields


class ResConfigSettings(models.TransientModel):
  _inherit = 'res.config.settings'

  ai_spreadsheet_analytics_ai_model_provider = fields.Many2one(
    'ai.model.provider',
    string='AI Spreadsheet Analytics Provider',
    help="Select the AI Spreadsheet Analytics provider to use.",
    config_parameter='ai_spreadsheet_analytics.ai_model_provider',
  )
