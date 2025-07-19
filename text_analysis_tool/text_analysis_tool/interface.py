'''
    This module provides the user interface for the text analysis tool.
    It uses PyQt5 to create a graphical interface for user interaction.
    The main window contains input fields for the user to specify the directory and input file.
    It also includes drag-and-drop functionality for file selection.
    The interface allows users to browse for directories and files, and it handles user input validation.
    The module also includes a worker thread for processing the input file in the background,
    and a progress dialog to inform the user about the processing status.
    For testing, you can run this module directly to see the interface.
    Otherwise, it is intended to be imported by the main application script.
    To run this script, ensure you have the necessary dependencies installed and execute it in an environment
    where the text_analysis_tool package is available.
    Please reference the README.md for more details on usage and setup.
'''



import sys
import traceback
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True) # type: ignore            # Set high DPI scaling for better appearance on high-resolution displays
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True) # type: ignore               # Use high DPI pixmaps for better appearance on high-resolution displays

# Ensure a QApplication exists before any QWidget is created (important for testing and headless environments)
# app = QApplication.instance()
# if app is None:
#     app = QApplication(sys.argv)
    
app = QApplication(sys.argv)
from PyQt5.QtCore import QThread, pyqtSignal

# Import necessary libraries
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

class Worker(QThread):
    '''
        Worker thread for processing the input file.
        This thread will run the specified processing function with the provided directory and input file.
        It emits signals when the processing is finished or if an error occurs.
        This allows the main thread to remain responsive while the processing is done in the background.
        The worker thread can be used to perform long-running tasks without blocking the user interface.
        Args:
            QThread: Inherits from QThread to run the processing in a separate thread.
        Signals:
            finished: Emitted when the processing is completed successfully.
            error: Emitted if an error occurs during processing, with the error message as a string.
        Returns:
            None: This class does not return any value, it is used to create a worker thread
        Raises:
            None: This class does not raise any exceptions, it is used to run the processing function
    '''
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, directory, input_file, process_func):
        '''
        Initializes the worker with the directory, input file, and processing function.
        Args:
            directory (str): The directory where the Neo4j database is located.
            input_file (str): The path to the input file to be processed.
            process_func (callable): The function to process the input file.    
        Returns:
            None: This method does not return any value, it is used to initialize the worker thread
        Raises:
            None: This method does not raise any exceptions, it is used to set up the worker
        '''
        super().__init__()
        self.directory = directory
        self.input_file = input_file
        self.process_func = process_func

    def run(self):
        '''
        Runs the processing function in a separate thread.
        This method is called when the thread is started.
        It executes the provided processing function with the directory and input file.
        If the processing is successful, it emits the finished signal.
        If an error occurs, it emits the error signal with the error message.
        This allows the main thread to remain responsive while the processing is done in the background.
        '''
        try:                                                        # Try to process the file
            self.process_func(self.directory, self.input_file)
            self.finished.emit()
        except Exception as e:                                      # If an error occurs, emit the error signal     
            #self.error.emit(str(e))
            self.error.emit(traceback.format_exc())
class DragDropLineEdit(QLineEdit):
    '''
    A custom QLineEdit that supports drag-and-drop functionality.
    This allows users to drag files or directories into the line edit to set its text.
    It overrides the dragEnterEvent, dragMoveEvent, and dropEvent methods to handle drag-and-drop events.
    Args:
        QLineEdit: Inherits from QLineEdit to provide a text input field with drag-and-drop support.
    Returns:
        None: This class does not return any value, it is used to create a custom widget.
    '''
    def __init__(self, *args, **kwargs):
        '''
        Initializes the DragDropLineEdit with drag-and-drop support.
        Args:
            *args: Variable length argument list for QLineEdit initialization.
            **kwargs: Arbitrary keyword arguments for QLineEdit initialization.
        Returns:
            None: This method does not return any value, it is used to initialize the custom line edit widget.
        Raises:
            None: This method does not raise any exceptions, it is used to set up the drag-and-drop functionality.
        '''
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event): # type: ignore
        '''
        Handles the drag enter event for the line edit.
        Args:
            event (QDragEnterEvent): The drag enter event.
        Returns:
            None: This method does not return any value.
        Raises:
            None: This method does not raise any exceptions.
        '''
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event): # type: ignore
        '''
        Handles the drag move event for the line edit.
        Args:
            event (QDragMoveEvent): The drag move event.
        Returns:
            None: This method does not return any value.
        Raises:
            None: This method does not raise any exceptions.
        '''
        event.accept()

    def dropEvent(self, event): # type: ignore
        '''
        Handles the drop event for the line edit.
        Args:
            event (QDropEvent): The drop event.
        Returns:
            None: This method does not return any value.
        Raises:
            None: This method does not raise any exceptions.
        '''
        if event.mimeData().hasUrls():
            file_path = event.mimeData().urls()[0].toLocalFile()
            self.setText(file_path)
            event.acceptProposedAction()
        else:
            event.ignore()
# Import another necessary library for the progress dialog
from PyQt5.QtWidgets import QProgressBar, QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout

class ProgressWindow(QDialog):
    '''
    A dialog window that shows a progress bar and a cancel button.
    Args:
        message (str): The message to display in the dialog.
        parent (QWidget, optional): The parent widget of the dialog.
    Returns:
        None: This class does not return any value, it is used to create a progress dialog.
    Raises:
        None: This class does not raise any exceptions. 
    '''
    def __init__(self, message="Processing...", parent=None):
        '''
        Initializes the progress dialog with a message and a cancel button.
        Args:
            message (str): The message to display in the dialog.
            parent (QWidget, optional): The parent widget of the dialog.
        Returns:
            None: This method does not return any value, it is used to initialize the progress dialog
        Raises:
            None: This method does not raise any exceptions, it is used to set up the progress dialog
        '''
        super().__init__(parent)                
        self.setWindowTitle("Please Wait")          # Set the title of the dialog    
        self.setFixedSize(300, 130)                 # Set a fixed size for the dialog
        self.setModal(True)                         # Make the dialog modal to block interaction with other windows

        self.was_cancelled = False                  # Track if cancelled

        layout = QVBoxLayout()                      # Create a vertical layout for the dialog
        layout.setContentsMargins(20, 20, 20, 20)   # Set margins for the layout
        layout.setSpacing(10)

        self.label = QLabel(message)                # Create a label to display the message
        self.label.setAlignment(Qt.AlignCenter)     # type: ignore

        self.progress = QProgressBar(self)           # Create a progress bar
        self.progress.setRange(0, 0)                 # Indeterminate
        self.progress.setTextVisible(False)

        self.cancel_button = QPushButton("Cancel")  # Provide a cancel button
        self.cancel_button.setFixedHeight(30)
        self.cancel_button.clicked.connect(self.cancel)

        button_layout = QHBoxLayout()                # Create a horizontal layout for the buttons
        button_layout.addStretch()                   # Add stretch to push buttons to the right
        button_layout.addWidget(self.cancel_button) 
        button_layout.addStretch()

        # Add widgets to the main layout
        layout.addWidget(self.label)  
        layout.addWidget(self.progress)        
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def cancel(self):
        '''
            Handles the cancel button click event.
            Args:
                None: This method does not take any arguments.
            Returns:
                None: This method does not return any value, it is used to handle the cancel button
            Raises:
                None: This method does not raise any exceptions, it is used to set the cancellation flag
        '''
        self.was_cancelled = True
        self.close()


class DirectoryBrowser(QMainWindow):
    ''' 
        A main window for selecting a directory and input file for text analysis.
        This window provides a user interface for selecting the Neo4j DBMS directory and the input file.
        It includes drag-and-drop functionality for file selection and buttons to browse directories.
        The window also has a Run button to start the analysis and a Quit button to close the application.
        Args:
            QMainWindow: Inherits from QMainWindow to create a main application window.
        Returns:
            None: This class does not return any value, it is used to create a main window for the application.
        Raises:
            None: This class does not raise any exceptions, it is used to set up the main window and its components.
    '''
    def __init__(self):
        '''
            Initializes the DirectoryBrowser main window.
        '''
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
        
        # Drag-and-drop line edit for directory input
        self.path_edit = DragDropLineEdit()

        # Set properties for the line edit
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
        self.path_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set the item to expand in the layout

        # Browse button for directory selection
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
        self.browse_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)      # Set the button to not expand in the layout
        self.browse_button.clicked.connect(lambda: self.browse_directory(self.path_edit)) # Connect the button to the browse_directory method

        # Add the line edit and button to the row layout
        path_row.addWidget(self.path_edit)
        path_row.addWidget(self.browse_button)
        path_row.setStretch(0, 1)  # Make the line edit stretchable
        
        # Label for the directory input
        label = QLabel("Neo4j DBMS Directory:")
        label.setFont(QFont("Arial", 12))
        form_layout.addRow(label, path_row)

        # Input file row
        input_file_row = QHBoxLayout()
        input_file_row.setSpacing(10)

        # Input file line edit
        self.input_file_edit = DragDropLineEdit()
        self.input_file_edit.setReadOnly(False)
        self.input_file_edit.setMinimumHeight(32)
        self.input_file_edit.setPlaceholderText("Enter or browse for input file")
        self.input_file_edit.setStyleSheet(self.path_edit.styleSheet())
        self.input_file_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # When the user presses Enter in the input file line edit, focus shifts to the next/Run button
        self.path_edit.returnPressed.connect(lambda: self.input_file_edit.setFocus())
        self.input_file_edit.returnPressed.connect(lambda: self.run_button.click())

        # Browse button for input file selection
        self.input_file_browse_button = QPushButton("Browse")
        self.input_file_browse_button.setFixedWidth(100)
        self.input_file_browse_button.setMinimumHeight(32)
        self.input_file_browse_button.setStyleSheet(self.browse_button.styleSheet())
        self.input_file_browse_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.input_file_browse_button.clicked.connect(lambda: self.browse_directory(self.input_file_edit))

        # Add the line edit and button to the input file row layout
        input_file_row.addWidget(self.input_file_edit)
        input_file_row.addWidget(self.input_file_browse_button)
        input_file_row.setStretch(0, 1)  # Make the line edit stretchable

        # Label for the user
        label = QLabel("Input file (only .docx):")
        label.setFont(QFont("Arial", 12))
        form_layout.addRow(label, input_file_row)

        main_layout.addLayout(form_layout)
        
        # Button row
        button_row = QHBoxLayout()
        button_row.addStretch()
        
        # Quit button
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
        self.quit_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed) # Set the Quit button to not expand in the layout
        self.quit_button.clicked.connect(self.reject) # Connect the Quit button to the reject method

        # Run button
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
        self.run_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed) # Set the Run button to expand in the layout
        self.run_button.clicked.connect(self.accept) # Connect the Run button to the accept method

        # Add buttons to the button row
        button_row.addWidget(self.quit_button)
        button_row.addWidget(self.run_button)
        button_row.setSpacing(10)
        main_layout.addLayout(button_row)
        
        # Initialize return values
        self.selected_directory = None
        self.input_dir = None
        self.accepted = False
    
    def browse_directory(self, target_edit):
        """
        Open a directory selection dialog and set the selected directory in the target line edit.
        Args:
            target_edit (DragDropLineEdit): The line edit where the selected directory path will be set.
        Returns:
            None: This method does not return any value, it is used to set the text of the target line edit
        Raises:
            None: This method does not raise any exceptions, it is used to open a directory selection dialog
        """
        directory = QFileDialog.getExistingDirectory(self, "Select Directory")
        if directory:
            target_edit.setText(directory)
    
    def accept(self):
        """
        Handle Run button click
        Args:
            None: This method does not take any arguments, it is used to handle the Run button
        Returns:
            None: This method does not return any value, it is used to close the dialog and set the accepted flag
        Raises:
            None: This method does not raise any exceptions, it is used to validate the input and set the accepted flag
        """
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
        """
        Handle Quit button click
        Args:
            None: This method does not take any arguments, it is used to handle the Quit button
        Returns:
            None: This method does not return any value, it is used to close the dialog and set the accepted flag to False
        Raises:
            None: This method does not raise any exceptions, it is used to close the dialog without processing
        """
        self.accepted = False
        self.close()

def get_user_input():
    """
    Launch the directory browser dialog and return the user input.
    Args:
        None: This function does not take any arguments, it is used to launch the directory browser
    Returns:
        dict: A dictionary containing the selected directory and input file if the user accepts, otherwise None
    Raises:
        None: This function does not raise any exceptions, it is used to launch the directory browser
    """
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
    """
        You can run this module directly to test the interface.
        It will open the directory browser dialog and allow you to select a directory and input file.
        If you run this module directly, it will show the directory browser dialog. There wont be any processing done.
        This is useful for testing the interface without running the entire text analysis tool.
        Args:
            None: This section does not take any arguments, it is used to run the directory browser
        Returns:
            dict: A dictionary containing the selected directory and input file if the user accepts, otherwise None
        Raises:
            None: This section does not raise any exceptions, it is used to run the directory browser
    """
    user_input = get_user_input()
    if user_input:
        print(f"Selected directory: {user_input['directory']}")
        print(f"Input file: {user_input['input_file']}")
    else:
        print("Operation was canceled by user.")