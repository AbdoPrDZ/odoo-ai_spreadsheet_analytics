# -*- coding: utf-8 -*-

{
    'name': 'AI Assistant',
    'summary': 'AI Assistant Management',
    'description': """""",
    'category': 'Artificial Intelligence',
    'author': 'AbdoPrDZ',
    'website': 'https://github.com/AbdoPrDZ',
    'version': '1.0',
    'license': 'AGPL-3',
    'depends': ['base', 'web', 'artificial_intelligence'],
    'data': [
        'data/ai_tool.xml',
        'data/ai_model_provider.xml',
        'views/ai_assistant.xml',
        'views/res_config_settings.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ai_assistant/static/src/js/ai_chat.js',
            'ai_assistant/static/src/css/ai_chat.scss',
            'ai_assistant/static/src/xml/ai_chat.xml',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
