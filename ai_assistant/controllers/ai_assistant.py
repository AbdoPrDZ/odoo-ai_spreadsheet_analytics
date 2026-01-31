# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.exceptions import UserError


class AIAssistance(http.Controller):

  @property
  def AIModelProvider(self):
    return http.request.env['ai.model.provider']

  @property
  def AIChat(self):
    return http.request.env['ai.chat']

  @property
  def AIChatMessage(self):
    return http.request.env['ai.chat.message']

  @property
  def user(self):
    return http.request.env.user

  def get_ai_assistant_model_provider(self):
    provider_id = http.request.env['ir.config_parameter'].sudo().get_param('ai_assistant.ai_model_provider')
    return self.AIModelProvider.browse(int(provider_id)) if provider_id else False

  @http.route('/ai_assistant/chats/', auth='user', type='json')
  def get_chats(self, **kw):
    chats = self.AIChat.sudo().search([
        ('user_ids', 'in', [self.user.id])
    ])

    return {
        'success': True,
        'message': _('Chats fetched successfully'),
        'chats': chats._prepare_values()
    }

  @http.route('/ai_assistant/chats/create', auth='user', type='json')
  def create_chat(self, **kw):
    name = kw.get('name', 'AI Chat')

    model_provider = self.get_ai_assistant_model_provider()

    if not model_provider:
      return {
          'success': False,
          'message': _('No AI Model Provider configured.')
      }

    chat = self.AIChat.sudo().create({
        'name': name,
        'user_ids': [(6, 0, [self.user.id])],
        'model_provider_id': model_provider.id,
    })

    return {
        'success': True,
        'message': _('Chat created successfully'),
        'chat': chat._prepare_values()[0]
    }

  @http.route('/ai_assistant/chats/<model("ai.chat"):chat>/messages', auth='user', type='json')
  def get_chat_messages(self, chat, **kw):
    messages = self.AIChatMessage.sudo().search([
        ('chat_id', '=', chat.id),
    ])

    return {
        'success': True,
        'message': _('Messages fetched successfully'),
        'messages': messages._prepare_values()
    }

  @http.route('/ai_assistant/chats/<model("ai.chat"):chat>/messages/send', auth='user', type='json')
  def create_chat_message(self, chat, **kw):
    content = kw.get('content')

    if not content:
      return {
          'success': False,
          'message': _('Content is required')
      }

    chat_name = chat.name

    response, _, _ = chat.send_message(content)

    return {
        'success': True,
        'message': 'Message created successfully',
        'response': response._prepare_values()[0],
        'new_chat_name': chat.name if chat.name != chat_name else None
    }
