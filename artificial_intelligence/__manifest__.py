# -*- coding: utf-8 -*-

{
    'name': 'Artificial Intelligence',
    'summary': 'Artificial Intelligence Management',
    'description': """""",
    'category': 'Artificial Intelligence',
    'author': 'AbdoPrDZ',
    'website': 'https://github.com/AbdoPrDZ',
    'version': '1.0',
    'license': 'AGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_config_parameter.xml',
        'views/ai_tool.xml',
        'views/ai_model_provider.xml',
        'views/ai_chat.xml',
        'views/res_config_settings.xml',
        'wizard/test_ai_tool.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
