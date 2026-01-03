#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
地理编码和距离计算工具 - GUI版本
使用PyQt5实现可视化界面
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QTextEdit, QGroupBox, QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

# 导入原有功能模块
from geocode_distance import (
    get_coordinates_amap, 
    get_coordinates_nominatim, 
    haversine_distance, 
    load_api_key
)


class GeocodeWorker(QThread):
    """后台工作线程，用于执行地理编码和距离计算"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self, address1, address2, api_key=None):
        super().__init__()
        self.address1 = address1
        self.address2 = address2
        self.api_key = api_key
    
    def run(self):
        """执行地理编码和距离计算"""
        try:
            # 获取第一个地点的坐标
            self.progress.emit(f"正在查询: {self.address1}")
            coords1 = get_coordinates_amap(self.address1, self.api_key)
            
            if not coords1:
                self.progress.emit(f"尝试使用备选API查询: {self.address1}")
                coords1 = get_coordinates_nominatim(self.address1)
            
            if not coords1:
                self.error.emit(f"无法获取 '{self.address1}' 的坐标信息")
                return
            
            self.progress.emit(f"✓ 地点1坐标: 经度 {coords1[0]:.6f}, 纬度 {coords1[1]:.6f}")
            
            # 获取第二个地点的坐标
            self.progress.emit(f"正在查询: {self.address2}")
            coords2 = get_coordinates_amap(self.address2, self.api_key)
            
            if not coords2:
                self.progress.emit(f"尝试使用备选API查询: {self.address2}")
                coords2 = get_coordinates_nominatim(self.address2)
            
            if not coords2:
                self.error.emit(f"无法获取 '{self.address2}' 的坐标信息")
                return
            
            self.progress.emit(f"✓ 地点2坐标: 经度 {coords2[0]:.6f}, 纬度 {coords2[1]:.6f}")
            
            # 计算距离
            self.progress.emit("正在计算距离...")
            distance = haversine_distance(coords1[0], coords1[1], coords2[0], coords2[1])
            
            # 返回结果
            result = {
                'address1': self.address1,
                'address2': self.address2,
                'coords1': coords1,
                'coords2': coords2,
                'distance': distance
            }
            self.finished.emit(result)
            
        except Exception as e:
            self.error.emit(f"发生错误: {str(e)}")


class GeocodeMainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        try:
            self.worker = None
            self.api_key = load_api_key()
            self.init_ui()
        except Exception as e:
            print(f"初始化窗口失败: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("地理编码和距离计算工具")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("地理编码和距离计算工具")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        main_layout.addWidget(title_label)
        
        # 输入区域
        input_group = QGroupBox("地点输入")
        input_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        input_layout = QVBoxLayout()
        input_layout.setSpacing(10)
        
        # 地点1输入
        location1_layout = QHBoxLayout()
        location1_label = QLabel("地点1:")
        location1_label.setMinimumWidth(80)
        self.location1_input = QLineEdit()
        self.location1_input.setPlaceholderText("例如: 北京天安门")
        self.location1_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        location1_layout.addWidget(location1_label)
        location1_layout.addWidget(self.location1_input)
        input_layout.addLayout(location1_layout)
        
        # 地点2输入
        location2_layout = QHBoxLayout()
        location2_label = QLabel("地点2:")
        location2_label.setMinimumWidth(80)
        self.location2_input = QLineEdit()
        self.location2_input.setPlaceholderText("例如: 上海外滩")
        self.location2_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        location2_layout.addWidget(location2_label)
        location2_layout.addWidget(self.location2_input)
        input_layout.addLayout(location2_layout)
        
        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.calculate_btn = QPushButton("计算距离")
        self.calculate_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.calculate_btn.clicked.connect(self.calculate_distance)
        button_layout.addWidget(self.calculate_btn)
        
        self.clear_btn = QPushButton("清空")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_all)
        button_layout.addWidget(self.clear_btn)
        
        main_layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 3px;
            }
        """)
        main_layout.addWidget(self.progress_bar)
        
        # 结果显示区域
        result_group = QGroupBox("计算结果")
        result_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #27ae60;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        result_layout = QVBoxLayout()
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMinimumHeight(200)
        self.result_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #ecf0f1;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 12px;
                background-color: #f8f9fa;
            }
        """)
        result_layout.addWidget(self.result_text)
        
        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)
        
        # 日志区域
        log_group = QGroupBox("操作日志")
        log_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #95a5a6;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #ecf0f1;
                border-radius: 5px;
                padding: 8px;
                font-size: 11px;
                background-color: #ffffff;
            }
        """)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)
        
        # 状态栏
        self.statusBar().showMessage("就绪 | API Key: " + ("已加载" if self.api_key else "未配置"))
        
        central_widget.setLayout(main_layout)
        
        # 设置窗口样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QLabel {
                color: #2c3e50;
            }
        """)
    
    def log_message(self, message):
        """添加日志消息"""
        self.log_text.append(f"[{self.get_current_time()}] {message}")
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def get_current_time(self):
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
    
    def calculate_distance(self):
        """计算距离"""
        address1 = self.location1_input.text().strip()
        address2 = self.location2_input.text().strip()
        
        if not address1 or not address2:
            QMessageBox.warning(self, "输入错误", "请输入两个地点名称！")
            return
        
        # 禁用按钮
        self.calculate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度
        
        # 清空结果
        self.result_text.clear()
        self.log_text.clear()
        
        self.log_message("开始计算...")
        self.log_message(f"地点1: {address1}")
        self.log_message(f"地点2: {address2}")
        
        # 创建并启动工作线程
        self.worker = GeocodeWorker(address1, address2, self.api_key)
        self.worker.finished.connect(self.on_calculation_finished)
        self.worker.error.connect(self.on_calculation_error)
        self.worker.progress.connect(self.on_progress_update)
        self.worker.start()
    
    def on_progress_update(self, message):
        """更新进度信息"""
        self.log_message(message)
    
    def on_calculation_finished(self, result):
        """计算完成"""
        self.progress_bar.setVisible(False)
        self.calculate_btn.setEnabled(True)
        
        # 显示结果
        result_html = f"""
        <div style="font-family: 'Microsoft YaHei', Arial, sans-serif;">
            <h3 style="color: #27ae60; margin-top: 0;">计算结果</h3>
            <hr style="border: 1px solid #bdc3c7;">
            
            <div style="margin: 15px 0;">
                <h4 style="color: #3498db; margin-bottom: 5px;">📍 地点1: {result['address1']}</h4>
                <p style="margin: 5px 0; padding-left: 20px;">
                    坐标: <strong>({result['coords1'][0]:.6f}, {result['coords1'][1]:.6f})</strong><br>
                    经度: {result['coords1'][0]:.6f}°<br>
                    纬度: {result['coords1'][1]:.6f}°
                </p>
            </div>
            
            <div style="margin: 15px 0;">
                <h4 style="color: #3498db; margin-bottom: 5px;">📍 地点2: {result['address2']}</h4>
                <p style="margin: 5px 0; padding-left: 20px;">
                    坐标: <strong>({result['coords2'][0]:.6f}, {result['coords2'][1]:.6f})</strong><br>
                    经度: {result['coords2'][0]:.6f}°<br>
                    纬度: {result['coords2'][1]:.6f}°
                </p>
            </div>
            
            <hr style="border: 1px solid #bdc3c7;">
            
            <div style="background-color: #e8f5e9; padding: 15px; border-radius: 5px; margin-top: 15px;">
                <h3 style="color: #27ae60; margin: 0;">
                    🎯 直线距离: <span style="font-size: 24px;">{result['distance']:.2f}</span> 公里
                </h3>
            </div>
        </div>
        """
        
        self.result_text.setHtml(result_html)
        self.log_message("✓ 计算完成！")
        self.statusBar().showMessage("计算完成", 5000)
    
    def on_calculation_error(self, error_message):
        """计算错误"""
        self.progress_bar.setVisible(False)
        self.calculate_btn.setEnabled(True)
        
        self.log_message(f"✗ 错误: {error_message}")
        QMessageBox.critical(self, "计算错误", error_message)
        self.statusBar().showMessage("计算失败", 5000)
    
    def clear_all(self):
        """清空所有输入和结果"""
        self.location1_input.clear()
        self.location2_input.clear()
        self.result_text.clear()
        self.log_text.clear()
        self.log_message("已清空所有内容")
        self.statusBar().showMessage("已清空", 2000)


def main():
    """主函数"""
    try:
        # 打印启动信息（帮助调试）
        print("正在启动 GUI 应用...")
        print("如果看不到窗口，请检查任务栏或检查是否有错误信息")
        
        app = QApplication(sys.argv)
        
        # 设置应用程序样式
        app.setStyle('Fusion')
        
        # 创建并显示主窗口
        print("创建主窗口...")
        window = GeocodeMainWindow()
        window.show()
        
        # 确保窗口在最前面
        window.raise_()
        window.activateWindow()
        
        print("GUI 窗口已启动！")
        print("提示：如果看不到窗口，请检查任务栏或检查窗口是否被最小化")
        
        sys.exit(app.exec_())
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        # 显示错误对话框
        try:
            app = QApplication(sys.argv)
            QMessageBox.critical(None, "启动错误", f"GUI 启动失败:\n{str(e)}")
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()

