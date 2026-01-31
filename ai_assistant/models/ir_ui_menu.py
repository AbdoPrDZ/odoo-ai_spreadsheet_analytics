# -*- coding: utf-8 -*-

from pydantic import BaseModel

from odoo import models, api, _
from odoo.addons.artificial_intelligence.models import ai_tool
from odoo.addons.artificial_intelligence.models.utils import AIToolResponse


class IrUIMenuMetadata(BaseModel):
  domain: list


class IrUIMenu(models.Model):
  _inherit = 'ir.ui.menu'

  def _get_url(self):
    self.ensure_one()

    return '/odoo/action-%d' % self.action.id

  @api.model
  @ai_tool.ai_tool_method('ir.ui.menu@find_menu', IrUIMenuMetadata)
  def find_menu(self, domain) -> AIToolResponse:
    print(domain)
    menu = self.search(domain, limit=1)

    if not menu:
      return AIToolResponse(
          success=False,
          message=_("Menu matching domain '%s' not found.") % domain
      )

    action = menu.action
    if not action:
      return AIToolResponse(
          success=False,
          message=_("Menu matching domain '%s' has no action assigned.") % domain
      )

    return AIToolResponse(
        success=True,
        message=_("Menu matching domain '%s' found.") % domain,
        data={
          'id': menu.id,
          'name': menu.name,
          'url': menu._get_url(),
        }
    )
