from odoo import models, fields, api
from datetime import date


class TinhLuong(models.Model):
    _name = 'nhan_su.tinh_luong'
    _description = 'Tính lương'

    nhan_vien_id = fields.Many2one('nhan_su.nhan_vien', string='Nhân viên', required=True)
    thang = fields.Integer(string='Tháng', required=True, default=lambda self: fields.Date.today().month)
    nam = fields.Integer(string='Năm', required=True, default=lambda self: fields.Date.today().year)
    so_cong = fields.Float(string='Số công', compute='_compute_tong_hop', store=True)
    tong_phat = fields.Float(string='Tổng phạt', compute='_compute_tong_hop', store=True)
    tong_ot_gio = fields.Float(string='Tổng OT (giờ)', compute='_compute_tong_hop', store=True)
    tong_ot_tien = fields.Float(string='Tiền OT', compute='_compute_tong_hop', store=True)
    luong_ngay = fields.Float(string='Lương ngày', compute='_compute_tong_hop', store=True)
    luong_co_ban = fields.Float(string='Lương cơ bản', compute='_compute_tong_hop', store=True)
    phu_cap = fields.Float(string='Phụ cấp', compute='_compute_tong_hop', store=True)
    thuong = fields.Float(string='Thưởng', compute='_compute_tong_hop', store=True)
    tong_luong = fields.Float(string='Tổng lương', compute='_compute_tong_hop', store=True)

    @api.depends('nhan_vien_id', 'thang', 'nam')
    def _compute_tong_hop(self):
        for r in self:
            r.so_cong = 0.0
            r.tong_phat = 0.0
            r.tong_ot_gio = 0.0
            r.tong_ot_tien = 0.0
            r.luong_ngay = r.nhan_vien_id.luong_co_ban or 0.0
            r.luong_co_ban = 0.0
            r.phu_cap = r.nhan_vien_id.phu_cap or 0.0
            r.thuong = r.nhan_vien_id.thuong or 0.0
            r.tong_luong = 0.0

            if not r.nhan_vien_id or not r.thang or not r.nam:
                continue

            ngay_bat_dau = date(r.nam, r.thang, 1)
            if r.thang == 12:
                ngay_ket_thuc = date(r.nam + 1, 1, 1)
            else:
                ngay_ket_thuc = date(r.nam, r.thang + 1, 1)

            cham_cong = self.env['nhan_su.cham_cong'].search([
                ('nhan_vien_id', '=', r.nhan_vien_id.id),
                ('ngay', '>=', ngay_bat_dau),
                ('ngay', '<', ngay_ket_thuc),
            ])

            r.so_cong = sum(cham_cong.mapped('cong'))
            r.tong_phat = sum(cham_cong.mapped('phat'))
            r.tong_ot_gio = sum(cham_cong.mapped('ot_gio'))

            ot_rate_1 = r.nhan_vien_id.ot_rate_1 or 0.0
            ot_rate_2 = r.nhan_vien_id.ot_rate_2 or 0.0
            if r.tong_ot_gio <= 1.0:
                r.tong_ot_tien = r.tong_ot_gio * ot_rate_1
            else:
                r.tong_ot_tien = (1.0 * ot_rate_1) + ((r.tong_ot_gio - 1.0) * ot_rate_2)

            r.luong_co_ban = r.luong_ngay * r.so_cong
            r.tong_luong = r.luong_co_ban + r.phu_cap + r.thuong + r.tong_ot_tien - r.tong_phat
