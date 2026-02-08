# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResConfigSettings(models.TransientModel):
  _inherit = 'res.config.settings'

  ai_gemini_provider_base_url = fields.Char(
    string='AI Model Gemini Provider Base URL',
    help="Select the AI Model Gemini provider to use.",
    config_parameter='artificial_intelligence.gemini_provider_base_url',
  )
