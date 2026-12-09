# -*- coding: utf-8 -*-
from datetime import datetime, time

from odoo import api, fields, models
from odoo.exceptions import UserError


class ObsStockCardWizard(models.TransientModel):
    _name = 'obs.stock.card.wizard'
    _description = 'OBS Stock Card Wizard'

    product_ids = fields.Many2many(
        comodel_name='product.product',
        relation='obs_stock_card_wizard_product_rel',
        column1='wizard_id',
        column2='product_id',
        string='الأصناف',
        required=True,
        domain=[('is_storable', '=', True)],
    )
    date_from = fields.Date(
        string='من تاريخ',
        required=True,
        default=lambda self: self._default_date_from(),
    )
    date_to = fields.Date(
        string='إلى تاريخ',
        required=True,
        default=fields.Date.context_today,
    )
    location_id = fields.Many2one(
        comodel_name='stock.location',
        string='الموقع / المخزن',
        domain=[('usage', '=', 'internal')],
        help='اتركه فارغًا لحساب كل المواقع معًا.',
    )
    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string='العميل / المورد',
        help='اتركه فارغًا لعرض حركات كل الأطراف.',
    )
    line_ids = fields.One2many(
        comodel_name='obs.stock.card.line',
        inverse_name='wizard_id',
        string='الحركات',
    )

    @api.model
    def _default_date_from(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def action_compute(self):
        """Build the card lines and open them in a list view."""
        self.ensure_one()
        self._check_dates()
        self._build_lines()
        return {
            'type': 'ir.actions.act_window',
            'name': 'كارت الصنف',
            'res_model': 'obs.stock.card.line',
            'view_mode': 'list',
            'domain': [('wizard_id', '=', self.id)],
            'context': {'search_default_group_product': 1},
            'target': 'current',
        }

    def action_print(self):
        """Build the card lines and print the PDF report."""
        self.ensure_one()
        self._check_dates()
        self._build_lines()
        return self.env.ref(
            'obs_stock_card.action_report_stock_card'
        ).report_action(self)

    def _check_dates(self):
        if self.date_from > self.date_to:
            raise UserError('تاريخ البداية يجب أن يكون قبل تاريخ النهاية.')

    # ------------------------------------------------------------------
    # Card computation
    # ------------------------------------------------------------------
    def _build_lines(self):
        """Rebuild the card lines for the selected products.

        Lines are written in blocks: every product gets one opening line and
        then its movements in date order, so the running balance of a product
        is always read top to bottom without mixing products.
        """
        self.ensure_one()
        self.line_ids.unlink()

        start = datetime.combine(self.date_from, time.min)
        end = datetime.combine(self.date_to, time.max)

        vals_list = []
        for product_index, product in enumerate(self.product_ids):
            block = product_index * 100000
            balance = self._get_opening_balance(product, start)
            vals_list.append({
                'wizard_id': self.id,
                'sequence': block,
                'line_type': 'opening',
                'date': start,
                'product_id': product.id,
                'reference': 'رصيد افتتاحي',
                'qty_in': balance if balance > 0 else 0.0,
                'qty_out': -balance if balance < 0 else 0.0,
                'balance': balance,
                'uom_id': product.uom_id.id,
            })
            for line_index, move_line in enumerate(
                    self._get_move_lines(product, start, end), start=1):
                qty_in, qty_out = self._split_qty(move_line)
                if not qty_in and not qty_out:
                    continue
                balance += qty_in - qty_out
                move = move_line.move_id
                vals_list.append({
                    'wizard_id': self.id,
                    'sequence': block + line_index,
                    'line_type': 'move',
                    'date': move_line.date,
                    'product_id': product.id,
                    'reference': move_line.reference or move.reference or '',
                    'origin': move.origin or '',
                    'sale_order_id': move.sale_line_id.order_id.id or False,
                    'partner_id': move.partner_id.id or False,
                    'location_id': move_line.location_id.id or False,
                    'location_dest_id': move_line.location_dest_id.id or False,
                    'qty_in': qty_in,
                    'qty_out': qty_out,
                    'balance': balance,
                    'uom_id': product.uom_id.id,
                })

        if vals_list:
            self.env['obs.stock.card.line'].create(vals_list)

    def _move_line_domain(self, product, extra_domain):
        """Done move lines of one product, optionally limited to a location
        subtree and to one partner."""
        domain = [
            ('state', '=', 'done'),
            ('product_id', '=', product.id),
        ]
        if self.location_id:
            domain += [
                '|',
                ('location_id', 'child_of', self.location_id.id),
                ('location_dest_id', 'child_of', self.location_id.id),
            ]
        if self.partner_id:
            domain.append(('move_id.partner_id', '=', self.partner_id.id))
        domain += extra_domain
        return domain

    def _get_opening_balance(self, product, start):
        """Net quantity in the product's own unit before ``start``."""
        lines = self.env['stock.move.line'].search(
            self._move_line_domain(product, [('date', '<', start)])
        )
        balance = 0.0
        for move_line in lines:
            qty_in, qty_out = self._split_qty(move_line)
            balance += qty_in - qty_out
        return balance

    def _get_move_lines(self, product, start, end):
        return self.env['stock.move.line'].search(
            self._move_line_domain(
                product,
                [('date', '>=', start), ('date', '<=', end)],
            ),
            order='date, id',
        )

    def _in_scope(self, location):
        """True when ``location`` is the selected location or one of its
        children."""
        root = self.location_id
        if not root or not location:
            return False
        if location.id == root.id:
            return True
        return (location.parent_path or '').startswith(root.parent_path or '')

    def _split_qty(self, move_line):
        """Return (in, out) quantities of a move line, in the product's unit.

        With a location selected, only movements crossing the border of that
        location count: internal transfers inside it change nothing there.
        Without a location, internal stock is compared against the virtual
        locations (vendor, customer, production, inventory loss).
        """
        qty = move_line.quantity_product_uom or 0.0
        src = move_line.location_id
        dest = move_line.location_dest_id

        if self.location_id:
            src_in = self._in_scope(src)
            dest_in = self._in_scope(dest)
            if src_in and dest_in:
                return 0.0, 0.0
            if dest_in:
                return qty, 0.0
            if src_in:
                return 0.0, qty
            return 0.0, 0.0

        if dest.usage == 'internal' and src.usage != 'internal':
            return qty, 0.0
        if src.usage == 'internal' and dest.usage != 'internal':
            return 0.0, qty
        return 0.0, 0.0
