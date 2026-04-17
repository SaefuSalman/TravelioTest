from odoo import models, fields, api
from datetime import timedelta

class RequestBookingWizard(models.TransientModel):
    _name = 'travelio.booking.request.wizard'
    _description = 'Request booking Wizard'

    customer_id = fields.Many2one('res.partner', required=True)
    unit_id = fields.Many2one('travelio.apartment.unit', required=True)
    checkin_date = fields.Date(required=True)
    checkout_date = fields.Date(required=True)

    def action_submit(self):
        self.ensure_one()

        if self.checkin_date >= self.checkout_date:
            raise models.ValidationError('Check-in harus sebelum check-out')

        booking = self.env['travelio.apartment.booking']

        conflict = booking.search([
            ('unit_id', '=', self.unit_id.id),
            ('state', 'in', ['hold', 'confirmed']),
            ('checkin_date', '<', self.checkout_date),
            ('checkout_date', '>', self.checkin_date),
        ], limit=1)

        if conflict:
            self.env['travelio.apartment.waitlist'].create({
                'customer_id': self.customer_id.id,
                'unit_id': self.unit_id.id,
                'checkin_date': self.checkin_date,
                'checkout_date': self.checkout_date,
            })
        else:
            booking.create({
                'customer_id': self.customer_id.id,
                'unit_id': self.unit_id.id,
                'checkin_date': self.checkin_date,
                'checkout_date': self.checkout_date,
                'state': 'hold',
                'hold_expired_at': fields.Datetime.now() + timedelta(minutes=30)
            })