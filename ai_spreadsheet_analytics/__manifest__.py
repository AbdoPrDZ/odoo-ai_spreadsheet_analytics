# -*- coding: utf-8 -*-

{
    'name': 'Spreadsheet AI Generator',
    'summary': 'AI-Powered Spreadsheet Generation',
    'description': """""",
    'category': 'Artificial Intelligence, Productivity/Dashboard',
    'author': 'AbdoPrDZ',
    'website': 'https://github.com/AbdoPrDZ',
    'version': '1.0',
    'license': 'AGPL-3',
    'depends': ['base', 'spreadsheet', 'spreadsheet_dashboard', 'ai_assistant'],
    "data": [
        "security/ir.model.access.csv",
        "data/ai_model_provider.xml",
        "data/ai_tool.xml",
        "views/ai_sa_group.xml",
        "views/res_config_settings.xml",
        "views/menu.xml",
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
