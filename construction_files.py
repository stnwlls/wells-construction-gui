"""

Program: construction_files.py
Author: Austin Wells
Last date modified: 05/02/26

The purpose of this program is to provide logic for loading and saving construction company files.

"""
import os
from construction_data import ServiceItem, QuoteRequest

"""FILE PATHS"""

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
SERVICE_FILE = os.path.join(DATA_DIR, "Construction_Services.txt")
REQUEST_FILE = os.path.join(DATA_DIR, "Client_Requests.txt")
LOG_FILE = os.path.join(DATA_DIR, "Construction_Log.txt")

def cleanText(text):
  """Remove characters that would break the text file format"""
  text = text.replace("|", " ")
  text = text.replace("\n", " ")
  return text

"""SERVICE FILES"""

def loadServices(fileName=SERVICE_FILE):
  services = []
  if not os.path.exists(fileName):
    return services

  f = open(fileName, 'r')
  for line in f:
    line = line.strip()
    if line != "":
      parts = line.split("|")
      service = ServiceItem(parts[0], parts[1], float(parts[2]), float(parts[3]), parts[4])
      services.append(service)
  f.close()
  return services

def saveServices(services, fileName=SERVICE_FILE):
  f = open(fileName, 'w')
  for service in services:
    line = cleanText(service.name) + "|"
    line += cleanText(service.category) + "|"
    line += "{:.2f}|{:.2f}|".format(service.cost, service.clientPrice)
    line += cleanText(service.description) + "\n"
    f.write(line)
  f.close()

def findServiceByName(serviceName, services):
  for service in services:
    if service.name.lower() == serviceName.lower():
      return service
  return None

def getServicesFromNames(serviceNames, services):
  selectedServices = []
  names = serviceNames.split(",")
  for name in names:
    service = findServiceByName(name.strip(), services)
    if service != None:
      selectedServices.append(service)
  return selectedServices

"""QUOTE REQUEST FILES"""

def loadQuoteRequests(services, fileName=REQUEST_FILE):
  requests = []
  if not os.path.exists(fileName):
    return requests

  f = open(fileName, 'r')
  for line in f:
    line = line.strip()
    if line != "":
      parts = line.split("|")
      selectedServices = getServicesFromNames(parts[4], services)
      request = QuoteRequest(parts[0], parts[1], parts[2], parts[3], selectedServices, parts[5], parts[6], float(parts[7]), float(parts[8]), float(parts[9]))
      requests.append(request)
  f.close()
  return requests

def saveQuoteRequests(requests, fileName=REQUEST_FILE):
  f = open(fileName, 'w')
  for request in requests:
    line = cleanText(request.clientName) + "|"
    line += cleanText(request.phone) + "|"
    line += cleanText(request.email) + "|"
    line += cleanText(request.projectAddress) + "|"
    line += cleanText(request.getServiceNames()) + "|"
    line += cleanText(request.projectNotes) + "|"
    line += cleanText(request.stateName) + "|"
    line += "{:.2f}|{:.2f}|{:.2f}\n".format(request.subtotal, request.tax, request.total)
    f.write(line)
  f.close()
