from odoo import models, fields, api


class NhanVien(models.Model):
    _name = 'nhan_su.nhan_vien'
    _description = 'Bảng chứa thông tin nhân viên'
    _rec_name = 'ten'

    ten = fields.Char("Họ tên", required=True)
    ma_dinh_danh = fields.Char("Mã định danh", required=True)
    ngay_sinh = fields.Date("Ngày sinh")
    que_quan = fields.Char("Quê quán")
    email = fields.Char("Email")
    so_dien_thoai = fields.Char("Số điện thoại")
    luong_co_ban = fields.Float("Lương cơ bản (ngày)", default=0.0)
    phu_cap = fields.Float("Phụ cấp", default=0.0)
    thuong = fields.Float("Thưởng", default=0.0)
    phat_tre_ve_som = fields.Float("Phạt đi muộn/về sớm", default=0.0)
    ot_rate_1 = fields.Float("OT 1 tiếng đầu", default=0.0)
    ot_rate_2 = fields.Float("OT từ tiếng 2", default=0.0)
