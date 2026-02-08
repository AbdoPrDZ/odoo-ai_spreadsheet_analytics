# -*- coding: utf-8 -*-

from pydantic import BaseModel
import openai

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

from .utils import AIToolResponse


_metadata_s = {}
def ai_tool_method(name, metadata: BaseModel):
  _metadata_s[name] = metadata
  def decorator(func):
    return lambda *args, **kwargs: func(*args, **kwargs)
  return decorator


class ActionMetaData(BaseModel):
  context: dict
  title: str


class AITool(models.Model):
  _name = 'ai.tool'
  _description = 'This AI Tool for AI Assistance'

  name = fields.Char(
      string='Name',
      help='The name of the AI tool.',
      required=True,
  )
  reference = fields.Char(
      string='Reference',
      help='''The reference of the AI tool.
- model_name@method_name for tool type 'method'
- action_name for tool type 'action'
''',
      required=True,
  )
  description = fields.Text(
      string='Description',
      help='A brief description of the AI tool.',
      required=True,
  )
  tool_type = fields.Selection(
      selection=[
          ('method', 'Model Method'),
          ('action', 'Server Action'),
      ],
      string='Tool Type',
      help='''The type of the AI tool.
Model Method: Invokes a method on a model.
Server Action: Executes a server action (arguments will be passed as context).
''',
      required=True,
  )

  _sql_constraints = [
      ('name_uniq', 'unique(name)', 'The name must be unique.'),
      ('reference_uniq', 'unique(reference)', 'The reference must be unique.'),
  ]

  @api.constrains('name')
  def _check_name(self):
    for record in self:
      if record.name:
        if not record.name.isidentifier():
          raise ValidationError(_("The name '%s' must respect variable naming rules (e.g., no spaces, starts with a letter, and contains only alphanumeric characters and underscores).") % record.name)

  @api.constrains('reference')
  def _check_reference(self):
    for record in self:
      if record.reference:
        if record.tool_type == 'method':
          record._get_model_method()
      elif record.tool_type == 'action':
          record._get_action()

  def _get_model_method(self):
    if '@' not in self.reference:
      raise ValidationError(_("Reference must contain '@'."))

    model_name, method_name = self.reference.split('@', 1)
    model = self.env[model_name]

    if not hasattr(model, method_name):
      raise ValidationError(_("Undefined method with name '%s', for model '%s'.") % (method_name, model_name))

    return model, method_name

  def _get_metadata(self) -> type[BaseModel] | None:
    self.ensure_one()
    
    return _metadata_s.get(self.reference)

  def _get_model_method_metadata(self):
    if self.tool_type == 'action':
      return ActionMetaData

    metadata = self._get_metadata()

    if not metadata:
      raise ValidationError(_("No metadata defined for method '%s'.") % self.reference)

    return metadata

  def _get_action(self, context={}):
    if not self.reference:
      raise ValidationError(_("Reference must be defined."))

    action = self.env['ir.actions.server'].search([('name', '=', self.reference)], limit=1)
    if not action:
      raise ValidationError(_("Undefined server action with name '%s'.") % self.reference)

    return action.with_context(**context)

  def execute(self, arguments: BaseModel):
    self.ensure_one()
    
    kwargs = arguments.model_dump()

    if self.tool_type == 'method':
      model, method_name = self._get_model_method()

      method = getattr(model, method_name)
      res =  method(**kwargs)
      return res
    elif self.tool_type == 'action':
      action = self._get_action(context=kwargs)
      if not action:
        return AIToolResponse(
            success=False,
            message=_("Undefined server action with name '%s'.") % self.name
        )

      result = action.run()
      return AIToolResponse(
          success=True,
          response=result
      )

  def to_openai_tool(self):
    self.ensure_one()

    return openai.pydantic_function_tool(
        self._get_model_method_metadata(),
        name=self.name,
        description=self.description,
    )

  def to_openai_tools(self):
    return [tool.to_openai_tool() for tool in self]

  def action_test_tool(self):
    self.ensure_one()

    return {
        'type': 'ir.actions.act_window',
        'name': 'Test AI Tool',
        'res_model': 'ai.tool.test.wizard',
        'view_mode': 'form',
        'target': 'new',
        'context': {
            'default_tool_id': self.id,
        },
    }
