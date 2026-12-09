# -*- coding: utf-8 -*-
from odoo import fields, models


class ObsStockCardLine(models.TransientModel):
    _name = 'obs.stock.card.line'
    _description = 'OBS Stock Card Line'
    _order = 'sequence, id'

    wizard_id = fields.Many2one(
        comodel_name='obs.stock.card.wizard',
        string='الكارت',
        required=True,
        ondelete='cascade',
        index=True,
    )
    sequence = fields.Integer(default=10)
    line_type = fields.Selection(
        selection=[('opening', 'رصيد افتتاحي'), ('move', 'حركة')],
        string='النوع',
        default='move',
    )
    date = fields.Datetime(string='التاريخ')
    product_id = fields.Many2one(
        comodel_name='product.product',
        string='الصنف',
    )
    reference = fields.Char(string='المرجع')
    origin = fields.Char(string='المستند')
    sale_order_id = fields.Many2one(
        comodel_name='sale.order',
        string='أمر البيع',
    )
    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string='الطرف',
    )
    location_id = fields.Many2one(
        comodel_name='stock.location',
        string='من',
    )
    location_dest_id = fields.Many2one(
        comodel_name='stock.location',
        string='إلى',
    )
    qty_in = fields.Float(
        string='وارد',
        digits='Product Unit',
    )
    qty_out = fields.Float(
        string='صادر',
        digits='Product Unit',
    )
    balance = fields.Float(
        string='الرصيد',
        digits='Product Unit',
    )
    uom_id = fields.Many2one(
        comodel_name='uom.uom',
        string='الوحدة',
    )

    def action_print_card(self):
        wizards = self.mapped('wizard_id')
        return self.env.ref(
            'obs_stock_card.action_report_stock_card'
        ).report_action(wizards)
