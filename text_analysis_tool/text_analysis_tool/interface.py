from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, QLineEdit, 
                            QPushButton, QVBoxLayout, QWidget, QFileDialog, 
                            QHBoxLayout, QFormLayout, QSizePolicy)
from PyQt5.QtCore import Qt
import sys
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtCore import Qt as QtCoreQt
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QTimer

QApplication.setAttribute(QtCoreQt.AA_EnableHighDpiScaling, True) # type: ignore
QApplication.setAttribute(QtCoreQt.AA_UseHighDpiPixmaps, True) # type: ignore
from PyQt5.QtCore import QThread, pyqtSignal

class Worker(QThread):
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, directory, input_file, process_func):
        super().__init__()
        self.directory = directory
        self.input_file = input_file
        self.process_func = process_func

    def run(self):
        try:
            self.process_func(self.directory, self.input_file)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))
class DragDropLineEdit(QLineEdit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event): # type: ignore # type: ignore
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event): # type: ignore
        event.accept()

    def dropEvent(self, event): # type: ignore
        if event.mimeData().hasUrls():
            file_path = event.mimeData().urls()[0].toLocalFile()
            self.setText(file_path)
            event.acceptProposedAction()
        else:
            event.ignore()
from PyQt5.QtWidgets import QProgressBar, QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout

class ProgressWindow(QDialog):
    def __init__(self, message="Processing...", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Please Wait")
        self.setFixedSize(300, 130)
        self.setModal(True)

        self.was_cancelled = False  # Track if cancelled

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        self.label = QLabel(message)
        self.label.setAlignment(Qt.AlignCenter) # type: ignore

        self.progress = QProgressBar(self)
        self.progress.setRange(0, 0)  # Indeterminate
        self.progress.setTextVisible(False)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedHeight(30)
        self.cancel_button.clicked.connect(self.cancel)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()

        layout.addWidget(self.label)
        layout.addWidget(self.progress)
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def cancel(self):
        self.was_cancelled = True
        self.close()


class DirectoryBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Text Analysis Tool")
        self.setGeometry(100, 100, 600, 150)  # Slightly wider initial size
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Form layout for inputs
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignLeft) # type: ignore
        form_layout.setFormAlignment(Qt.AlignLeft) # type: ignore
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(15)
        form_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)  # type: ignore 

        # Directory selection row
        path_row = QHBoxLayout()
        path_row.setSpacing(10)
        
        self.path_edit = DragDropLineEdit()

        self.path_edit.setReadOnly(False)
        self.path_edit.setMinimumHeight(32)
        self.path_edit.setPlaceholderText("Enter or browse for directory")
        self.path_edit.setStyleSheet("""
            QLineEdit {
                border: 1.5px solid #bdbdbd;
                border-radius: 16px;
                padding: 6px 12px;
                font-size: 14px;
                background: #fafafa;
            }
            QLineEdit:focus {
                border: 1.5px solid #1976d2;
                background: #fff;
            }
        """)
        self.path_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.browse_button = QPushButton("Browse")
        self.browse_button.setFixedWidth(100)
        self.browse_button.setMinimumHeight(32)
        self.browse_button.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                color: #222;
                border-radius: 16px;
                padding: 6px 18px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #cccccc;
            }
        """)
        self.browse_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.browse_button.clicked.connect(lambda: self.browse_directory(self.path_edit))

        path_row.addWidget(self.path_edit)
        path_row.addWidget(self.browse_button)
        path_row.setStretch(0, 1)  # Make the line edit stretchable
        
        label = QLabel("Neo4j DBMS Directory:")
        label.setFont(QFont("Segoe UI", 12))
        form_layout.addRow(label, path_row)

        # Input file row
        input_file_row = QHBoxLayout()
        input_file_row.setSpacing(10)

        self.input_file_edit = DragDropLineEdit()
        self.input_file_edit.setReadOnly(False)
        self.input_file_edit.setMinimumHeight(32)
        self.input_file_edit.setPlaceholderText("Enter or browse for input file")
        self.input_file_edit.setStyleSheet(self.path_edit.styleSheet())
        self.input_file_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.path_edit.returnPressed.connect(lambda: self.input_file_edit.setFocus())
        self.input_file_edit.returnPressed.connect(lambda: self.run_button.click())


        self.input_file_browse_button = QPushButton("Browse")
        self.input_file_browse_button.setFixedWidth(100)
        self.input_file_browse_button.setMinimumHeight(32)
        self.input_file_browse_button.setStyleSheet(self.browse_button.styleSheet())
        self.input_file_browse_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.input_file_browse_button.clicked.connect(lambda: self.browse_directory(self.input_file_edit))

        input_file_row.addWidget(self.input_file_edit)
        input_file_row.addWidget(self.input_file_browse_button)
        input_file_row.setStretch(0, 1)  # Make the line edit stretchable

        label = QLabel("Input file (only .docx):")
        label.setFont(QFont("Segoe UI", 12))
        form_layout.addRow(label, input_file_row)

        main_layout.addLayout(form_layout)
        
        # Button row
        button_row = QHBoxLayout()
        button_row.addStretch()
        
        self.quit_button = QPushButton("Quit")
        self.quit_button.setFixedWidth(100)
        self.quit_button.setMinimumHeight(32)
        self.quit_button.setStyleSheet("""
            QPushButton {
                background-color: #fff;
                color: #d32f2f;
                border: 1px solid #d32f2f;
                border-radius: 16px;
                padding: 6px 18px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #ffeaea;
            }
        """)
        self.quit_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.quit_button.clicked.connect(self.reject)

        self.run_button = QPushButton("Run")
        self.run_button.setFixedWidth(100)
        self.run_button.setMinimumHeight(32)
        self.run_button.setStyleSheet("""
            QPushButton {
                background-color: #1976d2;
                color: #fff;
                border-radius: 16px;
                padding: 6px 18px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1565c0;
            }
        """)
        self.run_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.run_button.clicked.connect(self.accept)

        button_row.addWidget(self.quit_button)
        button_row.addWidget(self.run_button)
        button_row.setSpacing(10)
        main_layout.addLayout(button_row)
        
        # Initialize return values
        self.selected_directory = None
        self.input_dir = None
        self.accepted = False
    
    def browse_directory(self, target_edit):
        """Open a directory selection dialog"""
        directory = QFileDialog.getExistingDirectory(self, "Select Directory")
        if directory:
            target_edit.setText(directory)
    
    def accept(self):
        """Handle Run button click"""
        if not self.path_edit.text():
            QMessageBox.warning(self, "Input Required", "Please select a Neo4j DBMS directory first")
            return
        if not self.input_file_edit.text():
            QMessageBox.warning(self, "Input Required", "Please select an input file first")
            return

        self.selected_directory = self.path_edit.text()
        self.input_dir = self.input_file_edit.text()
        self.accepted = True
        self.close()
    
    def reject(self):
        """Handle Quit button click"""
        self.accepted = False
        self.close()

def get_user_input():
    app = QApplication.instance() or QApplication(sys.argv)
    browser = DirectoryBrowser()
    
    browser.show()
    app.exec_()

    if browser.accepted:
        return {
            'directory': browser.selected_directory,
            'input_file': browser.input_dir,
        }
    return None


if __name__ == "__main__":
    user_input = get_user_input()
    if user_input:
        print(f"Selected directory: {user_input['directory']}")
        print(f"Input file: {user_input['input_file']}")
    else:
        print("Operation was canceled by user.")