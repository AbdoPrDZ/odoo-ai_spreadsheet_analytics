# -*- coding: utf-8 -*-

import json

from odoo import models, fields, _
from odoo.exceptions import ValidationError

from .utils import AIBaseResponseMetadata

class AIChat(models.Model):
  _name = 'ai.chat'
  _description = 'This AI Chat for AI Assistance'

  name = fields.Char(
      string='Name',
      help='The name of the AI chat session.',
      required=True,
  )
  user_ids = fields.Many2many(
      'res.users',
      string='Users',
      help='Users participating in this chat session.',
      required=True,
  )
  model_provider_id = fields.Many2one(
      'ai.model.provider',
      string='AI Provider',
      help='The AI model provider for this chat session.',
      required=True,
  )
  message_ids = fields.One2many(
      'ai.chat.message',
      'chat_id',
      string='Messages',
      help='Messages exchanged in this chat session.',
  )

  def default_get(self, fields):
    res = super(AIChat, self).default_get(fields)

    if 'user_ids' in fields:
      res['user_ids'] = [(6, 0, [self.env.user.id])]

    return res

  def _get_history(self):
    history = self.message_ids.search(
        [
            ('chat_id', '=', self.id),
            ('role', 'in', ['user', 'assistant'])
        ],
        order='create_date asc'
    )

    messages = []
    for message in history:
      messages.append({
          'role': message.role,
          'content': message.content
      })

    return messages

  def _get_extra_system_message(self):
    return None

  def _get_response_format(self):
    return AIBaseResponseMetadata

  def send_message(self, new_message, params=None):
    self.ensure_one()

    if not new_message:
      raise ValidationError(_("Message content cannot be empty."))

    message = self.message_ids.create({
        'chat_id': self.id,
        'role': 'user',
        'content': json.dumps({"message": new_message}),
        'message': new_message,
        'create_date': fields.Datetime.now(),
    })

    result = self.model_provider_id.chat(
        messages=self._get_history(),
        extra_system_message=self._get_extra_system_message(),
        response_format=self._get_response_format(),
        params=params
    )

    response_data = {
        'chat_id': self.id,
        'response_to_id': message.id,
        'message': result.message,
    }

    if result.success:
      response_data.update({
          'role': 'assistant',
          'content': result.response.model_dump_json(),
      })
    else:
      response_data.update({
          'role': 'system',
          'content': json.dumps({
              'status': 'error',
              'error': result.message,
          }),
      })

    response = self.message_ids.create(response_data)
    message.response_id = response.id

    return message, response, result

  def unlink(self):
    for record in self:
      record.message_ids.unlink()

    return super(AIChat, self).unlink()
