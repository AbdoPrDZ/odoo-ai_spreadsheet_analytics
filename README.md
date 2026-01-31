# AI Spreadsheet Analytics for Odoo

A comprehensive AI-powered solution for Odoo that provides intelligent spreadsheet generation, data analytics, and AI assistance capabilities.

## 🚀 Overview

This project consists of three interconnected Odoo modules that work together to provide AI-powered functionality:

- **Artificial Intelligence** - Core AI infrastructure and model provider management
- **AI Assistant** - Interactive AI chat interface for user assistance
- **AI Spreadsheet Analytics** - Intelligent spreadsheet generation and analytics

## 📦 Modules

### 1. Artificial Intelligence (`artificial_intelligence`)

The foundational module that provides:
- **AI Model Providers**: Support for OpenAI, Anthropic, Gemini, and custom APIs
- **AI Tools**: Framework for creating and managing AI-powered tools
- **Chat System**: Core chat functionality with message history
- **Tool Testing**: Built-in wizard for testing AI tools

**Key Features:**
- Multiple AI provider support (OpenAI, Anthropic, Gemini, Custom APIs)
- Tool execution framework with metadata validation
- Configurable model parameters (temperature, max_tokens, etc.)
- Tool calling capabilities with structured responses

### 2. AI Assistant (`ai_assistant`)

An interactive AI chat interface that provides:
- **Real-time Chat**: Modern chat interface with message history
- **Tool Integration**: Built-in tools for finding menus and navigation
- **Auto-titling**: Automatic chat title generation based on content
- **User Management**: Multi-user chat support

**Key Features:**
- Modern web-based chat interface
- Markdown support for rich content display
- Menu finding tool for navigation assistance
- Responsive design for mobile and desktop

### 3. AI Spreadsheet Analytics (`ai_spreadsheet_analytics`)

Intelligent spreadsheet generation with:
- **Group Management**: Organize users and models for targeted functionality
- **Model Access Control**: Configure which models users can access
- **AI Integration**: Leverage AI for spreadsheet generation and analytics

**Key Features:**
- User group management for access control
- Model metadata for AI understanding
- Integration with Odoo's spreadsheet functionality

## 🛠 Installation

### Prerequisites

- Odoo 18.0+ (compatible with latest versions)
- Python 3.10+
- Required Python packages:
  ```bash
  pip install openai pydantic
  ```

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ai-spread-analytics
   ```

2. **Install Python dependencies:**
   ```bash
   pip install openai pydantic
   ```

3. **Add modules to Odoo:**
   - Copy all three module folders to your Odoo addons path
   - Update the apps list in Odoo
   - Install the modules in order:
     1. `artificial_intelligence`
     2. `ai_assistant`
     3. `ai_spreadsheet_analytics`

4. **Configure AI Providers:**
   - Go to **Settings > AI Models**
   - Configure your AI model providers with API keys
   - Test connections to ensure proper setup

## ⚙️ Configuration

### AI Model Providers

1. **OpenAI Configuration:**
   - Provider Type: OpenAI
   - API Key: Your OpenAI API key
   - Model Name: `gpt-4` or `gpt-3.5-turbo`

2. **Anthropic Configuration:**
   - Provider Type: Anthropic
   - API Key: Your Anthropic API key
   - Model Name: `claude-2` or `claude-3`

3. **Gemini Configuration:**
   - Provider Type: Gemini
   - Base URL: `https://generativelanguage.googleapis.com/v1beta/openai`
   - API Key: Your Google API key

4. **Custom API:**
   - Provider Type: Custom API
   - Base URL: Your custom endpoint
   - API Key: Your custom API key

### Assistant Configuration

1. Navigate to **Settings > AI Models**
2. Set the **Assistant AI Provider** to your preferred configured provider
3. Ensure the provider has tools enabled if you want navigation assistance

### Spreadsheet Analytics Configuration

1. Create **AI Spreadsheet Analytics Groups** in the configuration menu
2. Assign users to groups
3. Configure which models each group can access
4. Set the **AI Spreadsheet Analytics Provider** in settings

## 🔧 Usage

### AI Assistant

1. Navigate to **AI Assistance > AI Chat**
2. Create a new chat or select an existing one
3. Start conversing with the AI assistant
4. Use natural language to ask questions or request help

### AI Tools

1. Go to **AI Assistance > Configuration > Tools**
2. Create custom tools or use built-in ones
3. Test tools using the "Test Tool" button
4. Configure tools in AI model providers

### Spreadsheet Analytics

1. Configure user groups and model access
2. Use the AI assistant to generate spreadsheet definitions
3. Leverage AI for data analysis and insights

## 🛡 Security

- **Access Control**: Proper user permissions and group management
- **API Key Protection**: Secure storage of API keys
- **Model Access**: Controlled access to specific models per user group
- **Validation**: Input validation and error handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📋 Requirements

### System Requirements
- Odoo 18.0+
- Python 3.10+
- PostgreSQL (recommended for production)

### Python Dependencies
```
openai==2.15.0
pydantic==2.12.5
```

### Odoo Dependencies
- `base` (core Odoo)
- `web` (web interface)
- `spreadsheet` (for spreadsheet analytics)
- `spreadsheet_dashboard` (for dashboard functionality)

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors:**
   - Ensure `openai` and `pydantic` packages are installed
   - Check Python version compatibility

2. **API Connection Issues:**
   - Verify API keys are correct
   - Test connection using the "Connect" button in provider settings
   - Check network connectivity and firewall settings

3. **Tool Execution Errors:**
   - Validate tool metadata using the test wizard
   - Check tool reference format (model@method or action_name)
   - Ensure proper permissions for tool execution

### Debug Mode

Enable debug mode in Odoo to see detailed error messages and logs.

## 📄 License

This project is licensed under the AGPL-3 License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **AbdoPrDZ** - *Initial work* - [GitHub](https://github.com/AbdoPrDZ)

## 🙏 Acknowledgments

- OpenAI for providing powerful AI models
- Odoo community for the excellent framework
- Contributors and testers who help improve this project

---

For more information, visit our [website](https://github.com/AbdoPrDZ) or contact the development team.