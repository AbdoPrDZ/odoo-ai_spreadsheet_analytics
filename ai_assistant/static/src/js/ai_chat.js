/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";
import { useService } from "@web/core/utils/hooks";
import { user } from "@web/core/user";
import { _t } from "@web/core/l10n/translation";

export class AIAssistantAction extends Component {
  static template = "ai_assistant.AIChat";

  setup() {
    this.notification = useService("notification");
    this.orm = useService("orm");
    this.action = useService("action");

    this.state = useState({
      loading: false,
      chats: [],
      currentChat: null,
      messages: [],
      currentUser: null,
    });

    onWillStart(async () => {
      await this._loadCurrentUser();
      await this._loadChats();
    });
  }

  async _loadCurrentUser() {
    try {
      this.state.currentUser = {
        id: user.userId,
        name: user.name,
        avatarUrl: `/web/image/res.users/${user.userId}/avatar_128`,
      };
      console.log("Current user loaded:", this.state.currentUser);
    } catch (error) {
      console.error("Error loading current user:", error);
      // Fallback user data
      this.state.currentUser = {
        id: 1,
        name: "User",
        avatarUrl: "/web/static/img/user_menu_avatar.png",
      };
    }
  }

  async _loadChats() {
    try {
      const response = await rpc('/ai_assistant/chats/', {});
      console.log("Loaded chats:", response);

      if (response && Array.isArray(response.chats)) {
        this.state.chats = response.chats;
        if (this.state.chats.length > 0) {
          this.state.currentChat = this.state.chats[0];
          await this._loadMessages();
        }
      } else {
        console.error("Failed to load chats:", response ? response.message : "No response");
        this.state.chats = [];
      }
    } catch (error) {
      console.error("Error loading chats:", error);
      this.state.chats = [];
      this.notification.add(_t("Error loading chats"), { type: "danger" });
    }
  }

  async _onChatClick(chatId) {
    this.state.currentChat = this.state.chats.find(chat => chat.id === chatId);
    if (this.state.currentChat) {
      await this._loadMessages();
    } else {
      console.error("Chat not found for ID:", chatId);
    }
  }

  async _onNewChatClick() {
    const chatName = prompt(_t("Enter chat name:"), _t("New Chat"));
    if (chatName) {
      this.state.loading = true;
      try {
        await this._createChat(chatName);
      } catch (error) {
        console.error("Error creating chat:", error);
        this.notification.add(_t("Error creating chat"), { type: "danger" });
      } finally {
        this.state.loading = false;
      }
    }
  }

  async _createChat(name = _t("New Chat")) {
    const response = await rpc('/ai_assistant/chats/create', { name: name });
    console.log("Chat created successfully:", response);

    if (response && response.chat) {
      const newChat = response.chat;
      this.state.chats.push(newChat);
      this.state.currentChat = newChat;
      this.state.messages = [];
    } else {
      console.error("Chat creation failed: " + (response ? response.message : "No response"));
      this.notification.add(_t("Chat creation failed"), { type: "danger" });
    }
  }

  async _loadMessages() {
    if (!this.state.currentChat) {
      console.warn("No current chat selected, cannot load messages.");
      this.state.messages = [];
      return;
    }

    const chatId = this.state.currentChat.id;
    this.state.loading = true;

    try {
      const response = await rpc(`/ai_assistant/chats/${chatId}/messages`, {});
      console.log("Loaded messages for chat ID", chatId, ":", response);

      if (response && Array.isArray(response.messages)) {
        this.state.messages = response.messages;
      } else {
        console.error("Failed to load messages:", response ? response.message : "No response");
        this.state.messages = [];
      }
    } catch (error) {
      console.error("Error loading messages for chat ID", chatId, ":", error);
      this.state.messages = [];
      this.notification.add(_t("Error loading messages"), { type: "danger" });
    } finally {
      console.log("Finished loading messages for chat ID", chatId);
      this.state.loading = false;
    }
  }

  async _onMessageSend(ev) {
    const input = ev.target.closest('.input-group').querySelector('.o_message_input');
    const messageText = input.value;

    if (!messageText || !messageText.trim()) {
      console.warn("Message input is empty, not sending.");
      this.notification.add(_t("Message input is empty"), { type: "warning" });
      return;
    }

    if (!this.state.currentChat) {
      try {
        await this._createChat();
      } catch (error) {
        console.error("Error creating chat before sending message:", error);
        this.notification.add(_t("Error creating chat"), { type: "danger" });
        return;
      }
    }

    this.state.messages.push({
      role: 'user',
      message: messageText,
      create_date: new Date(),
    });

    const chatId = this.state.currentChat.id;
    this.state.loading = true;

    try {
      const response = await rpc(`/ai_assistant/chats/${chatId}/messages/send`, {
        message: messageText,
      });
      console.log("Message sent successfully:", response);

      input.value = ''; // Clear input

      if (response.success === true) {
        this.state.messages.push(response.response);

        if (response.new_chat_name)
          this.state.currentChat.name = response.new_chat_name;

        this.notification.add(_t("Message sent successfully"), { type: "success" });
      } else {
        console.error("Failed to send message:", response ? response.message : "No response");
        this.notification.add(_t("Failed to send message"), { type: "danger" });
      }
    } catch (error) {
      console.error("Error sending message:", error);
      this.notification.add(_t("Error sending message"), { type: "danger" });
    } finally {
      this.state.loading = false;
    }
  }

  _onKeyPress(ev) {
    if (ev.key === 'Enter' && !ev.shiftKey) {
      ev.preventDefault();
      this._onMessageSend(ev);
    }
  }

  async _onEditChat(chatId) {
    console.log("Edit chat requested for ID:", chatId);

    // call action artificial_intelligence.action_ai_chat
    this.action.doAction(
      {
        type: "ir.actions.act_window",
        name: _t("Edit AI Chat"),
        res_model: "ai.chat",
        res_id: chatId,
        views: [[false, "form"]],
        view_mode: "form",
        target: "new",
      },
    );
  }

  async _onDeleteChat(chatId) {
    console.log("Delete chat requested for ID:", chatId);
    
    const chat = this.state.chats.find(c => c.id === chatId);
    if (!chat) {
      this.notification.add(_t("Chat not found"), { type: "danger" });
      return;
    }

    const confirmed = confirm(_t("Are you sure you want to delete the chat '%s'? This action cannot be undone.", chat.name));
    if (!confirmed) {
      return;
    }

    this.state.loading = true;
    
    try {
      const response = await rpc(`/ai_assistant/chats/${chatId}/delete`, {});
      console.log("Chat deleted successfully:", response);

      if (response && response.success) {
        // Remove chat from list
        this.state.chats = this.state.chats.filter(c => c.id !== chatId);
        
        // If deleted chat was current chat, select another or clear
        if (this.state.currentChat && this.state.currentChat.id === chatId) {
          if (this.state.chats.length > 0) {
            this.state.currentChat = this.state.chats[0];
            await this._loadMessages();
          } else {
            this.state.currentChat = null;
            this.state.messages = [];
          }
        }

        this.notification.add(_t("Chat deleted successfully"), { type: "success" });
      } else {
        console.error("Failed to delete chat:", response ? response.message : "No response");
        this.notification.add(_t("Failed to delete chat"), { type: "danger" });
      }
    } catch (error) {
      console.error("Error deleting chat:", error);
      this.notification.add(_t("Error deleting chat"), { type: "danger" });
    } finally {
      this.state.loading = false;
    }
  }
}

// Register the action
registry.category("actions").add("ai_assistant.ai_chat", AIAssistantAction);
