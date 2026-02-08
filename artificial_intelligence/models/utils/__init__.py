# -*- coding: utf-8 -*-

from typing import TypeVar, Generic
from enum import Enum


from pydantic import BaseModel


def _get_gemini_provider_base_url(env):
  return env['ir.config_parameter'].sudo().get_param('artificial_intelligence.gemini_provider_base_url') \
            or 'https://generativelanguage.googleapis.com/v1beta/openai'


AIBRT = TypeVar('AIBaseResponseT')

class AIProviderResponse(BaseModel, Generic[AIBRT]):
  success: bool
  message: str
  response: AIBRT
  data: dict | None = None


class AIToolCall(BaseModel):
  tool_name: str
  arguments: dict


class AIBaseResponseMetadata(BaseModel):
  message: str
  tool_call: AIToolCall | None = None


class AIToolResponse(BaseModel):
  success: bool
  message: str
  data: dict | None = None
