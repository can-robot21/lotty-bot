# -*- coding: utf-8 -*-
"""
Lotty 4W Controller Launcher
Main entry point for the modularized application
"""

import sys
import os
import signal


# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def signal_handler(signum, frame):
    """Handle interrupt signals gracefully"""
    print("\n\nReceived interrupt signal. Shutting down gracefully...")
    sys.exit(0)

try:
    from main_app import LottyControllerApp
    
    def main():
        """Main application entry point"""
        # Set up signal handlers
        signal.signal(signal.SIGINT, signal_handler)
        
        print("Starting Lotty 4W Controller...")
        print("Loading modules...")
        
        try:
            # Create and run application
            app = LottyControllerApp()
            print("Application started successfully!")
            print("Press Ctrl+C to exit gracefully")
            app.mainloop()
            
        except KeyboardInterrupt:
            print("\n\nApplication interrupted by user. Shutting down...")
        except Exception as e:
            print(f"\n\nUnexpected error: {e}")
            print("Application will exit.")
        finally:
            print("Lotty 4W Controller shutdown complete.")
        
    if __name__ == "__main__":
        main()
        
except ImportError as e:
    print(f"Import Error: {e}")
    print("Please ensure all required modules are available:")
    print("  - ui_layout.py")
    print("  - stm32_manager.py")
    print("  - main_app.py")
    input("Press Enter to exit...")
    
except Exception as e:
    print(f"Error starting application: {e}")
    print("Please check the error details above.")
    input("Press Enter to exit...")
