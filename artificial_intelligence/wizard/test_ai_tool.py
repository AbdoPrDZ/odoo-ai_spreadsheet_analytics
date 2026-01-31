# -*- coding: utf-8 -*-

import json

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

from odoo.addons.artificial_intelligence.models.utils import AIToolResponse

class TestAIToolWizard(models.TransientModel):
  _name = 'ai.tool.test.wizard'
  _description = 'Test AI Tool Wizard'

  tool_id = fields.Many2one(
      'ai.tool',
      string='Tool',
      help='Select the AI tool to test.',
      required=True
  )
  args = fields.Text(
      string='Arguments',
      help='Enter the arguments to pass to the AI tool (JSON format).'
  )
  result = fields.Text(
      string='Result',
      help='The result returned by the AI tool.',
      readonly=True
  )
  success = fields.Boolean(
      string='Test Success',
      help='Indicates if the test was successful.',
      readonly=True,
      default=False
  )
  message = fields.Text(
      string='Message',
      help='Message if the test failed.',
      readonly=True
  )
  tested = fields.Boolean(
      string='Tested',
      help='Indicates if the tool has been tested.',
      default=False
  )

  @api.constrains('args')
  def _check_args(self):
    for record in self:
      if record.args:
        self._get_parsed_args_model()

  def _get_parsed_args_model(self):
    self.ensure_one()

    try:
      args = json.loads(self.args)

      metadata = self.tool_id._get_metadata()
      if not metadata:
        raise ValidationError(_("No metadata found for tool '%s'.") % self.tool_id.name)

      return metadata.model_validate(args)
    except json.JSONDecodeError:
      raise ValidationError(_("Invalid JSON format for arguments."))

  def action_test_tool(self):
    """Test the selected AI tool with provided arguments."""
    self.ensure_one()
    
    if not self.tool_id:
      raise ValidationError(_("Please select an AI tool to test."))
    
    # Parse arguments
    if not self.args:
      raise ValidationError(_("Please provide arguments in JSON format."))
    
    try:
      # Execute the tool
      result = self.tool_id.execute(self._get_parsed_args_model())

      if not isinstance(result, AIToolResponse):
        raise ValueError(f"Tool '{self.tool_id.name}' did not return a valid AIToolResponse.")

      # Update the wizard with success result
      self.write({
        'result': json.dumps(result.model_dump(mode='json'), indent=2) if result else 'No result returned',
        'success': result.success,
        'message': result.message,
        'tested': True,
      })
      
      return {
          'type': 'ir.actions.act_window',
          'res_model': self._name,
          'res_id': self.id,
          'view_mode': 'form',
          'target': 'new',
          'context': self.env.context,
      }
    except Exception as e:
      # # Return error in result dialog
      # return {
      #     'type': 'ir.actions.client',
      #     'tag': 'display_notification',
      #     'title': _('AI Tool Test Error'),
      #     'message': str(e),
      #     'sticky': False,
      # }
      raise e

