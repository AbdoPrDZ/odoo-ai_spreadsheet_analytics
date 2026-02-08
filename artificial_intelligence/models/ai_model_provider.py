# -*- coding: utf-8 -*-

import json
import logging
from typing import Optional

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

import openai
import instructor
from openai.types.shared_params.metadata import Metadata
from openai.types.chat.parsed_chat_completion import ParsedChatCompletion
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

**Response Format**: Always structure your responses with the required fields "message" and "tool_call". Additional fields may be included as needed, but these two are mandatory for every response.
"""

BASE_TOOLING_SYSTEM_MESSAGE = """
TOOL USAGE GUIDELINES:

1. **Available Tools**: You have access to specialized tools for specific tasks. Each tool has defined parameters and capabilities.

2. **When to Use Tools**: 
   - Analyze each user request deeply to determine if available tools can enhance your response
   - Consider whether tools can provide more accurate, specific, or up-to-date information
   - Use tools when they can perform actions, retrieve data, or provide precise information you cannot generate yourself
   - Think beyond surface-level responses - ask yourself "Can any available tool make my answer better?"

3. **Response Structure**:
   - Your response must always include two required fields: "message" and "tool_call"
   - "message": Contains the human-readable response text for the user
   - "tool_call": Contains tool invocation data (null if no tool needed)
   - Additional optional fields may be included as needed for specific contexts
   - Never put tool calls in the "message" field - they belong only in "tool_call"
   - **CRITICAL**: Follow the EXACT parameter schema and data types for each tool

4. **Tool Execution Flow**:
   - Read tool descriptions and parameter requirements carefully
   - Validate that you have all necessary information before calling a tool
   - Handle tool responses appropriately and integrate results into your reply
   - If a tool fails, explain the issue and suggest alternatives if possible

5. **Best Practices**:
   - Before responding, evaluate if any available tool can improve your answer's accuracy or specificity
   - Understand each tool's purpose, limitations, and expected inputs
   - Use only the tools provided - don't attempt to call non-existent tools  
   - Provide clear context when tool results need explanation
   - Chain tools logically when multiple steps are needed
   - Prefer tool-enhanced responses over general knowledge when applicable
   - **Data Type Compliance**: Ensure parameters match expected types - strings as strings, arrays as arrays, objects as objects

**Available Tools:**
{tools}

**Think Before You Respond**: Always consider whether available tools can provide more accurate, specific, or current information than your general knowledge. When in doubt about navigation, features, or system-specific details, check if tools can enhance your response.

**PARAMETER FORMAT REQUIREMENTS**: 
- When calling tools, respect the exact data types specified in the schema
- Arrays must be JSON arrays, NOT string representations
- Follow JSON syntax strictly - use double quotes, proper array/object structure
- Check each tool's description for specific format examples and requirements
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

    return instructor.from_openai(openai.OpenAI(**client_params), mode=instructor.Mode.JSON)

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
        tooling_system_message=BASE_TOOLING_SYSTEM_MESSAGE.format(tools=json.dumps(self.tool_ids.to_openai_tools())) if self.tools_enabled else "",
    )

  def chat(
      self,
      messages,
      extra_system_message=None,
      response_format: Optional[Metadata] | Omit=AIBaseResponseMetadata,
      params=None,
      just_test=False
  ) -> AIProviderResponse[ParsedChatCompletion]:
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

    if True:
      client = self._get_client()

      parameters = self._prepare_parameters(params)

      human_message = None

      while True:
        _logger.info("Sending messages to AI provider: %s, with response format: %s", messages, response_format.model_json_schema() if response_format != Omit() else "Omit()")
        response = client.chat.completions.create(
            messages=messages,
            response_model=response_format if not just_test else None,
            # tools=tools,
            **parameters,
        )

        if just_test:
          return AIProviderResponse(
              success=True,
              message=_("Message processed successfully"),
              response=response,
          )

        parsed = response

        human_message = parsed.message
        tool_call = parsed.tool_call

        if not (self.tools_enabled and tool_call):
          pass
        
        messages.append({
          'role': 'assistant',
          'content': parsed.model_dump_json(),
        })

        if not (self.tools_enabled and tool_call):
          return AIProviderResponse(
            success=True,
            message=human_message or _("Message processed successfully"),
            response=parsed,
            data={"messages": messages},
        )

        tool = self.env['ai.tool'].search([('name', '=', tool_call.tool_name)], limit=1)

        if not tool:
          messages.append({
              'role': 'system',
              'content': json.dumps({
                  'success': False,
                  'error': f"Tool '{tool_call.tool_name}' not found, might be deleted or unavailable, tell the user about that.",
              }),
          })
          return self.chat(messages, extra_system_message, response_format, params)

        try:
          arguments = tool._get_model_method_metadata().model_validate(tool_call.arguments)

          tool_response = tool.execute(arguments)

          if not isinstance(tool_response, AIToolResponse):
            raise ValueError(f"Tool '{tool.name}' did not return a valid AIToolResponse.")

          messages.append({
              'role': 'system',
              'content': json.dumps(tool_response.model_dump_json())
          })

          return self.chat(messages, extra_system_message, response_format, params)
        except Exception as e:
          messages.append({
              'role': 'system',
              'content': json.dumps({
                  'success': False,
                  'exception': str(e),
                  'error': f"Failed to execute tool '{tool.name}', try to rephrase your request."
              }),
          })
          return self.chat(messages, extra_system_message, response_format, params)

  def action_connect(self):
    self.ensure_one()

    test_messages = [{
        'role': 'user',
        'content': 'This just a test. Respond with just the word "success".'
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
