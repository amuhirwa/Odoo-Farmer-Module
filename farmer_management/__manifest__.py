{
    'name': 'Farmer Management',
    'version': '17.0.1.0.0',
    'category': 'Agriculture',
    'summary': 'Register smallholder farmers, record farm details, and track input orders',
    'author': 'Muhirwa Arnold',
    'depends': ['base', 'product', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/farmer_sequence.xml',
        'views/farmer_views.xml',
        'views/farm_views.xml',
        'views/order_views.xml',
        'views/dashboard_views.xml',
        'views/menu.xml',
        'report/farmer_order_report.xml',
        'report/farmer_order_report_template.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'farmer_management/static/src/components/dashboard/**/*',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
