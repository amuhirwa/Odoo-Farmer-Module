from odoo import models, fields, api
from odoo.exceptions import UserError


class FarmerOrder(models.Model):
    _name = 'farmer.order'
    _description = 'Farmer Input Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'order_date desc, name desc'

    name = fields.Char(
        string='Order Reference',
        required=True,
        readonly=True,
        copy=False,
        default='New',
    )
    farmer_id = fields.Many2one(
        'farmer.farmer', string='Farmer', required=True, tracking=True,
    )
    order_date = fields.Date(
        string='Order Date', default=fields.Date.today, required=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('delivered', 'Delivered'),
            ('paid', 'Paid'),
        ],
        string='Status',
        default='draft',
        tracking=True,
    )
    total_amount = fields.Float(
        string='Total Amount (RWF)',
        compute='_compute_total',
        store=True,
        digits=(16, 2),
    )
    payment_ref = fields.Char(string='Mobile Payment Reference')
    order_line_ids = fields.One2many(
        'farmer.order.line', 'order_id', string='Order Lines',
    )

    # Denormalised for search/filter without join
    district = fields.Char(related='farmer_id.district', store=True, string='District')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('farmer.order') or 'New'
                )
        return super().create(vals_list)

    @api.depends('order_line_ids.subtotal')
    def _compute_total(self):
        for order in self:
            order.total_amount = sum(order.order_line_ids.mapped('subtotal'))

    def action_confirm(self):
        for order in self:
            if not order.order_line_ids:
                raise UserError(
                    'Cannot confirm order "%s": no order lines.' % order.name
                )
            order.state = 'confirmed'

    def action_deliver(self):
        self.write({'state': 'delivered'})

    def action_mark_paid(self):
        for order in self:
            if not order.payment_ref:
                raise UserError(
                    'Please enter a mobile payment reference before marking as paid.'
                )
        self.write({'state': 'paid'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class FarmerOrderLine(models.Model):
    _name = 'farmer.order.line'
    _description = 'Farmer Order Line'

    order_id = fields.Many2one(
        'farmer.order', string='Order', required=True, ondelete='cascade',
    )
    product_id = fields.Many2one(
        'product.product', string='Product', required=True,
    )
    quantity = fields.Float(string='Quantity', default=1.0, required=True, digits=(10, 3))
    unit_price = fields.Float(string='Unit Price (RWF)', required=True, digits=(16, 2))
    subtotal = fields.Float(
        string='Subtotal (RWF)',
        compute='_compute_subtotal',
        store=True,
        digits=(16, 2),
    )

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.unit_price = self.product_id.lst_price
