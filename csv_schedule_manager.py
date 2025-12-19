#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import csv
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import re

class CSVScheduleManager:
    """CSV-based Appointment Manager - Intuitive Monthly Calendar Format"""

    def __init__(self, data_dir="csv_schedules"):
        self.data_dir = data_dir
        self.available_times = [f"{hour:02d}:00" for hour in range(9, 17)]  # 9:00-16:00
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """Ensure data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _get_csv_file_path(self, doctor_name: str, year_month: str) -> str:
        """Get doctor's monthly CSV file path"""
        clean_doctor_name = re.sub(r'[^\w\u4e00-\u9fa5]', '_', doctor_name)
        filename = f"{clean_doctor_name}_{year_month}.csv"
        return os.path.join(self.data_dir, filename)

    def _parse_datetime(self, appointment_time: str) -> Optional[datetime]:
        """Parse appointment time string"""
        try:
            formats = [
                "%Y-%m-%d %H:%M",
                "%Y/%m/%d %H:%M",
                "%Y-%m-%d",      # Date only format
                "%m-%d %H:%M",
                "%m/%d %H:%M"
            ]

            for fmt in formats:
                try:
                    dt = datetime.strptime(appointment_time, fmt)
                    if fmt.startswith("%m"):
                        dt = dt.replace(year=datetime.now().year)
                    return dt
                except ValueError:
                    continue

            return None
        except Exception:
            return None

    def _get_year_month(self, appointment_time: str) -> Optional[str]:
        """Get year-month string from appointment time"""
        dt = self._parse_datetime(appointment_time)
        if dt:
            return dt.strftime("%Y-%m")
        return None

    def _get_date_key(self, appointment_time: str) -> Optional[str]:
        """获取日期键 YYYY-MM-DD"""
        dt = self._parse_datetime(appointment_time)
        if dt:
            return dt.strftime("%Y-%m-%d")
        return None

    def _normalize_time(self, appointment_time: str) -> Optional[str]:
        """标准化时间为 HH:MM 格式"""
        dt = self._parse_datetime(appointment_time)
        if dt:
            return dt.strftime("%H:%M")
        return None

    def _init_monthly_csv(self, doctor_name: str, year_month: str) -> bool:
        """初始化月度CSV文件"""
        file_path = self._get_csv_file_path(doctor_name, year_month)

        if os.path.exists(file_path):
            return True  # 文件已存在

        try:
            # 获取该月的第一天和最后一天
            first_day = datetime.strptime(f"{year_month}-01", "%Y-%m-%d")
            if first_day.month == 12:
                last_day = datetime(first_day.year + 1, 1, 1) - timedelta(days=1)
            else:
                last_day = datetime(first_day.year, first_day.month + 1, 1) - timedelta(days=1)

            # 创建CSV文件
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['Date', 'Weekday'] + self.available_times
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                # 填充该月所有日期
                current_day = first_day
                weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

                while current_day <= last_day:
                    row = {
                        'Date': current_day.strftime("%Y-%m-%d"),
                        'Weekday': weekdays[current_day.weekday()]
                    }

                    # 初始化所有时间段为空
                    for time_slot in self.available_times:
                        row[time_slot] = ''

                    writer.writerow(row)
                    current_day += timedelta(days=1)

            return True

        except Exception as e:
            print(f"Failed to initialize CSV file: {e}")
            return False

    def _load_monthly_schedule(self, doctor_name: str, year_month: str) -> pd.DataFrame:
        """加载月度排班表"""
        file_path = self._get_csv_file_path(doctor_name, year_month)

        if not os.path.exists(file_path):
            if not self._init_monthly_csv(doctor_name, year_month):
                return pd.DataFrame()

        try:
            # 使用pandas读取CSV，指定数据类型避免警告
            df = pd.read_csv(file_path, encoding='utf-8-sig', dtype={
                'Date': str,
                'Weekday': str,
                **{time_slot: str for time_slot in self.available_times}
            })
            return df
        except Exception as e:
            print(f"Failed to load CSV file: {e}")
            return pd.DataFrame()

    def _save_monthly_schedule(self, doctor_name: str, year_month: str, df: pd.DataFrame) -> bool:
        """保存月度排班表"""
        file_path = self._get_csv_file_path(doctor_name, year_month)

        try:
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            return True
        except Exception as e:
            print(f"Failed to save CSV file: {e}")
            return False

    def check_time_availability(self, doctor_name: str, appointment_time: str) -> Tuple[bool, str]:
        """检查医生在指定时间是否可预约"""
        dt = self._parse_datetime(appointment_time)
        if not dt:
            return False, "Invalid time format"

        normalized_time = dt.strftime("%H:%M")
        date_key = dt.strftime("%Y-%m-%d")
        year_month = dt.strftime("%Y-%m")

        # 检查是否在可预约时间段内
        if normalized_time not in self.available_times:
            return False, "Selected time is not within working hours"

        # 加载CSV文件检查
        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return False, "Cannot load schedule"

        # 查找对应日期的行
        date_rows = df[df['Date'] == date_key]
        if date_rows.empty:
            return False, "Date not in schedule range"

        # 检查该时间段是否已被预约
        row = date_rows.iloc[0]
        if pd.notna(row[normalized_time]) and str(row[normalized_time]).strip():
            return False, "This time slot is already booked, please select another time"

        return True, "This time slot is available"

    def add_appointment(self, appointment_data: Dict) -> Tuple[bool, str]:
        """添加预约到CSV文件"""
        doctor_name = appointment_data.get('doctor')
        appointment_time = appointment_data.get('appointment_time')

        if not doctor_name or not appointment_time:
            return False, "医生姓名和预约时间不能为空"

        # 检查时间可用性
        is_available, message = self.check_time_availability(doctor_name, appointment_time)
        if not is_available:
            return False, message

        dt = self._parse_datetime(appointment_time)
        if not dt:
            return False, "时间解析失败"

        normalized_time = dt.strftime("%H:%M")
        date_key = dt.strftime("%Y-%m-%d")
        year_month = dt.strftime("%Y-%m")

        # 生成预约ID
        appointment_id = f"A{dt.strftime('%m%d')}{dt.hour:02d}"

        # 创建预约信息字符串（包含预约ID）
        appointment_info = f"{appointment_id}:{appointment_data.get('name', '')}({appointment_data.get('phone', '')})"

        # 加载并更新CSV
        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return False, "Cannot load schedule"

        # 找到对应日期的行并更新
        date_index = df[df['Date'] == date_key].index
        if len(date_index) == 0:
            return False, "Date not in schedule range"

        row_index = date_index[0]
        df.at[row_index, normalized_time] = appointment_info

        # 保存更新后的CSV
        if self._save_monthly_schedule(doctor_name, year_month, df):
            return True, appointment_id
        else:
            return False, "保存预约失败"

    def get_doctor_daily_schedule(self, doctor_name: str, date: str) -> Dict:
        """获取医生某日的预约安排"""
        dt = self._parse_datetime(date)
        if not dt:
            return {}

        date_key = dt.strftime("%Y-%m-%d")
        year_month = dt.strftime("%Y-%m")

        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return {}

        # 找到对应日期的行
        date_rows = df[df['Date'] == date_key]
        if date_rows.empty:
            return {}

        row = date_rows.iloc[0]
        schedule = {}

        for time_slot in self.available_times:
            appointment_info = str(row[time_slot]).strip()
            if appointment_info and appointment_info != 'nan':
                # 解析预约信息格式: 预约ID:姓名(电话)
                appointment_id = None
                name = ''
                phone = ''

                if ':' in appointment_info:
                    # 新格式：预约ID:姓名(电话)
                    parts = appointment_info.split(':', 1)
                    appointment_id = parts[0].strip()
                    patient_info = parts[1].strip()

                    if '(' in patient_info and patient_info.endswith(')'):
                        name = patient_info.split('(')[0]
                        phone = patient_info.split('(')[1][:-1]
                    else:
                        name = patient_info
                        phone = ''
                elif '(' in appointment_info and appointment_info.endswith(')'):
                    # 旧格式兼容：姓名(电话)
                    name = appointment_info.split('(')[0]
                    phone = appointment_info.split('(')[1][:-1]
                    # 生成兼容的预约ID
                    appointment_id = f"A{dt.strftime('%m%d')}{time_slot[:2]}"
                else:
                    # 纯姓名
                    name = appointment_info
                    phone = ''
                    appointment_id = f"A{dt.strftime('%m%d')}{time_slot[:2]}"

                schedule[time_slot] = {
                    'status': 'booked',
                    'appointment': {
                        'patient_name': name,
                        'patient_phone': phone,
                        'appointment_id': appointment_id
                    }
                }
            else:
                schedule[time_slot] = {
                    'status': 'available',
                    'appointment': None
                }

        return schedule

    def get_available_times(self, doctor_name: str, date: str) -> List[str]:
        """获取医生某日的可用时间段"""
        schedule = self.get_doctor_daily_schedule(doctor_name, date)
        if not schedule:
            return []

        return [time for time, info in schedule.items() if info['status'] == 'available']

    def cancel_appointment(self, doctor_name: str, appointment_time: str) -> Tuple[bool, str]:
        """取消预约"""
        dt = self._parse_datetime(appointment_time)
        if not dt:
            return False, "时间格式错误"

        normalized_time = dt.strftime("%H:%M")
        date_key = dt.strftime("%Y-%m-%d")
        year_month = dt.strftime("%Y-%m")

        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return False, "Cannot load schedule"

        date_index = df[df['Date'] == date_key].index
        if len(date_index) == 0:
            return False, "Appointment not found for this time slot"

        row_index = date_index[0]
        old_value = df.at[row_index, normalized_time]

        if pd.isna(old_value) or str(old_value).strip() == '':
            return False, "该时间段未被预约"

        # 清空该时间段
        df.at[row_index, normalized_time] = ''
        appointment_info = str(old_value).strip()

        if self._save_monthly_schedule(doctor_name, year_month, df):
            return True, f"已取消预约：{appointment_info}"
        else:
            return False, "取消失败，请重试"

    def get_monthly_overview(self, doctor_name: str, year_month: str) -> str:
        """获取月度预约概览文本"""
        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return "无法加载月度排班表"

        overview = f"\n{doctor_name} {year_month} 月度预约概览\n"
        overview += "=" * 60 + "\n"

        # 统计每天的预约数量
        df['预约数'] = 0
        for time_slot in self.available_times:
            df['预约数'] += df[time_slot].notna() & (df[time_slot] != '')

        # 显示月度统计
        total_appointments = df['预约数'].sum()
        total_days = len(df)
        busy_days = (df['预约数'] > 0).sum()

        overview += f"总预约数: {total_appointments}\n"
        overview += f"总天数: {total_days}\n"
        overview += f"有预约的天数: {busy_days}\n"
        overview += f"平均每日预约: {total_appointments/total_days:.1f}\n\n"

        # 显示繁忙时段
        time_stats = {}
        for time_slot in self.available_times:
            count = df[time_slot].notna().sum()
            if count > 0:
                time_stats[time_slot] = count

        if time_stats:
            overview += "时间段预约统计:\n"
            for time_slot, count in sorted(time_stats.items(), key=lambda x: x[1], reverse=True):
                overview += f"  {time_slot}: {count}次预约\n"

        return overview

    def export_schedule_to_excel(self, doctor_name: str, year_month: str, excel_path: str = None) -> bool:
        """导出排班表为Excel文件"""
        df = self._load_monthly_schedule(doctor_name, year_month)
        if df.empty:
            return False

        if not excel_path:
            excel_path = os.path.join(self.data_dir, f"{doctor_name}_{year_month}.xlsx")

        try:
            # 使用pandas导出Excel
            df.to_excel(excel_path, index=False, engine='openpyxl')
            return True
        except Exception as e:
            print(f"导出Excel失败: {e}")
            return False

def demo_csv_format():
    """演示CSV格式的效果"""
    print("CSV格式预约排班表示例")
    print("=" * 50)

    manager = CSVScheduleManager()

    # 创建示例预约
    appointments = [
        {
            'name': '张三',
            'phone': '13800138000',
            'doctor': '李医生',
            'appointment_time': '2024-12-15 10:00'
        },
        {
            'name': '李四',
            'phone': '13900139000',
            'doctor': '李医生',
            'appointment_time': '2024-12-15 14:00'
        },
        {
            'name': '王五',
            'phone': '13700137000',
            'doctor': '李医生',
            'appointment_time': '2024-12-16 09:00'
        }
    ]

    for apt in appointments:
        success, result = manager.add_appointment(apt)
        print(f"添加预约 {apt['name']}: {'成功' if success else '失败'}")

    # 显示月度概览
    overview = manager.get_monthly_overview('李医生', '2024-12')
    print(overview)

    # 显示具体某日的安排
    schedule = manager.get_doctor_daily_schedule('李医生', '2024-12-15')
    print("12月15日预约安排:")
    for time, info in schedule.items():
        if info['status'] == 'booked':
            apt = info['appointment']
            print(f"  {time}: 已预约 - {apt['patient_name']}({apt['patient_phone']})")
        else:
            print(f"  {time}: 空闲")

if __name__ == "__main__":
    demo_csv_format()