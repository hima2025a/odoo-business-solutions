# -*- coding: utf-8 -*-
{
    'name': 'OBS Stock Card',
    'version': '1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Item card (stock card) report built on real stock moves',
    'description': """
OBS Stock Card
==============
Adds a Stock Card report to Inventory > Reporting.

For each product it shows the opening balance, every done stock movement in a
date range (receipt, delivery, internal transfer, inventory adjustment), the
running balance, the source document (sale order, purchase order, transfer)
and the partner. It can be filtered by location and by customer/vendor and
printed as a PDF.

Built on stock.move.line, so it reads the same movements Odoo itself posts.
""",
    'author': 'Odoo Business Solutions',
    'license': 'LGPL-3',
    'depends': ['stock', 'sale_stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/stock_card_views.xml',
        'report/stock_card_report.xml',
    ],
    'installable': True,
    'application': False,
}
