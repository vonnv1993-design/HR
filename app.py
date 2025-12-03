import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from io import BytesIO
import json

# ==================== CẤU HÌNH TRANG ====================
st.set_page_config(
    page_title="Quản lý Quỹ Lương - Ban Chuyển Đổi Số",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 1.5rem;
        background-color: #f0f2f6;
        border-radius: 5px;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.5rem;
        color: #667eea;
        font-weight: bold;
    }
    .dataframe {
        font-size: 0.9rem;
    }
    .stAlert {
        background-color: #f0f7ff;
        border-left: 4px solid #667eea;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== CLASS QUẢN LÝ DỮ LIỆU ====================

class QuanLyQuyLuong:
    def __init__(self):
        self.load_data()
    
    def load_data(self):
        """Load dữ liệu mẫu"""
        # Danh mục bậc lương
        self.danh_muc_luong = pd.DataFrame({
            'MaBacLuong': ['TB_B1', 'TB_B2', 'PB_B1', 'PB_B2', 'TP_B1', 'TP_B2', 
                          'PP_B1', 'PP_B2', 'CV_M5', 'CV_M4B1', 'CV_M4B2', 
                          'CV_M3B1', 'CV_M3B2', 'CV_M2B1', 'CV_M2B2', 'CV_M1B1', 'CV_M1B2'],
            'ChucDanh': ['Trưởng Ban', 'Trưởng Ban', 'Phó Ban', 'Phó Ban',
                        'Trưởng phòng', 'Trưởng phòng', 'Phó phòng', 'Phó phòng',
                        'Chuyên viên', 'Chuyên viên', 'Chuyên viên',
                        'Chuyên viên', 'Chuyên viên', 'Chuyên viên', 'Chuyên viên',
                        'Chuyên viên', 'Chuyên viên'],
            'BacLuong': ['Bậc 1', 'Bậc 2', 'Bậc 1', 'Bậc 2', 'Bậc 1', 'Bậc 2',
                        'Bậc 1', 'Bậc 2', 'Mức 5', 'Mức 4-Bậc 1', 'Mức 4-Bậc 2',
                        'Mức 3-Bậc 1', 'Mức 3-Bậc 2', 'Mức 2-Bậc 1', 'Mức 2-Bậc 2',
                        'Mức 1-Bậc 1', 'Mức 1-Bậc 2'],
            'MucLuong': [35000000, 32000000, 28000000, 25000000, 22000000, 20000000,
                        18000000, 16000000, 15000000, 13500000, 12500000,
                        11500000, 10500000, 9500000, 8500000, 7500000, 6500000]
        })
        
        # Nhân viên
        self.nhan_vien = pd.DataFrame({
            'MaNV': ['NV001', 'NV002', 'NV003', 'NV004', 'NV005', 'NV006', 'NV007', 
                    'NV008', 'NV009', 'NV010', 'NV011', 'NV012', 'NV013', 'NV014',
                    'NV015', 'NV016', 'NV017', 'NV018', 'NV019', 'NV020'],
            'HoTen': ['Nguyễn Văn An', 'Trần Thị Bình', 'Lê Văn Cường', 'Phạm Thị Dung',
                     'Hoàng Văn Em', 'Vũ Thị Phương', 'Đỗ Văn Giang', 'Bùi Thị Hoa',
                     'Ngô Văn Inh', 'Đinh Thị Kim', 'Trương Văn Long', 'Lý Thị Mai',
                     'Phan Văn Nam', 'Võ Thị Oanh', 'Đặng Văn Phúc', 'Mai Thị Quỳnh',
                     'Hồ Văn Rồng', 'Tô Thị Sương', 'Lâm Văn Tài', 'Chu Thị Uyên'],
            'MaBacLuong': ['TB_B1', 'TB_B2', 'PB_B1', 'PB_B2', 'TP_B1', 'TP_B2', 'TP_B1',
                          'PP_B1', 'PP_B2', 'PP_B1', 'CV_M5', 'CV_M4B1', 'CV_M4B2',
                          'CV_M3B1', 'CV_M3B2', 'CV_M3B1', 'CV_M2B1', 'CV_M2B2',
                          'CV_M1B1', 'CV_M1B2'],
            'NgayVaoLam': pd.to_datetime(['2020-01-15', '2020-03-20', '2020-06-10', '2021-01-15',
                                         '2021-03-01', '2021-06-15', '2021-09-01', '2022-01-10',
                                         '2022-03-15', '2022-06-01', '2022-08-15', '2022-10-01',
                                         '2023-01-10', '2023-02-15', '2023-04-01', '2023-05-15',
                                         '2023-07-01', '2023-08-15', '2023-10-01', '2023-11-15']),
            'PhongBan': ['Ban Lãnh đạo', 'Ban Lãnh đạo', 'Ban Lãnh đạo', 'Ban Lãnh đạo',
                        'Phòng Công nghệ', 'Phòng Công nghệ', 'Phòng Dữ liệu',
                        'Phòng Công nghệ', 'Phòng Dữ liệu', 'Phòng Dữ liệu',
                        'Phòng Công nghệ', 'Phòng Công nghệ', 'Phòng Dữ liệu',
                        'Phòng Dữ liệu', 'Phòng Công nghệ', 'Phòng Dữ liệu',
                        'Phòng Công nghệ', 'Phòng Dữ liệu', 'Phòng Công nghệ', 'Phòng Dữ liệu'],
            'TrangThai': ['Đang làm việc'] * 20
        })
        
        # Merge thông tin
        self.nhan_vien = self.nhan_vien.merge(self.danh_muc_luong, on='MaBacLuong')
        
        # Tạo dữ liệu đánh giá
        self.tao_du_lieu_danh_gia()
        
        # Tính bảng lương
        self.tinh_bang_luong()
    
    def tao_du_lieu_danh_gia(self):
        """Tạo dữ liệu đánh giá 6 tháng"""
        danh_gia_list = []
        
        diem_thang = {
            '2024-07-01': [4,3,4,3,4,3,3,3,2,3,4,3,3,3,2,3,2,2,1,2],
            '2024-08-01': [4,4,3,3,3,3,4,3,3,3,4,3,3,3,3,3,2,2,2,2],
            '2024-09-01': [4,3,4,4,4,3,3,3,2,3,4,4,3,3,3,3,3,2,2,3],
            '2024-10-01': [4,4,4,3,4,4,4,3,3,3,4,3,3,4,3,3,3,3,2,3],
            '2024-11-01': [4,4,3,4,3,3,4,4,3,3,4,4,3,3,3,4,3,3,3,3],
            '2024-12-01': [4,4,4,4,4,4,4,3,3,4,4,4,4,3,3,3,3,3,2,3]
        }
        
        ty_le_map = {0: 0.0, 1: 0.25, 2: 0.50, 3: 0.75, 4: 1.00}
        
        for thang, diem_list in diem_thang.items():
            for idx, ma_nv in enumerate(self.nhan_vien['MaNV']):
                diem = diem_list[idx]
                danh_gia_list.append({
                    'MaNV': ma_nv,
                    'ThangDanhGia': thang,
                    'DiemHieuQua': diem,
                    'TyLeHieuQua': ty_le_map[diem]
                })
        
        self.danh_gia = pd.DataFrame(danh_gia_list)
        self.danh_gia['ThangDanhGia'] = pd.to_datetime(self.danh_gia['ThangDanhGia'])
    
    def tinh_bang_luong(self):
        """Tính bảng lương"""
        bang_luong_list = []
        
        for thang in self.danh_gia['ThangDanhGia'].unique():
            dg_thang = self.danh_gia[self.danh_gia['ThangDanhGia'] == thang]
            
            for _, nv in self.nhan_vien.iterrows():
                dg_nv = dg_thang[dg_thang['MaNV'] == nv['MaNV']]
                
                if not dg_nv.empty:
                    luong_co_ban = nv['MucLuong']
                    diem_hieu_qua = dg_nv.iloc[0]['DiemHieuQua']
                    ty_le_hieu_qua = dg_nv.iloc[0]['TyLeHieuQua']
                    luong_hieu_qua = luong_co_ban * ty_le_hieu_qua
                    tong_luong = luong_co_ban + luong_hieu_qua
                    
                    bang_luong_list.append({
                        'MaNV': nv['MaNV'],
                        'HoTen': nv['HoTen'],
                        'ChucDanh': nv['ChucDanh'],
                        'BacLuong': nv['BacLuong'],
                        'PhongBan': nv['PhongBan'],
                        'ThangLuong': thang,
                        'LuongCoBan': luong_co_ban,
                        'DiemHieuQua': diem_hieu_qua,
                        'TyLeHieuQua': ty_le_hieu_qua,
                        'LuongHieuQua': luong_hieu_qua,
                        'TongLuong': tong_luong
                    })
        
        self.bang_luong = pd.DataFrame(bang_luong_list)
        self.bang_luong['ThangLuong'] = pd.to_datetime(self.bang_luong['ThangLuong'])
    
    def tinh_quy_luong_thang(self):
        """Tính tổng quỹ lương theo tháng"""
        quy_thang = self.bang_luong.groupby('ThangLuong').agg({
            'LuongCoBan': 'sum',
            
