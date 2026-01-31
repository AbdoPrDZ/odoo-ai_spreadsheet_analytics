# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class ResUsers(models.Model):
  _inherit = 'res.users'

  ai_sa_groups = fields.Many2many(
      'res.groups',
      relation='res_users_ai_sa_group_rel',
      string="AI Spreadsheet Analytics Groups",
      help="Groups that have access to AI Spreadsheet Analytics.",
  )
  ai_sa_models = fields.Many2many(
      'ir.model',
      string="Allowed Models",
      help="Models that the user is allowed to access.",
      compute='_compute_ai_sa_models',
  )

  @api.depends('ai_sa_groups')
  def _compute_ai_sa_models(self):
    for user in self:
      user.ai_sa_models = user.ai_sa_groups.mapped('model_ids')
