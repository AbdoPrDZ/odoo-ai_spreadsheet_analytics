# -*- coding: utf-8 -*-

import json
import logging
from typing import Optional
from pydantic import BaseModel

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

import openai
from openai.types.shared_params.metadata import Metadata
# from openai.types.chat.chat_completion_message import ParsedChatCompletionMessage
from openai._types import Omit

from .utils import (
    _get_gemini_provider_base_url,
    AIProviderResponse,
    AIBaseResponseMetadata,
    AIToolResponse,
)


_logger = logging.getLogger(__name__)


BASE_SYSTEM_MESSAGE = """
{provider_system_message}

{extra_system_message}

{tooling_system_message}
"""

BASE_TOOLING_SYSTEM_MESSAGE = """
TOOLING:
I will provide you a several tools to help you with your tasks.
You should provide clear instructions on how to use each tool effectively.
You have to understand how each tool works, its limitations and its arguments.
"""



class AIModelProvider(models.Model):
  _name = 'ai.model.provider'
  _description = 'AI Model Provider for AI Assistance'

  name = fields.Char(
      string='Name',
      help='A unique name for the AI model provider.',
      required=True,
  )
  description = fields.Text(
      string='Description',
      help='A brief description of the AI model provider.'
  )
  provider_type = fields.Selection(
      selection=[
          ('openai', 'OpenAI'),
          ('anthropic', 'Anthropic'),
          ('gemini', 'Gemini'),
          ('custom', 'Custom API'),
      ],
      string='Provider Type',
      help='The type of AI model provider.',
      default='openai',
      required=True,
  )
  base_url = fields.Char(
      string='API Base URL',
      help="For OpenAI, leave blank to use default. For custom APIs, enter the full endpoint URL."
  )
  api_key = fields.Char(
      string='API Key',
      help='The API key for authenticating requests.',
      required=True,
  )
  model_name = fields.Char(
      string='Model Name',
      help="e.g., gpt-4, gpt-3.5-turbo, claude-2, etc.",
  )
  system_message = fields.Text(
      string='System Message',
      help='The initial message from the system in this chat session.',
      required=True,
  )
  tools_enabled = fields.Boolean(
      string='Tools Enabled',
      help='Indicates whether tools are enabled for this model provider.',
      default=True,
  )
  tool_ids = fields.Many2many(
      'ai.tool',
      string='Tools',
      help='The AI tools associated with this model provider.'
  )
  temperature = fields.Float(
      string='Temperature',
      help="Controls randomness. Lower = more deterministic.",
      default=0.7,
  )
  max_tokens = fields.Integer(
      string='Max Tokens',
      help="Maximum number of tokens to generate.",
      default=3000,
  )
  parameters = fields.Text(
      string='Advanced Parameters',
      help="JSON-formatted additional parameters for the API call."
  )
  active = fields.Boolean(
      string='Active',
      help="Indicates whether the model provider is active.",
      default=True,
  )
  connected = fields.Boolean(
      string='Connected',
      help="Indicates whether the model provider is connected.",
      default=False,
      copy=False,
  )
  error_response = fields.Text(
      string='Last Error Response',
      help="The last error response received from the AI model.",
      copy=False,
  )

  @api.constrains('provider_type', 'base_url')
  def _check_base_url(self):
    for provider in self:
      if provider.provider_type == 'custom' and not provider.base_url:
        raise ValidationError(_("Base URL is required for custom API providers."))

  @api.constrains('parameters')
  def _check_parameters(self):
    for provider in self:
      if provider.parameters:
        try:
          json.loads(provider.parameters)
        except json.JSONDecodeError:
          raise ValidationError(_("Parameters must be a valid JSON string."))

  def _get_client(self):
    client_params = {
        'api_key': self.api_key,
    }

    if self.provider_type == 'gemini':
      client_params['base_url'] = _get_gemini_provider_base_url(self.env)

    if self.provider_type == 'custom':
      client_params['base_url'] = self.base_url

    return openai.OpenAI(**client_params)

  def _prepare_parameters(self, params=None):
    parameters = {
        'model': self.model_name,
        'temperature': self.temperature,
        'max_tokens': self.max_tokens,
    }

    # Parse additional parameters from JSON field
    if self.parameters:
      additional_params = json.loads(self.parameters)
      if isinstance(additional_params, dict):
        parameters.update(additional_params)

    # Apply any override parameters
    if params:
      parameters.update(params)

    return parameters

  def _prepare_system_message(self, extra_system_message=None):
    return BASE_SYSTEM_MESSAGE.format(
        provider_system_message=self.system_message,
        extra_system_message=extra_system_message or "",
        tooling_system_message=BASE_TOOLING_SYSTEM_MESSAGE if self.tools_enabled else "",
    )

  # def _extract_tool_calls_from_message(self, message: ParsedChatCompletionMessage) -> list[BaseModel]:
  #   tool_calls = []
  #   for tool in self.tool_ids:
  #     if tool.name in message.content:
  #       tool_calls.append(tool)
  #   return tool_calls

  # def _parse_chat_response(self, message: ParsedChatCompletionMessage, output_format: BaseModel, tools: BaseModel):    
  #   if self.tools_enabled and self.provider_type == 'custom':
  #     # Custom models some times pass tool calls as parsed message so we have to retrieve them
  #     tool_calls = self._extract_tool_calls_from_message(message)
  #     if tool_calls:
  #       message.tool_calls = tool_calls

  def chat(
      self,
      messages,
      extra_system_message=None,
      response_format: Optional[Metadata] | Omit=AIBaseResponseMetadata,
      params=None,
      just_test=False
  ) -> AIProviderResponse:
    self.ensure_one()

    if not isinstance(messages, list):
      raise ValidationError(
          _("Messages must be a list of message dictionaries."))

    if not messages:
      raise ValidationError(_("Messages cannot be empty."))

    if not just_test:
      messages = [
        {
          'role': 'system',
          'content': self._prepare_system_message(extra_system_message).strip()
        },
        *messages
      ]

    # try:
    if True:
      client = self._get_client()

      parameters = self._prepare_parameters(params)
      tools = self.tool_ids.to_openai_tools() if self.tools_enabled and not just_test else []

      while True:
        response = client.beta.chat.completions.parse(
            messages=messages,
            response_format=response_format,
            # tools=tools,
            **parameters,
        )

        message = response.choices[0].message

        if not message.tool_calls:
          break

        messages.append({
            'role': 'assistant',
            'content': message.tool_calls
        })

        _break = False
        for tool_call in message.tool_calls:
          if _break:
            continue

          tool = self.env['ai.tool'].search([('name', '=', tool_call.function.name)], limit=1)

          if not tool:
            messages.append({
                'role': 'tool',
                'tool_call_id': tool_call.id,
                'content': json.dumps({
                    'success': False,
                    'error': f"Tool '{tool_call.function.name}' not found.",
                }),
            })
            _break = True
            continue

          try:
            tool_response = tool.execute(tool_call.function.parsed_arguments)

            if not isinstance(tool_response, AIToolResponse):
              raise ValueError(f"Tool '{tool.name}' did not return a valid AIToolResponse.")

            messages.append({
                'role': 'tool',
                'tool_call_id': tool_call.id,
                'content': json.dumps(tool_response.model_dump(mode='json'))
            })
          except Exception as e:
            messages.append({
                'role': 'tool',
                'tool_call_id': tool_call.id,
                'content': json.dumps({
                    'success': False,
                    'error': str(e),
                }),
            })

      return AIProviderResponse(
          success=True,
          message=_("Message processed successfully"),
          response=response,
          messages=messages,
      )
    # except openai.APIError as e:
    #   _logger.error("API Error: %s", str(e))
    #   self.write({'error_response': str(e)})

    #   return AIProviderResponse(
    #       success=False,
    #       message=_("API Error: %s") % str(e),
    #       response=None,
    #   )
    # except Exception as e:
    #   _logger.error("Error in send_message: %s", str(e))
    #   raise e
      # self.write({'error_response': str(e)})

      # return AIProviderResponse(
      #     success=False,
      #     message=_("Error: %s") % str(e),
      #     response=None,
      # )

  def action_connect(self):
    self.ensure_one()

    test_messages = [{
        'role': 'user',
        'content': 'Respond with just the word "success"'
    }]

    response = self.chat(test_messages, just_test=True)

    if response.success:
      self.write({'connected': True})

      return {
          'type': 'ir.actions.client',
          'tag': 'display_notification',
          'params': {
              'title': _('Success'),
              'message': _('Connection successful!'),
              'sticky': False,
              'type': 'success',
          },
      }
    else:
      self.write({
          'connected': False,
          'error_response': response.message or _('Unknown error'),
      })

      return {
          'type': 'ir.actions.client',
          'tag': 'display_notification',
          'params': {
              'title': _('Error'),
              'message': _('Connection failed: %s') % (response.message or _('Unknown error')),
              'sticky': False,
              'type': 'danger',
          },
      }

  def action_disconnect(self):
    self.ensure_one()

    self.write({'connected': False})

    return {
        'type': 'ir.actions.client',
        'tag': 'display_notification',
        'params': {
            'title': _('Disconnected'),
            'message': _('You have been disconnected from the AI provider.'),
            'sticky': False,
            'type': 'warning',
        },
    }
