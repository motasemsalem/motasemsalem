"""The empty bathroom the studio's camera looks at: one tall still, level and square to the wall.

    python3 scripts/studio-guide/wall.py <out.png> <pct> <samples>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../film')
import room as R
import design as D
from trend import *

out, pct, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R.setup(pct, samples); sc = bpy.context.scene; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'; sc.render.use_motion_blur = False
s = D.Studio('empty'); s.pose(D.T0['empty'] + 3); sc.render.resolution_x, sc.render.resolution_y = 864, 1716
c = s.cam; c.location, c.rotation_euler = (0, D.D / 2 - 3.2, .205), (math.pi / 2, 0, 0); c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.lens = 39.7; c.data.dof.use_dof = False; render(out); print('wall ok')
