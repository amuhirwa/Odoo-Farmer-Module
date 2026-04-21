from odoo import models, fields, api

CROP_TYPES = [
    ('maize', 'Maize'),
    ('beans', 'Beans'),
    ('sorghum', 'Sorghum'),
    ('cassava', 'Cassava'),
    ('rice', 'Rice'),
    ('other', 'Other'),
]

PLANTING_SEASONS = [
    ('season_a', 'Season A (Sep–Jan)'),
    ('season_b', 'Season B (Feb–Jun)'),
    ('season_c', 'Season C (Jun–Sep)'),
]


class Farm(models.Model):
    _name = 'farmer.farm'
    _description = 'Farm Plot'
    _rec_name = 'name'
    _order = 'farmer_id, crop_type'

    name = fields.Char(compute='_compute_name', store=True, string='Farm')

    farmer_id = fields.Many2one(
        'farmer.farmer', string='Farmer', required=True, ondelete='cascade',
    )
    crop_type = fields.Selection(CROP_TYPES, string='Crop Type', required=True)
    farm_size = fields.Float(string='Farm Size (ha)', required=True, digits=(10, 3))
    planting_season = fields.Selection(
        PLANTING_SEASONS, string='Planting Season', required=True,
    )

    @api.depends('farmer_id.name', 'crop_type')
    def _compute_name(self):
        crop_labels = dict(CROP_TYPES)
        for rec in self:
            crop = crop_labels.get(rec.crop_type, '')
            rec.name = f"{rec.farmer_id.name or ''} — {crop}"
