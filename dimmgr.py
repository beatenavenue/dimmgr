import os
import subprocess

from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import QAction, QApplication, QMenu, QSystemTrayIcon

import icons_binary

home = os.environ['HOME']

app = QApplication([])
app.setQuitOnLastWindowClosed(False)

pixmap = QPixmap()
pixmap.loadFromData(icons_binary.icon_1f4a1)
v_icon = QIcon(pixmap)
pixmap.loadFromData(icons_binary.icon_1f3dd)
isls_icon = QIcon(pixmap)
pixmap.loadFromData(icons_binary.icon_1f31e)
sun_icon = QIcon(pixmap)
pixmap.loadFromData(icons_binary.icon_1f31b)
moon_icon = QIcon(pixmap)

# KDE Plasma6: Minimum 30 sec; anything less is treated as 30 sec.
holiday_value = 21600
day_value = 3600
night_value = 30

tray = QSystemTrayIcon()
tray.setIcon(v_icon)
tray.setVisible(True)


def get_current_value():
  cmd_str = (f'/usr/bin/kreadconfig6 --file {home}/.config/powerdevilrc '
             '--group AC --group Display --key TurnOffDisplayIdleTimeoutSec')
  result = subprocess.run(cmd_str, shell=True, stdout=subprocess.PIPE, text=True)
  return result.stdout.strip()


def update_status():
  current = get_current_value()

  if current == str(day_value):
    tray.setIcon(sun_icon)
  elif current == str(holiday_value):
    tray.setIcon(isls_icon)
  elif current == str(night_value):
    tray.setIcon(moon_icon)
  else:
    tray.setIcon(v_icon)


def set_holiday():
  set_value(holiday_value)


def set_day():
  set_value(day_value)


def set_night():
  set_value(night_value, True)

def set_value(value, to_disable=False):
  cmd_str1 = (f'/usr/bin/kwriteconfig6 --file {home}/.config/powerdevilrc '
              f'--group AC --group Display --key TurnOffDisplayIdleTimeoutSec --type int {value}')
  cmd_str2 = ('/usr/bin/qdbus6 org.kde.Solid.PowerManagement '
              '/org/kde/Solid/PowerManagement org.kde.Solid.PowerManagement.reparseConfiguration')
  cmd_str3 = ('/usr/bin/qdbus6 org.kde.Solid.PowerManagement '
              '/org/kde/Solid/PowerManagement org.kde.Solid.PowerManagement.refreshStatus')
  subprocess.run(cmd_str1, shell=True)
  subprocess.run(cmd_str2, shell=True)
  subprocess.run(cmd_str3, shell=True)

  # left_mode = 'disable' if to_disable else 'enable  output.DP-4.position.1920,0 output.DP-1.position.5760,120'
  # cmd_str4 = (f'/usr/bin/kscreen-doctor output.DP-3.{left_mode}')
  # subprocess.run(cmd_str4, shell=True)


def restart_powerdevil():
  cmd_str = '/usr/bin/systemctl --user restart plasma-powerdevil.service'
  subprocess.run(cmd_str, shell=True)


menu = QMenu()
option_day = QAction('SET DAY')
option_day.triggered.connect(set_day)
option_holiday = QAction('SET HOLIDAY')
option_holiday.triggered.connect(set_holiday)
option_night = QAction('SET NIGHT')
option_night.triggered.connect(set_night)
menu.addAction(option_day)
menu.addAction(option_holiday)
menu.addAction(option_night)

# Utils submenu
utils_menu = menu.addMenu('Utils')
restart_pd = QAction('Restart PowerDevil')
restart_pd.triggered.connect(restart_powerdevil)
utils_menu.addAction(restart_pd)

menu.addSeparator()
quit = QAction('Quit')
quit.triggered.connect(app.quit)
menu.addAction(quit)

tray.setContextMenu(menu)

timer = QTimer()
timer.timeout.connect(update_status)
timer.start(5000)

app.exec_()
