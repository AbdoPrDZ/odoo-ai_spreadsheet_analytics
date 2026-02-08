# Odoo AI Addons

A powerful suite of Odoo modules designed to integrate Artificial Intelligence capabilities directly into your Odoo environment. This repository includes a core AI framework, a chat assistant, and advanced spreadsheet analytics generation.

## Modules Overview

### 1. Artificial Intelligence (`artificial_intelligence`)
The core foundation module that manages the connection to AI providers.
- **AI Model Providers**: Configure connections to OpenAI, Google Gemini, Anthropic, or Custom APIs.
- **AI Tools Framework**: Developers can register Odoo methods as "AI Tools" using the `@ai_tool.ai_tool_method` decorator, enabling the AI to interact with Odoo data and logic.
- **Centralized Management**: Manage API keys, model selection, and system prompts from a single location.

### 2. AI Assistant (`ai_assistant`)
Provides a user-friendly Chat Interface within Odoo (similar to ChatGPT).
- **Interactive Chat**: Users can chat with the AI assistant directly from the Odoo backend.
- **Context-Aware**: The assistant can be configured with specific system messages and tools.
- **Built-in Tools**: Includes general helper tools like "Find Menu" to help users navigate Odoo.

### 3. AI Spreadsheet Analytics (`ai_spreadsheet_analytics`)
An advanced module for generating Odoo Spreadsheets using natural language.
- **AI-Powered Generation**: Ask the AI to "Create a sales analysis for the last quarter" and it will generate a fully functional Odoo Spreadsheet.
- **Model Metadata**: The AI understands your Odoo models and fields to build accurate spreadsheet data sources.
- **Access Control**: Configure specific "AI Spreadsheet Analytics Groups" to control which models the AI can access for reporting.

## Installation

1.  **Dependencies**:
    Ensure the `openai` Python library is installed in your Odoo environment:
    ```bash
    pip install openai
    ```

2.  **Odoo Modules**:
    This suite depends on standard Odoo modules:
    - `base`
    - `web`
    - `spreadsheet`
    - `spreadsheet_dashboard` (for analytics)

3.  **Install the Modules**:
    - Update your Odoo App List.
    - Install **AI Assistant** (this will auto-install `artificial_intelligence`).
    - Install **Spreadsheet AI Generator** for analytics features.

## Configuration

### 1. Configure AI Provider
Go to **Artificial Intelligence > AI Providers**.
1.  Create a new Provider (e.g., "OpenAI").
2.  Select **Provider Type** (e.g., OpenAI).
3.  Enter your **API Key**.
4.  Choose a **Model Name** (e.g., `gpt-4o` or `gpt-3.5-turbo`).
5.  Set the **System Message** to define the AI's persona.

### 2. Configure Permissions
- **AI Assistant**: Grant users access to the chat interface via standard Odoo groups.
- **Spreadsheet Analytics**:
    - Go to user settings.
    - Assign **AI Spreadsheet Analytics Groups** to specify which data models the user can generate reports for (e.g., "Sales / Manager" to allow access to Sales Order models).

## Usage

### AI Assistant
- Open the **AI Assistant** app.
- Start a **New Chat**.
- Ask questions or request help finding menus/records.

### Spreadsheet Analytics
- (Usage depends on specific entry point, e.g., a dashboard or specific menu - check *Spreadsheet AI Generator* app).
