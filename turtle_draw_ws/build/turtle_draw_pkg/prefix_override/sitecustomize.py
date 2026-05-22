import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/superidol/turtle_draw_ws/install/turtle_draw_pkg'
