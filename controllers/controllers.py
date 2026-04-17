# -*- coding: utf-8 -*-
# from odoo import http


# class TestTravelio(http.Controller):
#     @http.route('/test_travelio/test_travelio', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/test_travelio/test_travelio/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('test_travelio.listing', {
#             'root': '/test_travelio/test_travelio',
#             'objects': http.request.env['test_travelio.test_travelio'].search([]),
#         })

#     @http.route('/test_travelio/test_travelio/objects/<model("test_travelio.test_travelio"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('test_travelio.object', {
#             'object': obj
#         })

