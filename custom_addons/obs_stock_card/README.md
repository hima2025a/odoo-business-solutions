# OBS Stock Card

Stock card (كارت الصنف) report for **Odoo 20 Community**. It is built on top of
the Inventory and Sales apps: it reads the stock moves Odoo itself posts, so the
numbers match the ones in Inventory > Reporting > Moves Analysis.

## What it does

For one or more products and a date range it shows:

* the opening balance at the start of the range,
* every validated (done) stock movement inside the range: receipts, deliveries,
  internal transfers, inventory adjustments,
* the running balance after each movement,
* the reference of the document (WH/IN/00001, WH/OUT/00003 ...), the source
  document (sale order, purchase order), the partner, and the two locations,
* an optional filter by location and by customer/vendor.

The result opens as a list you can group by product, and can be printed as a PDF.

## How the balance is calculated

Every quantity is read from `stock.move.line`, the same table Inventory uses,
and converted to the product's own unit of measure (`quantity_product_uom`).
Nothing is typed by hand and no number is stored on the product.

* With **no location** selected, stock is compared with the virtual locations:
  a move from Vendor/Production/Inventory Loss to an internal location counts as
  **in**, a move from an internal location to Customer/Production/Inventory Loss
  counts as **out**. Transfers between two internal locations change nothing.
* With a **location** selected, only movements that cross the border of that
  location (or one of its child locations) count. A transfer from WH/Stock to
  WH/Stock/Shelf is an "in" for the shelf and nothing for WH/Stock.

Dates are read in UTC, which is how Odoo stores them.

## Models

| Model | Type | Purpose |
| --- | --- | --- |
| `obs.stock.card.wizard` | TransientModel | the filter form (products, dates, location, partner) |
| `obs.stock.card.line` | TransientModel | one row of the card: date, reference, in, out, balance |

Both are transient: they are temporary working records, deleted by Odoo's
vacuum cron. Nothing is written to `stock.move.line`, `stock.quant` or any other
standard table.

## Menu

Inventory > Reporting > Stock Card

That menu is the standard Odoo reporting menu, which is only visible to users in
the **Inventory / Administrator** group. Give the user that group in
Settings > Users if the menu does not show.

## Install

Copy the `obs_stock_card` folder into your `custom_addons` folder, restart Odoo,
then Apps > Update Apps List > search "OBS Stock Card" > Install.

The module depends on `stock` and `sale_stock`, so installing it also installs
Sales and its link to Inventory if they are not installed yet.

## Known limits (v1.0.0)

* Only validated movements are counted. Draft, waiting and cancelled moves are
  ignored on purpose.
* Dates are UTC, so a movement posted at 01:00 Cairo time on the 1st shows as
  the last day of the previous month.
* A large history (hundreds of thousands of move lines) will be slow, because
  the opening balance is summed in Python. A SQL aggregate would be the next
  step.
* The PDF uses English labels so it prints correctly on any server. Arabic
  product names in the PDF need an Arabic font installed in the Odoo container
  (for example `fonts-noto-core` on Debian), otherwise they may print as empty
  boxes. The on-screen screens are Arabic and do not need any font.

## License

LGPL-3
