from odoo import fields, api, models 
from odoo.exceptions import ValidationError
from datetime import timedelta


class TravelioApartmentWaitlist(models.Model):
    _name = 'travelio.apartment.waitlist'

    name = fields.Char('Name')
    customer_id = fields.Many2one('res.partner', string='Pemesanan')
    unit_id = fields.Many2one('travelio.apartment.unit', string='Unit Target')
    checkin_date = fields.Date('Tanggal Mulai')
    checkout_date = fields.Date('Tanggal Akhir')
    requested_at = fields.Datetime(default=fields.Datetime.now)
    state = fields.Selection([
        ('waiting', 'Waiting'),
        ('promoted', 'Promoted'),
        ('cancelled', 'Cancelled'),
    ], string='state', default='waiting')
    promoted_booking_id = fields.Many2one('travelio.apartment.booking', string='Link booking hasil promote')

    @api.constrains('checkin_date', 'checkout_date')
    def _constrains_checkin_checkout(self):
        for record in self:
            if record.checkin_date and record.checkout_date and record.checkin_date >= record.checkout_date:
                raise ValidationError('Tanggal check-in harus lebih awal dari tanggal check-out.')
    
    def _promote_waitlist(self, unit_id):
        booking = self.env['travelio.apartment.booking']
        waitlist = self.env['travelio.apartment.waitlist']

        waitlists = waitlist.search([
            ('unit_id', '=', unit_id),
            ('state', '=', 'waiting'),
        ], order='requested_at ASC')

        for wait in waitlists:

            conflict = booking.search([
                ('unit_id', '=', unit_id),
                ('state', 'in', ['hold', 'confirmed']),
                ('checkin_date', '<', wait.checkout_date),
                ('checkout_date', '>', wait.checkin_date),
            ], limit=1)

            if conflict:
                continue

            new_booking = booking.create({
                'customer_id': wait.customer_id.id,
                'unit_id': unit_id,
                'checkin_date': wait.checkin_date,
                'checkout_date': wait.checkout_date,
                'state': 'hold',
                'hold_expired_at': fields.Datetime.now() + timedelta(minutes=30)
            })

            wait.write({
                'state': 'promoted',
                'promoted_booking_id': new_booking.id
            })
            break

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancelled'
            rec._promote_waitlist(rec.unit_id.id)
    
    @api.model
    def create(self, vals):
        if 'name' not in vals or not vals['name']:
            vals['name'] = self.env['ir.sequence'].next_by_code('travelio.apartment.waitlist') or 'New Waitlist'
        return super(TravelioApartmentWaitlist, self).create(vals)