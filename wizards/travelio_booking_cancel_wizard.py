from odoo import models, fields, api
from datetime import timedelta


class TravelioBookingCancelWizard(models.TransientModel):
    _name = 'travelio.booking.cancel.wizard'
    _description = 'Cancel Booking Wizard'

    booking_id = fields.Many2one('travelio.apartment.booking', required=True)
    cancel_reason = fields.Text(required=True)

    def action_confirm_cancel(self):
        self.ensure_one()

        self.booking_id.write({
            'state': 'cancelled',
            'cancel_reason': self.cancel_reason
        })