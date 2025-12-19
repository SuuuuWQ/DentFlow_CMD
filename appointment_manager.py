import json
import os
from datetime import datetime
from csv_schedule_manager import CSVScheduleManager

class AppointmentManager:
    def __init__(self, file_path="appointments.json", use_csv_format=True):
        self.file_path = file_path
        self.use_csv_format = use_csv_format

        if use_csv_format:
            self.doctor_manager = CSVScheduleManager()
        else:
            from doctor_schedule_manager import DoctorAppointmentManager
            self.doctor_manager = DoctorAppointmentManager()

        self.load_appointments()

    def load_appointments(self):
        """从文件加载预约数据"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.appointments = json.load(f)
            else:
                self.appointments = []
        except Exception as e:
            print(f"加载预约数据时出错：{e}")
            self.appointments = []

    def save_appointments(self):
        """保存预约数据到文件"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.appointments, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存预约数据时出错：{e}")
            return False

    def add_appointment(self, appointment_data):
        """添加新的预约"""
        # 首先检查医生时间冲突
        success, result = self.doctor_manager.add_appointment(appointment_data)

        if not success:
            # 时间冲突，返回失败
            return None

        # 时间可用，添加到总体预约记录
        appointment_id = result  # 从医生管理器获得的预约ID

        new_appointment = {
            "id": len(self.appointments) + 1,
            "appointment_id": appointment_id,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            **appointment_data
        }

        self.appointments.append(new_appointment)

        if self.save_appointments():
            return new_appointment
        else:
            # 如果保存失败，需要从医生管理器中删除预约
            self.doctor_manager.cancel_appointment(
                appointment_data['doctor'],
                appointment_data['appointment_time']
            )
            # 回滚总体预约记录
            self.appointments.pop()
            return None

    def check_availability(self, doctor_name, appointment_time):
        """检查医生在指定时间是否可预约"""
        return self.doctor_manager.check_time_availability(doctor_name, appointment_time)

    def get_available_times(self, doctor_name, date):
        """获取医生某日的可用时间段"""
        return self.doctor_manager.get_available_times(doctor_name, date)

    def get_doctor_schedule(self, doctor_name, date):
        """获取医生某日的完整预约安排"""
        return self.doctor_manager.get_doctor_daily_schedule(doctor_name, date)

    def get_all_appointments(self):
        """获取所有预约"""
        return self.appointments

    def find_appointment_by_phone(self, phone):
        """根据电话查找预约"""
        for appointment in self.appointments:
            if appointment.get("phone") == phone:
                return appointment
        return None

    def find_appointments_by_phone(self, phone):
        """根据电话查找所有预约（支持多个预约）"""
        return [appointment for appointment in self.appointments if appointment.get("phone") == phone]

    def find_appointment_by_id(self, appointment_id):
        """根据预约ID查找预约"""
        for appointment in self.appointments:
            if appointment.get("appointment_id") == appointment_id:
                return appointment
        return None

    def find_appointments_by_name(self, name):
        """根据姓名查找所有预约（从JSON文件）"""
        return [appointment for appointment in self.appointments if appointment.get("name") == name]

    def find_appointments_from_csv_by_name(self, name):
        """从CSV排班文件中根据姓名查找所有预约"""
        all_appointments = []

        # 获取当前年月
        from datetime import datetime
        current_month = datetime.now().strftime("%Y-%m")

        # 扫描所有医生的CSV文件
        import os
        import re
        import pandas as pd

        if hasattr(self.doctor_manager, 'data_dir'):
            data_dir = self.doctor_manager.data_dir
        else:
            data_dir = "csv_schedules"

        if not os.path.exists(data_dir):
            return []

        # 遍历所有CSV文件
        for csv_file in os.listdir(data_dir):
            if csv_file.endswith('.csv'):
                try:
                    # 提取医生姓名
                    doctor_name = re.sub(r'_\d{4}-\d{2}\.csv$', '', csv_file)
                    doctor_name = doctor_name.replace('_', ' ')

                    csv_path = os.path.join(data_dir, csv_file)
                    df = pd.read_csv(csv_path, encoding='utf-8-sig')

                    # 扫描每一天的时间段
                    for _, row in df.iterrows():
                        # 兼容中英文列名
                        date_str = row.get('日期', '') or row.get('Date', '')
                        if not date_str or pd.isna(date_str):
                            continue

                        for time_slot in self.doctor_manager.available_times:
                            appointment_info = str(row.get(time_slot, '')).strip()

                            if appointment_info and appointment_info != 'nan':
                                # 解析预约信息
                                appointment_id = None
                                patient_name = ''
                                patient_phone = ''

                                if ':' in appointment_info:
                                    # 新格式：预约ID:姓名(电话)
                                    parts = appointment_info.split(':', 1)
                                    appointment_id = parts[0].strip()
                                    patient_info = parts[1].strip()

                                    if '(' in patient_info and patient_info.endswith(')'):
                                        patient_name = patient_info.split('(')[0].strip()
                                        patient_phone = patient_info.split('(')[1][:-1]
                                    else:
                                        patient_name = patient_info.strip()
                                        patient_phone = ''
                                elif '(' in appointment_info and appointment_info.endswith(')'):
                                    # 旧格式：姓名(电话)
                                    patient_name = appointment_info.split('(')[0].strip()
                                    patient_phone = appointment_info.split('(')[1][:-1]
                                    appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"
                                else:
                                    # 纯姓名
                                    patient_name = appointment_info.strip()
                                    patient_phone = ''
                                    appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"

                                # 如果姓名匹配，添加到结果中
                                if patient_name == name:
                                    appointment_data = {
                                        'appointment_id': appointment_id,
                                        'name': patient_name,
                                        'phone': patient_phone,
                                        'doctor': doctor_name,
                                        'appointment_time': f"{date_str} {time_slot}",
                                        'created_at': 'CSV数据'  # CSV中没有创建时间信息
                                    }
                                    all_appointments.append(appointment_data)
                                
                except Exception as e:
                    print(f"读取CSV文件 {csv_file} 时出错: {e}")
                    continue

        return all_appointments

    def find_appointments_from_csv_by_phone(self, phone):
        """从CSV排班文件中根据电话查找所有预约"""
        all_appointments = []

        # 获取当前年月
        from datetime import datetime
        current_month = datetime.now().strftime("%Y-%m")

        # 扫描所有医生的CSV文件
        import os
        import re
        import pandas as pd

        if hasattr(self.doctor_manager, 'data_dir'):
            data_dir = self.doctor_manager.data_dir
        else:
            data_dir = "csv_schedules"

        if not os.path.exists(data_dir):
            return []

        # 遍历所有CSV文件
        for csv_file in os.listdir(data_dir):
            if csv_file.endswith('.csv'):
                try:
                    # 提取医生姓名
                    doctor_name = re.sub(r'_\d{4}-\d{2}\.csv$', '', csv_file)
                    doctor_name = doctor_name.replace('_', ' ')

                    csv_path = os.path.join(data_dir, csv_file)
                    df = pd.read_csv(csv_path, encoding='utf-8-sig')

                    # 扫描每一天的时间段
                    for _, row in df.iterrows():
                        # 兼容中英文列名
                        date_str = row.get('日期', '') or row.get('Date', '')
                        if not date_str or pd.isna(date_str):
                            continue

                        for time_slot in self.doctor_manager.available_times:
                            appointment_info = str(row.get(time_slot, '')).strip()

                            if appointment_info and appointment_info != 'nan':
                                # 解析预约信息
                                appointment_id = None
                                patient_name = ''
                                patient_phone = ''

                                if ':' in appointment_info:
                                    # 新格式：预约ID:姓名(电话)
                                    parts = appointment_info.split(':', 1)
                                    appointment_id = parts[0].strip()
                                    patient_info = parts[1].strip()

                                    if '(' in patient_info and patient_info.endswith(')'):
                                        patient_name = patient_info.split('(')[0].strip()
                                        patient_phone = patient_info.split('(')[1][:-1]
                                    else:
                                        patient_name = patient_info.strip()
                                        patient_phone = ''
                                elif '(' in appointment_info and appointment_info.endswith(')'):
                                    # 旧格式：姓名(电话)
                                    patient_name = appointment_info.split('(')[0].strip()
                                    patient_phone = appointment_info.split('(')[1][:-1]
                                    appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"
                                else:
                                    # 纯姓名
                                    patient_name = appointment_info.strip()
                                    patient_phone = ''
                                    appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"

                                # 如果电话匹配，添加到结果中
                                if patient_phone == phone:
                                    appointment_data = {
                                        'appointment_id': appointment_id,
                                        'name': patient_name,
                                        'phone': patient_phone,
                                        'doctor': doctor_name,
                                        'appointment_time': f"{date_str} {time_slot}",
                                        'created_at': 'CSV数据'
                                    }
                                    all_appointments.append(appointment_data)

                except Exception as e:
                    print(f"读取CSV文件 {csv_file} 时出错: {e}")
                    continue

        return all_appointments

    def find_appointment_from_csv_by_id(self, appointment_id):
        """从CSV排班文件中根据预约ID查找预约"""
        # 扫描所有医生的CSV文件
        import os
        import re
        import pandas as pd

        if hasattr(self.doctor_manager, 'data_dir'):
            data_dir = self.doctor_manager.data_dir
        else:
            data_dir = "csv_schedules"

        if not os.path.exists(data_dir):
            return None

        # 遍历所有CSV文件
        for csv_file in os.listdir(data_dir):
            if csv_file.endswith('.csv'):
                try:
                    # 提取医生姓名
                    doctor_name = re.sub(r'_\d{4}-\d{2}\.csv$', '', csv_file)
                    doctor_name = doctor_name.replace('_', ' ')

                    csv_path = os.path.join(data_dir, csv_file)
                    df = pd.read_csv(csv_path, encoding='utf-8-sig')

                    # 扫描每一天的时间段
                    for _, row in df.iterrows():
                        # 兼容中英文列名
                        date_str = row.get('日期', '') or row.get('Date', '')
                        if not date_str or pd.isna(date_str):
                            continue

                        for time_slot in self.doctor_manager.available_times:
                            appointment_info = str(row.get(time_slot, '')).strip()

                            if appointment_info and appointment_info != 'nan':
                                # 解析预约信息
                                patient_name = ''
                                patient_phone = ''
                                found_appointment_id = None

                                if ':' in appointment_info:
                                    # 新格式：预约ID:姓名(电话)
                                    parts = appointment_info.split(':', 1)
                                    found_appointment_id = parts[0].strip()
                                    patient_info = parts[1].strip()

                                    if '(' in patient_info and patient_info.endswith(')'):
                                        patient_name = patient_info.split('(')[0].strip()
                                        patient_phone = patient_info.split('(')[1][:-1]
                                    else:
                                        patient_name = patient_info.strip()
                                        patient_phone = ''
                                elif '(' in appointment_info and appointment_info.endswith(')'):
                                    # 旧格式：姓名(电话)
                                    patient_name = appointment_info.split('(')[0].strip()
                                    patient_phone = appointment_info.split('(')[1][:-1]
                                    found_appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"
                                else:
                                    # 纯姓名
                                    patient_name = appointment_info.strip()
                                    patient_phone = ''
                                    found_appointment_id = f"A{date_str[5:7]}{date_str[8:10]}{time_slot[:2]}"

                                # 如果预约ID匹配，返回结果
                                if found_appointment_id == appointment_id:
                                    appointment_data = {
                                        'appointment_id': found_appointment_id,
                                        'name': patient_name,
                                        'phone': patient_phone,
                                        'doctor': doctor_name,
                                        'appointment_time': f"{date_str} {time_slot}",
                                        'created_at': 'CSV数据'
                                    }
                                    return appointment_data

                except Exception as e:
                    print(f"读取CSV文件 {csv_file} 时出错: {e}")
                    continue

        return None

    def delete_appointment_by_appointment_id(self, appointment_id):
        """根据预约ID删除JSON记录中的预约"""
        for i, appointment in enumerate(self.appointments):
            if appointment.get("appointment_id") == appointment_id:
                deleted_appointment = self.appointments.pop(i)
                if self.save_appointments():
                    return deleted_appointment
                else:
                    # 如果保存失败，恢复数据
                    self.appointments.insert(i, deleted_appointment)
                    return None
        return None

    def verify_user_appointment(self, name, phone):
        """通过姓名和电话验证用户预约（处理重名情况）"""
        # 查找所有同名的预约（从CSV文件）
        same_name_appointments = self.find_appointments_from_csv_by_name(name)

        if not same_name_appointments:
            return None, "未找到该姓名的预约"

        # 在同名预约中查找匹配电话的预约
        matching_appointments = [apt for apt in same_name_appointments if apt.get("phone") == phone]

        if not matching_appointments:
            # 有同名但电话不匹配
            phones_of_same_name = set(apt.get("phone", "") for apt in same_name_appointments if apt.get("phone"))
            if phones_of_same_name:
                return None, f"找到同名预约，但电话不匹配。该姓名已注册的电话号码有：{', '.join(phones_of_same_name)}"
            else:
                return None, "找到同名预约，但没有记录电话号码，无法验证身份"

        # 返回匹配的预约（可能有多个）
        return matching_appointments, "验证成功"

    def delete_appointment(self, appointment_id):
        """删除预约（使用数据库自增ID）"""
        for i, appointment in enumerate(self.appointments):
            if appointment.get("id") == appointment_id:
                deleted_appointment = self.appointments.pop(i)
                # 同时从医生排班中删除
                try:
                    self.doctor_manager.cancel_appointment(
                        appointment['doctor'],
                        appointment['appointment_time']
                    )
                except:
                    pass  # 如果排班中删除失败，继续执行

                if self.save_appointments():
                    return deleted_appointment
                else:
                    # 如果保存失败，恢复数据
                    self.appointments.insert(i, deleted_appointment)
                    return None
        return None

    def cancel_appointment_by_identifier(self, appointment_id):
        """通过预约标识符取消预约"""
        # 先查找预约
        appointment = self.find_appointment_by_id(appointment_id)
        if not appointment:
            return False, "未找到该预约ID"

        # 删除预约
        deleted_appointment = self.delete_appointment(appointment.get("id"))
        if deleted_appointment:
            return True, f"已成功取消预约：{deleted_appointment['name']} - {deleted_appointment['appointment_time']}"
        else:
            return False, "取消预约失败，请重试"

    def modify_appointment(self, appointment_id, new_time=None, new_doctor=None):
        """修改预约时间或医生"""
        # 查找原预约
        original_appointment = self.find_appointment_by_id(appointment_id)
        if not original_appointment:
            return False, "未找到该预约ID"

        # 准备修改后的数据
        modified_data = original_appointment.copy()

        if new_time:
            modified_data['appointment_time'] = new_time
        if new_doctor:
            modified_data['doctor'] = new_doctor

        # 如果时间或医生有变化，需要检查可用性
        if new_time or new_doctor:
            check_doctor = new_doctor if new_doctor else original_appointment['doctor']
            check_time = new_time if new_time else original_appointment['appointment_time']

            # 如果修改了时间或医生，检查新时间段是否可用
            if new_time or new_doctor:
                is_available, message = self.check_availability(check_doctor, check_time)
                if not is_available:
                    return False, f"无法修改：{message}"

        # 先从原医生排班中删除预约
        if new_time or new_doctor:
            try:
                self.doctor_manager.cancel_appointment(
                    original_appointment['doctor'],
                    original_appointment['appointment_time']
                )
            except:
                pass

        # 尝试添加新的预约到医生排班
        if new_time or new_doctor:
            success, result = self.doctor_manager.add_appointment(modified_data)
            if not success:
                # 如果添加失败，恢复原预约
                try:
                    self.doctor_manager.add_appointment(original_appointment)
                except:
                    pass
                return False, f"修改失败：{result}"

        # 更新预约记录
        for i, appointment in enumerate(self.appointments):
            if appointment.get("appointment_id") == appointment_id:
                # 更新字段
                if new_time:
                    self.appointments[i]['appointment_time'] = new_time
                if new_doctor:
                    self.appointments[i]['doctor'] = new_doctor

                # 保存更改
                if self.save_appointments():
                    return True, f"Appointment modified successfully! New appointment time: {modified_data['appointment_time']}, Doctor: {modified_data['doctor']}"
                else:
                    # 保存失败，回滚更改
                    if new_time:
                        self.appointments[i]['appointment_time'] = original_appointment['appointment_time']
                    if new_doctor:
                        self.appointments[i]['doctor'] = original_appointment['doctor']

                    # 回滚排班表
                    try:
                        if new_time or new_doctor:
                            self.doctor_manager.cancel_appointment(check_doctor, check_time)
                            self.doctor_manager.add_appointment(original_appointment)
                    except:
                        pass
                    return False, "修改失败，请重试"

        return False, "未找到要修改的预约"