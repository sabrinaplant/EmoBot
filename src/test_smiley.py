from robot import connect, draw_smiley, go_home
import time

device = connect()
time.sleep(2)

draw_smiley(device, offset_x=0, offset_y=0)

go_home(device)
device.close()
print("Done")