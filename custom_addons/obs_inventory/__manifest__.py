# -*- coding: utf-8 -*-
{
    'name': 'OBS Inventory',
    'version': '1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Inventory item model with its own list and form views',
    'description': """
OBS Inventory
=============
A simple inventory item model (obs.inventory.item) with its own list and form
views and its own OBS Inventory menu, in Arabic.

Fields: name, code, purchase price, sale price, available quantity, active.

This is a standalone model. For the stock card report built on the standard
Inventory and Sales apps, see the OBS Stock Card module.
""",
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
