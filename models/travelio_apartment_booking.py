from odoo import fields, api, models 
from odoo.exceptions import ValidationError
from datetime import timedelta


class TravelioApartmentBooking(models.Model):
    _name = 'travelio.apartment.booking'

    name = fields.Char('Name')
    customer_id = fields.Many2one('res.partner', string='Pemesanan')
    unit_id = fields.Many2one('travelio.apartment.unit', string='Unit Target')
    checkin_date = fields.Date('Tanggal Mulai')
    checkout_date = fields.Date('Tanggal Akhir')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('hold', 'Hold'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ], string='state', default='draft')
    hold_expired_at = fields.Datetime('Deadline hold')
    cancel_reason = fields.Text('Alasan Cancel')

    def action_draft(self):
        self.state = 'draft'
    
    def action_hold(self):
        self.state = 'hold'
    
    def action_confirm(self):
        self.state = 'confirmed'
    
    def action_cancel(self):
        self.state = 'cancelled'
        return self.action_open_cancel_wizard()
    
    def action_expire(self):
        self.state = 'expired'

    @api.constrains('checkin_date', 'checkout_date')
    def _constrains_checkin_checkout(self):
        for record in self:
            if record.checkin_date and record.checkout_date and record.checkin_date >= record.checkout_date:
                raise ValidationError('Tanggal check-in harus lebih awal dari tanggal check-out.')

    @api.constrains('unit_id', 'checkin_date', 'checkout_date', 'state')
    def _check_double_booking(self):
        for rec in self:
            if not rec.unit_id or not rec.checkin_date or not rec.checkout_date:
                continue

            if rec.state not in ['hold', 'confirmed']:
                continue

            domain = [
                ('id', '!=', rec.id),
                ('unit_id', '=', rec.unit_id.id),
                ('state', 'in', ['hold', 'confirmed']),
                ('checkin_date', '<', rec.checkout_date),
                ('checkout_date', '>', rec.checkin_date),
            ]

            conflict = self.search(domain, limit=1)

            if conflict:
                raise ValidationError(
                    f'Unit sudah dibooking pada periode tersebut.\n'
                    f'Conflict dengan booking: {conflict.name}'
                )

    @api.model_create_multi
    def create(self, vals_list):
        records = self.env['travelio.apartment.booking']

        for vals in vals_list:
            unit_id = vals.get('unit_id')
            checkin = vals.get('checkin_date')
            checkout = vals.get('checkout_date')

            conflict = self.search([
                ('unit_id', '=', unit_id),
                ('state', 'in', ['hold', 'confirmed']),
                ('checkin_date', '<', checkout),
                ('checkout_date', '>', checkin),
            ], limit=1)

            if conflict:
                self.env['travelio.apartment.waitlist'].create({
                    'customer_id': vals.get('customer_id'),
                    'unit_id': unit_id,
                    'checkin_date': checkin,
                    'checkout_date': checkout,
                })
                continue

            vals['name'] = self.env['ir.sequence'].next_by_code('travelio.apartment.booking') or 'New'
            vals['state'] = 'hold'
            vals['hold_expired_at'] = fields.Datetime.now() + timedelta(minutes=30)

            record = super(TravelioApartmentBooking, self).create(vals)
            records |= record

        return records
    
    def _cron_expire_hold_booking(self):
        now = fields.Datetime.now()

        records = self.search([
            ('state', '=', 'hold'),
            ('hold_expired_at', '<', now)
        ])

        for rec in records:
            rec.state = 'expired'
            self.env['travelio.apartment.waitlist']._promote_waitlist(rec.unit_id.id)

    def action_open_cancel_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cancel Booking',
            'res_model': 'travelio.booking.cancel.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_booking_id': self.id
            }
        }