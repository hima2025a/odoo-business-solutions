
from odoo import models, fields


class ObsInventoryItem(models.Model):
    _name = 'obs.inventory.item'
    _description = 'OBS Inventory Item'
    _rec_name = 'name'

    name = fields.Char(
        string='اسم الصنف',
        required=True
    )

    code = fields.Char(
        string='كود الصنف'
    )

    purchase_price = fields.Float(
        string='سعر الشراء'
    )

    sale_price = fields.Float(
        string='سعر البيع'
    )

    quantity = fields.Float(
        string='الكمية المتاحة',
        default=0.0
    )

    active = fields.Boolean(
        string='نشط',
        default=True
    )
