# Paste into PythonAnywhere's WSGI configuration after changing USERNAME.
import sys
path = '/home/USERNAME/Pixel-Christmas-Web-V2'
if path not in sys.path:
    sys.path.insert(0, path)
from app import app as application
