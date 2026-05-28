"""

Program: construction_threads.py
Author: Austin Wells
Last date modified: 04/30/26

The purpose of this program is to write construction company log entries with threads.

"""
from threading import Thread
from time import ctime
from construction_files import LOG_FILE

LOG_THREADS = []

class LogThread(Thread):
  """Writes a single log entry to the log file."""
  def __init__(self, fileName, text):
    Thread.__init__(self)
    self.fileName = fileName
    self.text = text

  def run(self):
    f = open(self.fileName, 'a')
    f.write(self.text)
    f.close()

def startLogThread(mode, text):
  # start a log thread with a timestamp
  logThread = LogThread(LOG_FILE, "{:<9}| {} | {}\n".format(mode, ctime(), text))
  logThread.start()
  LOG_THREADS.append(logThread)

def writeLogBlock(text):
  # write a run start or run end block
  logThread = LogThread(LOG_FILE, text)
  logThread.start()
  logThread.join()

def waitForLogThreads():
  # wait for log threads to finish
  while len(LOG_THREADS) > 0:
    logThread = LOG_THREADS.pop(0)
    logThread.join()
