from odoo.tests import TransactionCase, tagged
from odoo.exceptions import UserError, ValidationError


@tagged('post_install', '-at_install', 'farmer')
class TestFarmerRegistration(TransactionCase):

    def setUp(self):
        super().setUp()
        self.farmer = self.env['farmer.farmer'].create({
            'name': 'Jean Baptiste Habimana',
            'phone': '+250788000001',
            'national_id': 'NID-TEST-001',
            'district': 'Kigali',
            'sector': 'Kimisagara',
        })
        self.product = self.env['product.product'].create({
            'name': 'Urea Fertilizer 50kg',
            'lst_price': 25000.0,
        })

    def test_create_farmer_with_valid_data(self):
        self.assertEqual(self.farmer.name, 'Jean Baptiste Habimana')
        self.assertEqual(self.farmer.district, 'Kigali')
        self.assertIsNotNone(self.farmer.registration_date)

    def test_farmer_phone_validation_rejects_letters(self):
        with self.assertRaises(ValidationError):
            self.env['farmer.farmer'].create({
                'name': 'Bad Phone Farmer',
                'phone': 'not-a-phone-number',
                'national_id': 'NID-TEST-BAD',
                'district': 'Kigali',
                'sector': 'Nyarugenge',
            })

    def test_farmer_national_id_must_be_unique(self):
        with self.assertRaises(ValidationError):
            self.env['farmer.farmer'].create({
                'name': 'Duplicate ID Farmer',
                'phone': '+250788000002',
                'national_id': 'NID-TEST-001',  # same as setUp farmer
                'district': 'Musanze',
                'sector': 'Muhoza',
            })

    def test_farmer_can_have_multiple_farms(self):
        for crop in ['maize', 'beans', 'sorghum']:
            self.env['farmer.farm'].create({
                'farmer_id': self.farmer.id,
                'crop_type': crop,
                'farm_size': 0.5,
                'planting_season': 'season_a',
            })
        self.assertEqual(self.farmer.farm_count, 3)


@tagged('post_install', '-at_install', 'farmer')
class TestFarmerOrder(TransactionCase):

    def setUp(self):
        super().setUp()
        self.farmer = self.env['farmer.farmer'].create({
            'name': 'Alice Uwimana',
            'phone': '+250722000001',
            'national_id': 'NID-ORDER-001',
            'district': 'Musanze',
            'sector': 'Muhoza',
        })
        self.product_a = self.env['product.product'].create({
            'name': 'Maize Seed 5kg',
            'lst_price': 8000.0,
        })
        self.product_b = self.env['product.product'].create({
            'name': 'NPK Fertilizer 25kg',
            'lst_price': 18000.0,
        })

    def _make_order(self):
        return self.env['farmer.order'].create({'farmer_id': self.farmer.id})

    def _add_line(self, order, product, qty, price):
        return self.env['farmer.order.line'].create({
            'order_id': order.id,
            'product_id': product.id,
            'quantity': qty,
            'unit_price': price,
        })

    def test_order_reference_generated_automatically(self):
        order = self._make_order()
        self.assertNotEqual(order.name, 'New')
        self.assertIn('FO/', order.name)

    def test_order_total_computed_from_lines(self):
        order = self._make_order()
        self._add_line(order, self.product_a, 2, 8000.0)   # 16 000
        self._add_line(order, self.product_b, 1, 18000.0)  # 18 000
        self.assertAlmostEqual(order.total_amount, 34000.0, places=2)

    def test_line_subtotal_is_quantity_times_price(self):
        order = self._make_order()
        line = self._add_line(order, self.product_a, 3, 8000.0)
        self.assertAlmostEqual(line.subtotal, 24000.0, places=2)

    def test_confirm_empty_order_raises_user_error(self):
        order = self._make_order()
        with self.assertRaises(UserError):
            order.action_confirm()

    def test_confirm_order_with_lines_succeeds(self):
        order = self._make_order()
        self._add_line(order, self.product_a, 1, 8000.0)
        order.action_confirm()
        self.assertEqual(order.state, 'confirmed')

    def test_order_state_progression(self):
        order = self._make_order()
        self._add_line(order, self.product_a, 1, 8000.0)
        self.assertEqual(order.state, 'draft')

        order.action_confirm()
        self.assertEqual(order.state, 'confirmed')

        order.action_deliver()
        self.assertEqual(order.state, 'delivered')

        order.payment_ref = 'MOMO-2024-00001'
        order.action_mark_paid()
        self.assertEqual(order.state, 'paid')

    def test_mark_paid_without_payment_ref_raises(self):
        order = self._make_order()
        self._add_line(order, self.product_a, 1, 8000.0)
        order.action_confirm()
        order.action_deliver()
        with self.assertRaises(UserError):
            order.action_mark_paid()  # no payment_ref set

    def test_district_denormalised_from_farmer(self):
        order = self._make_order()
        self.assertEqual(order.district, self.farmer.district)
