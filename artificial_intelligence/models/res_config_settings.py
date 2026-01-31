# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResConfigSettings(models.TransientModel):
  _inherit = 'res.config.settings'

  ai_model_gemini_provider_base_url = fields.Char(
    string='AI Model Gemini Provider Base URL',
    help="Select the AI Model Gemini provider to use.",
    config_parameter='ai_model.gemini_provider_base_url',
  )
