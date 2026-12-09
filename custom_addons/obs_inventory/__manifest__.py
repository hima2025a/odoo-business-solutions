
{
    'name': 'OBS Inventory',
    'version': '1.0.0',
    'category': 'Inventory',
    'summary': 'Business Inventory Management',
    'description': 'Inventory Management System by Odoo Business Solutions',
    'author': 'Odoo Business Solutions',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/inventory_item_views.xml',
    ],
    'installable': True,
    'application': True,
}
