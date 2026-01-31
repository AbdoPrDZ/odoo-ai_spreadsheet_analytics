# -*- coding: utf-8 -*-

from typing import TypeVar, Generic


from pydantic import BaseModel


def _get_gemini_provider_base_url(env):
  return env['ir.config_parameter'].sudo().get_param('ai_model.gemini_provider_base_url') \
            or 'https://generativelanguage.googleapis.com/v1beta/openai'


AIBRT = TypeVar('AIBaseResponseT')

class AIBaseResponse(Generic[AIBRT]):
  success: bool
  message: str
  response: AIBRT
  data: dict

  def __init__(self, success: bool, message: str, response: AIBRT, **kwargs):
    self.success = success
    self.message = message
    self.response = response
    self.data = kwargs

  def __dict__(self):
    return {
        'success': self.success,
        'message': self.message,
        'response': self.response,
        'data': self.data,
    }

  def __str__(self):
    return f"AIBaseResponse(success={self.success}, message={self.message}, response={self.response}, data={self.data})"


class AIProviderResponse(AIBaseResponse[Generic[AIBRT]]):

  def __init__(self, success: bool, message: str, response: AIBRT, **kwargs):
    super().__init__(success, message, response, **kwargs)


class AIBaseResponseMetadata(BaseModel):
  message: str


class AIToolResponse(AIBaseResponseMetadata):
  success: bool
  data: dict | None = None
