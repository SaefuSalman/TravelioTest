from odoo import fields, api, models 


class TravelioApartmentUnit(models.Model):
    _name = 'travelio.apartment.unit'

    name = fields.Char('Name')
    building_name = fields.Char('Building Name')
    active = fields.Boolean('Active', default=True)

    _sql_constraints = [
        ("name_unique", "unique(name)", "Kode unit must be unique"),
    ]

    def action_request_booking(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Request Booking',
            'res_model': 'travelio.booking.request.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_unit_id': self.id
            }
        }
