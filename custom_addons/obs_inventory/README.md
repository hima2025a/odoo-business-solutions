# OBS Inventory

A small inventory item model for **Odoo 20 Community**, with Arabic labels.

* Model: `obs.inventory.item` (name, code, purchase price, sale price, available quantity, active)
* Views: list and form
* Menu: **OBS Inventory > الأصناف**

This module is standalone: it depends only on `base` and does not touch the
standard `product` or `stock` models.

For the stock card report built on the Inventory and Sales apps, see the
**OBS Stock Card** (`obs_stock_card`) module.
