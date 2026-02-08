# -*- coding: utf-8 -*-

from odoo import models, fields


class AIChatMessage(models.Model):
  _name = 'ai.chat.message'
  _description = 'This AI Chat Message for AI Assistance'

  chat_id = fields.Many2one(
      'ai.chat',
      string='Chat',
      help='The chat session this message belongs to.',
      required=True,
  )
  content = fields.Text(
      string='Content',
      help='The raw content of the message.',
  )
  message = fields.Text(
      string='Message',
      help='The human-readable message content.',
  )
  is_tool_call = fields.Boolean(
      string='Is Tool Call',
      help='Indicates if the message is a tool call.',
      default=False,
  )
  role = fields.Selection(
      [
          ('user', 'User'),
          ('assistant', 'Assistant'),
          ('system', 'System')
      ],
      string='Role',
      help='The role of the message sender.',
      required=True,
  )
  response_id = fields.Many2one(
      'ai.chat.message',
      string='Response Message',
      help="Link to the response message if this is a user message.",
  )
  response_to_id = fields.Many2one(
      'ai.chat.message',
      string='Response To',
      help="Link to the message this response is replying to.",
  )
