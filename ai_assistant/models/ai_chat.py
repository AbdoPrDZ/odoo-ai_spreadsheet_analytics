# -*- coding: utf-8 -*-

from odoo import models, _
from odoo.addons.artificial_intelligence.models.utils import AIBaseResponseMetadata

NO_CHAT_TITLE = "|--NO_CHAT_TITLE--|"


class AIAssistantChatMetadata(AIBaseResponseMetadata):
  chat_title: str | None = None

class AIChat(models.Model):
  _inherit = 'ai.chat'

  def _must_generate_title(self):
    return self.model_provider_id.is_assistant_provider and self.name == _('New Chat')

  def _get_extra_system_message(self):
    if self._must_generate_title():
      return f"""
I'll send you flag "{NO_CHAT_TITLE}" in the messages content so when you see this flag, you should generate a title for the conversation based on the content of the messages.
Generate a title just when you see this flag, and the conversation has real content, not just a hi or hello conversation.
You can leave it blank if the conversation doesn't have a clear topic, or on the beginning of the conversation.
When you generate a title, you should return it in the response, the title should be short and concise, no more than 10 words.
      """

  def _get_response_format(self):
    if self._must_generate_title():
      return AIAssistantChatMetadata
    return AIBaseResponseMetadata

  def send_message(self, new_message, params=None):
    self.ensure_one()

    # Check if we need to generate a title
    must_generate_title = self._must_generate_title()

    # Append the NO_CHAT_TITLE flag if we need to generate a title
    if must_generate_title:
      new_message = f"{new_message}\n\n{NO_CHAT_TITLE}"

    # Call the super method to send the message
    message, response, result = super(AIChat, self).send_message(new_message, params=params)

    # Check if we need to generate a title and chat title are generated to update the chat name
    if result.success and must_generate_title:
      ai_message = result.response
      if isinstance(ai_message, AIAssistantChatMetadata) and ai_message.chat_title:
        self.name = ai_message.chat_title.strip()

    # Remove the NO_CHAT_TITLE flag from the response message
    if message and must_generate_title:
      message.message = message.message.replace(NO_CHAT_TITLE, "").strip()

    return message, response, result

  def _prepare_values(self):
    return [
      {
          'id': chat.id,
          'name': chat.name,
          'create_date': chat.create_date,
      } for chat in self
    ]

