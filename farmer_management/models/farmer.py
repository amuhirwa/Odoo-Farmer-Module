import re
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Farmer(models.Model):
    _name = 'farmer.farmer'
    _description = 'Smallholder Farmer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'registration_date desc, name'

    name = fields.Char(string='Full Name', required=True, tracking=True)
    phone = fields.Char(string='Phone Number', required=True, tracking=True)
    national_id = fields.Char(string='National ID', required=True)
    district = fields.Char(string='District', required=True)
    sector = fields.Char(string='Sector', required=True)
    registration_date = fields.Date(
        string='Registration Date',
        default=fields.Date.today,
        required=True,
    )
    field_agent_id = fields.Many2one(
        'res.users',
        string='Field Agent',
        default=lambda self: self.env.user,
        tracking=True,
    )

    farm_ids = fields.One2many('farmer.farm', 'farmer_id', string='Farms')
    order_ids = fields.One2many('farmer.order', 'farmer_id', string='Orders')

    farm_count = fields.Integer(compute='_compute_farm_count', string='Farms')
    order_count = fields.Integer(compute='_compute_order_count', string='Orders')

    @api.depends('farm_ids')
    def _compute_farm_count(self):
        for rec in self:
            rec.farm_count = len(rec.farm_ids)

    @api.depends('order_ids')
    def _compute_order_count(self):
        for rec in self:
            rec.order_count = len(rec.order_ids)

    @api.constrains('phone')
    def _check_phone(self):
        for rec in self:
            if rec.phone and not re.match(r'^\+?[\d\s\-]{7,15}$', rec.phone):
                raise ValidationError(
                    f'Phone number "{rec.phone}" is not valid. '
                    'Use digits, spaces, hyphens, and an optional leading +.'
                )

    @api.constrains('national_id')
    def _check_national_id_unique(self):
        for rec in self:
            duplicate = self.search([
                ('national_id', '=', rec.national_id),
                ('id', '!=', rec.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(
                    f'National ID "{rec.national_id}" is already registered to {duplicate.name}.'
                )

    def action_view_farms(self):
        self.ensure_one()
        return {
            'name': 'Farms',
            'type': 'ir.actions.act_window',
            'res_model': 'farmer.farm',
            'view_mode': 'list,form',
            'domain': [('farmer_id', '=', self.id)],
            'context': {'default_farmer_id': self.id},
        }

    def action_view_orders(self):
        self.ensure_one()
        return {
            'name': 'Orders',
            'type': 'ir.actions.act_window',
            'res_model': 'farmer.order',
            'view_mode': 'list,kanban,form',
            'domain': [('farmer_id', '=', self.id)],
            'context': {'default_farmer_id': self.id},
        }
