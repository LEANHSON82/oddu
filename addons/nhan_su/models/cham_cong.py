from odoo import models, fields, api
from datetime import datetime, time


class ChamCong(models.Model):
    _name = 'nhan_su.cham_cong'
    _description = 'Chấm công'

    nhan_vien_id = fields.Many2one('nhan_su.nhan_vien', string='Nhân viên', required=True)
    ngay = fields.Date(string='Ngày', required=True, default=fields.Date.context_today)
    gio_vao = fields.Datetime(string='Giờ vào', required=True)
    gio_ra = fields.Datetime(string='Giờ ra', required=True)
    tong_gio = fields.Float(string='Tổng giờ', compute='_compute_tong_gio', store=True)
    cong = fields.Float(string='Công', compute='_compute_cong', store=True)
    ot_gio = fields.Float(string='OT (giờ)', compute='_compute_ot', store=True)
    di_muon_phut = fields.Integer(string='Đi muộn (phút)', compute='_compute_late_early', store=True)
    ve_som_phut = fields.Integer(string='Về sớm (phút)', compute='_compute_late_early', store=True)
    phat = fields.Float(string='Phạt', compute='_compute_phat', store=True)

    @api.depends('gio_vao', 'gio_ra')
    def _compute_tong_gio(self):
        for r in self:
            if r.gio_vao and r.gio_ra and r.gio_ra > r.gio_vao:
                delta = r.gio_ra - r.gio_vao
                r.tong_gio = delta.total_seconds() / 3600.0
            else:
                r.tong_gio = 0.0

    @api.depends('tong_gio')
    def _compute_cong(self):
        for r in self:
            r.cong = 1.0 if r.tong_gio >= 8.0 else 0.0

    @api.depends('tong_gio')
    def _compute_ot(self):
        for r in self:
            r.ot_gio = r.tong_gio - 8.0 if r.tong_gio > 8.0 else 0.0

    @api.depends('gio_vao', 'gio_ra')
    def _compute_late_early(self):
        for r in self:
            late = 0
            early = 0
            if r.gio_vao:
                base_in = datetime.combine(r.gio_vao.date(), time(8, 0))
                if r.gio_vao > base_in:
                    late = int((r.gio_vao - base_in).total_seconds() // 60)
            if r.gio_ra:
                base_out = datetime.combine(r.gio_ra.date(), time(17, 0))
                if r.gio_ra < base_out:
                    early = int((base_out - r.gio_ra).total_seconds() // 60)
            r.di_muon_phut = late
            r.ve_som_phut = early

    @api.depends('di_muon_phut', 've_som_phut', 'nhan_vien_id.phat_tre_ve_som')
    def _compute_phat(self):
        for r in self:
            rate = r.nhan_vien_id.phat_tre_ve_som or 0.0
            total_hours = (r.di_muon_phut + r.ve_som_phut) / 60.0
            r.phat = total_hours * rate
