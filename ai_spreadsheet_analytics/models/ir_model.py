# -*- coding: utf-8 -*-

from pydantic import BaseModel

from odoo import models, fields, api, _
from odoo.addons.artificial_intelligence.models import ai_tool
from odoo.addons.artificial_intelligence.models.utils import AIToolResponse


class IrModelFieldMetadata(BaseModel):
  name: str
  description: str
  field_type: str

class IrModelMetadata(BaseModel):
  name: str
  description: str
  fields: list[IrModelFieldMetadata]

class IrModelsMetadata(BaseModel):
  models: list[IrModelMetadata]


class IrModel(models.Model):
  _inherit = 'ir.model'

  ai_description = fields.Text(
      string="AI Description",
      help="Description for AI model, Helps to understand the purpose and functionality of the model.",
  )

  def _to_model_metadata(self):
    self.ensure_one()

    return IrModelMetadata(
        name=self.name,
        description=self.ai_description,
        fields=[
            IrModelFieldMetadata(
                name=field.name,
                description=field.help,
                field_type=field.ttype
            ) for field in self.field_id
        ]
    )

  def _to_models_metadata(self):
    return IrModelsMetadata(models=[self._to_model_metadata()])

  @api.model
  @ai_tool.ai_tool_method('ir.model@get_ai_sa_allowed_models', IrModelsMetadata)
  def get_ai_sa_allowed_models(self):
    return AIToolResponse(
        success=True,
        message=_("Allowed AI Spreadsheet Analytics models retrieved successfully."),
        data=self.env.user.ai_sa_models._to_models_metadata().model_dump_json()
    )