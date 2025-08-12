import multiprocessing
from helmet_detector import helmet_detection  # Correct name of your function
from speedometer import Speedometer
from PyQt6.QtWidgets import QApplication
import sys

def terminate_process(proc):
    """Gracefully terminate the process when the main application exits."""
    if proc.is_alive():
        proc.terminate()
        proc.join()

if __name__ == "__main__":
    manager = multiprocessing.Manager()
    shared_data = manager.dict({"speed": 0, "helmet": True})

    # Create the helmet detection process
    helmet_process = multiprocessing.Process(target=helmet_detection, args=(shared_data,))
    
    # Start the helmet detection process
    helmet_process.start()

    try:
        # Create and run the PyQt application
        app = QApplication(sys.argv)
        window = Speedometer(shared_data)
        window.show()
        sys.exit(app.exec())  # Run the PyQt application

    except KeyboardInterrupt:
        # Handle manual termination (Ctrl+C)
        print("Application terminated.")
    finally:
        # Ensure the helmet detection process is properly terminated
        terminate_process(helmet_process)
