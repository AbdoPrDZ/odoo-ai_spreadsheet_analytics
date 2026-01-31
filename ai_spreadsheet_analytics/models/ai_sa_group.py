# -*- coding: utf-8 -*-

from odoo import models, fields


class AISpreadsheetAnalyticsGroup(models.Model):
  _name = 'ai.sa.group'
  _description = 'This AI Spreadsheet Analytics Group'

  name = fields.Char(
      string='Group Name',
      help='The name of the AI Spreadsheet Analytics group.',
      required=True,
  )
  description = fields.Text(
      string='Group Description',
      help='A brief description of the AI Spreadsheet Analytics group.'
  )
  member_ids = fields.Many2many(
      'res.users',
      relation='res_users_ai_sa_group_rel',
      string='Members',
      help='The members of the AI Spreadsheet Analytics group.',
  )
  model_ids = fields.Many2many(
      'ir.model',
      relation='ai_sa_group_ir_model_rel',
      string='AI Models',
      help='The AI models associated with the group.',
  )
