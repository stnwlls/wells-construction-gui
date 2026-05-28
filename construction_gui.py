"""

Program: construction_gui.py
Author: Austin Wells
Last date modified: 05/02/26

The purpose of this program is to display the construction company GUI screens.

"""
import os
from tkinter import PhotoImage
from dependencies.breezypythongui import EasyFrame
from construction_data import STATE_TAX_RATES, ServiceItem, QuoteRequest, Total
from construction_files import loadServices, saveServices, loadQuoteRequests, saveQuoteRequests
from construction_images import LOGO_FILE, createConstructionLogo
from search_sort import sequentialSearchServices, sequentialSearchRequests, bubbleSortServicesByName, bubbleSortServicesByCost, bubbleSortServicesByClientPrice
from construction_threads import startLogThread, waitForLogThreads, writeLogBlock
from time import ctime

"""MAIN MENU"""

def centerWindow(window, width, height):
  """Center a GUI window on the screen."""
  window.master.update_idletasks()
  screenWidth = window.master.winfo_screenwidth()
  screenHeight = window.master.winfo_screenheight()
  x = int((screenWidth - width) / 2)
  y = int((screenHeight - height) / 2)
  window.master.geometry("{}x{}+{}+{}".format(width, height, x, y))

class MainMenuGUI(EasyFrame):
  """Startup screen for mode selection."""
  def __init__(self):
    EasyFrame.__init__(self, title = "Wells Construction", width = 500, height = 420)
    centerWindow(self, 500, 420)

    if not os.path.exists(LOGO_FILE):
      createConstructionLogo(LOGO_FILE)

    self.logo = PhotoImage(file = LOGO_FILE)
    self.canvas = self.addCanvas(row = 0, column = 0, width = 500, height = 140, background = "#1b2f48")
    self.canvas["borderwidth"] = 0
    self.canvas["highlightthickness"] = 0
    self.canvas.drawImage(self.logo, 250, 70)
    self.rowconfigure(0, weight = 0)

    self.addLabel(text = "Welcome to Wells Construction Company", row = 1, column = 0, sticky = "NSEW", font = ("Arial", 16, "bold"))
    self.addLabel(text = "Select the area you want to open.", row = 2, column = 0, sticky = "NSEW", font = ("Arial", 11))

    buttonPanel = self.addPanel(row = 3, column = 0)
    buttonPanel.addButton(text = "Client Mode", row = 0, column = 0, command = self.clientMode)
    buttonPanel.addButton(text = "Manager Mode", row = 1, column = 0, command = self.managerMode)
    buttonPanel.addButton(text = "Shutdown", row = 2, column = 0, command = self.shutdown)

  def clientMode(self):
    # switch to client mode
    startLogThread("CLIENT", "Client mode opened")
    self.master.destroy()
    ClientGUI().mainloop()

  def managerMode(self):
    # switch to manager mode
    startLogThread("MANAGER", "Manager mode opened")
    self.master.destroy()
    ManagerGUI().mainloop()

  def shutdown(self):
    # exit the application
    waitForLogThreads()
    self.master.destroy()

"""CLIENT MODE"""

class ClientGUI(EasyFrame):
  """GUI for the client mode."""
  def __init__(self):
    EasyFrame.__init__(self, title = "Client Mode", width = 900, height = 500)
    centerWindow(self, 900, 500)

    self.services = loadServices()

    self.outputArea = self.addTextArea("Client Mode\nUse the buttons below to view available construction services.", row = 0, column = 0, columnspan = 4, width = 100, height = 20)

    actionPanel = self.addPanel(row = 1, column = 0, columnspan = 4)
    actionPanel.addButton(text = "View Services", row = 0, column = 0, command = self.viewServices)
    actionPanel.addButton(text = "Search Services", row = 0, column = 1, command = self.searchServices)
    actionPanel.addButton(text = "Request Quote", row = 0, column = 2, command = self.requestQuote)
    actionPanel.addButton(text = "Return to Main Menu", row = 0, column = 3, command = self.mainMenu)

  def viewServices(self):
    # display services for clients without internal cost
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
    else:
      result = "Available Construction Services:\n\n"
      result += "{:<3} {:<24} {:<10} {:<14} {:<30}\n".format("#", "Service", "Category", "Estimate", "Description")
      for i in range(len(self.services)):
        service = self.services[i]
        result += "{:<3} {:<24} {:<10} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def displayServices(self, services, title):
    # display service search or sort results
    if len(services) == 0:
      self.outputArea.setText("No matching construction services were found.")
    else:
      result = title + "\n\n"
      result += "{:<3} {:<24} {:<10} {:<14} {:<30}\n".format("#", "Service", "Category", "Estimate", "Description")
      for i in range(len(services)):
        service = services[i]
        result += "{:<3} {:<24} {:<10} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def searchServices(self):
    # search services by name, category, or description
    self.services = loadServices()
    keyword = self.prompterBox(title = "Search Services", promptString = "Enter keyword:")
    if keyword == "" or keyword is None:
      return

    results = sequentialSearchServices(keyword, self.services)
    self.displayServices(results, "Search Results for '" + keyword + "':")

  def mainMenu(self):
    # return to main menu
    startLogThread("CLIENT", "Client mode closed")
    self.master.destroy()
    MainMenuGUI().mainloop()

  def requestQuote(self):
    # open quote request form
    self.master.destroy()
    ClientQuoteGUI().mainloop()

class ClientQuoteGUI(EasyFrame):
  """GUI for submitting a client quote request."""
  def __init__(self):
    EasyFrame.__init__(self, title = "Client Quote Request", width = 1050, height = 680)
    centerWindow(self, 1050, 680)

    self.services = loadServices()
    self.selectedServices = []

    self.addLabel(text = "Client Information", row = 0, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))

    self.addLabel(text = "Client Name:", row = 1, column = 0)
    self.clientNameField = self.addTextField(text = "", row = 1, column = 1, width = 35)

    self.addLabel(text = "Phone:", row = 2, column = 0)
    self.phoneField = self.addTextField(text = "", row = 2, column = 1, width = 35)

    self.addLabel(text = "Email:", row = 3, column = 0)
    self.emailField = self.addTextField(text = "", row = 3, column = 1, width = 35)

    self.addLabel(text = "Project Address:", row = 4, column = 0)
    self.addressField = self.addTextField(text = "", row = 4, column = 1, width = 35)

    self.addLabel(text = "Project State:", row = 5, column = 0)
    stateNames = ["Select State"]       # make sure the first option is not a valid state to force selection
    for stateName in STATE_TAX_RATES:
      stateNames.append(stateName)
    self.stateBox = self.addCombobox(text = "Select State", values = stateNames, row = 5, column = 1)

    self.addLabel(text = "Service Selection", row = 6, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))

    servicePanel = self.addPanel(row = 7, column = 0, columnspan = 2)
    servicePanel.addButton(text = "Add Service", row = 0, column = 0, command = self.addService)
    servicePanel.addButton(text = "Remove Service", row = 0, column = 1, command = self.removeService)
    servicePanel.addButton(text = "View Selected Services", row = 0, column = 2, command = self.viewSelectedServices)

    self.addLabel(text = "Project Notes", row = 8, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))

    self.notesArea = self.addTextArea("", row = 9, column = 0, columnspan = 2, width = 55, height = 4)

    self.outputArea = self.addTextArea("Quote Request\nUse the buttons below to add services and view the estimate.", row = 0, column = 2, rowspan = 10, width = 65, height = 24)

    actionPanel = self.addPanel(row = 10, column = 0, columnspan = 3)
    actionPanel.addButton(text = "View All Services", row = 0, column = 0, command = self.viewServices)
    actionPanel.addButton(text = "View Current Quote", row = 0, column = 1, command = self.viewCurrentQuote)
    discardButton = actionPanel.addButton(text = "Discard Quote", row = 0, column = 2, command = self.discardQuote)
    discardButton["highlightbackground"] = "#B00020"
    submitButton = actionPanel.addButton(text = "Submit Quote", row = 0, column = 3, command = self.submitRequest)
    submitButton["highlightbackground"] = "#228B22"
    self.viewServices()

  def viewServices(self):
    # display services that can be added to the quote
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
    else:
      result = "Available Construction Services:\n\n"
      result += "{:<3} {:<24} {:<10} {:<14} {:<30}\n".format("#", "Service", "Category", "Estimate", "Description")
      for i in range(len(self.services)):
        service = self.services[i]
        result += "{:<3} {:<24} {:<10} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def addService(self):
    # add a service by number
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
      return

    self.viewServices()
    target = self.prompterBox(title = "Add Service", promptString = "Enter service number:")
    if target == "" or target is None:
      return

    target = target.strip()
    if target == "":
      self.messageBox(title = "Error", message = "Enter a service number.")
      return

    targetIndex = -1
    if target.isdigit():
      serviceNumber = int(target) - 1
      if serviceNumber >= 0 and serviceNumber < len(self.services):
        targetIndex = serviceNumber
    else:
      self.messageBox(title = "Error", message = "Enter a service number.")
      return

    if targetIndex == -1:
      self.messageBox(title = "Error", message = "Service number not found.")
      return

    selectedService = self.services[targetIndex]
    alreadySelected = False
    for service in self.selectedServices:
      if service.name.lower() == selectedService.name.lower():
        alreadySelected = True

    if alreadySelected:
      self.messageBox(title = "Error", message = "That service is already in the quote.")
      return

    self.selectedServices.append(selectedService)
    self.outputArea.setText("Added: " + selectedService.name + "\n\n" + self.getSelectedServicesText())

  def removeService(self):
    # remove a selected service from the quote
    if len(self.selectedServices) == 0:
      self.outputArea.setText("No services have been selected.")
      return

    self.outputArea.setText(self.getSelectedServicesText())
    target = self.prompterBox(title = "Remove Service", promptString = "Enter selected service number:")
    if target == "" or target is None:
      return

    target = target.strip()
    if not target.isdigit():
      self.messageBox(title = "Error", message = "Enter a selected service number.")
      return

    selectedNumber = int(target) - 1
    if selectedNumber < 0 or selectedNumber >= len(self.selectedServices):
      self.messageBox(title = "Error", message = "Selected service number not found.")
      return

    removedService = self.selectedServices.pop(selectedNumber)
    self.outputArea.setText("Removed: " + removedService.name + "\n\n" + self.getSelectedServicesText())

  def viewSelectedServices(self):
    # display services already added to the current quote
    self.outputArea.setText(self.getSelectedServicesText())

  def getSelectedServicesText(self):
    result = "Selected Services:\n"
    if len(self.selectedServices) == 0:
      result += "No services selected."
    else:
      for i in range(len(self.selectedServices)):
        service = self.selectedServices[i]
        result += "{}. {} - ${:,.2f}\n".format(i + 1, service.name, service.clientPrice)
    return result

  def viewCurrentQuote(self):
    # display the current quote and use the selected state in the tax calculation
    if len(self.selectedServices) == 0:
      self.outputArea.setText("No services have been selected.")
      return

    stateName = self.stateBox.getText()
    if stateName not in STATE_TAX_RATES:
      self.messageBox(title = "Error", message = "Please select a state from the list.")
      return

    estimate = Total(self.selectedServices, stateName)

    result = "Current Quote Request:\n\n"
    result += self.getSelectedServicesText()
    result += "\n\n" + str(estimate)
    self.outputArea.setText(result)

  def submitRequest(self):
    # save a client quote request to the request file
    clientName = self.clientNameField.getText().strip()
    phone = self.phoneField.getText().strip()
    email = self.emailField.getText().strip()
    projectAddress = self.addressField.getText().strip()
    projectNotes = self.notesArea.getText().strip()
    stateName = self.stateBox.getText()

    if clientName == "" or phone == "" or email == "" or projectAddress == "":
      self.messageBox(title = "Error", message = "Client name, phone, email, and project address are required.")
      return

    if stateName not in STATE_TAX_RATES:
      self.messageBox(title = "Error", message = "Please select a state from the list.")
      return

    if len(self.selectedServices) == 0:
      self.messageBox(title = "Error", message = "Add at least one service before submitting.")
      return

    if projectNotes == "":
      projectNotes = "No project notes entered."

    estimate = Total(self.selectedServices, stateName)
    request = QuoteRequest(clientName, phone, email, projectAddress, self.selectedServices, projectNotes, stateName, estimate.getSubtotal(), estimate.getTax(), estimate.getTotal())

    requests = loadQuoteRequests(self.services)
    requests.append(request)
    saveQuoteRequests(requests)
    startLogThread("CLIENT", "Quote request submitted: " + clientName)

    self.messageBox(title = "Request Saved", message = "Quote request submitted for " + clientName + ".")
    self.master.destroy()
    MainMenuGUI().mainloop()

  def discardQuote(self):
    # discard the current quote request
    self.master.destroy()
    ClientGUI().mainloop()

"""MANAGER MODE"""

class ManagerGUI(EasyFrame):
  """GUI for the manager mode."""
  def __init__(self):
    EasyFrame.__init__(self, title = "Manager Mode", width = 1100, height = 560)
    centerWindow(self, 1100, 560)

    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)

    self.outputArea = self.addTextArea("Manager Mode\nUse the buttons below to manage services and review quote requests.", row = 0, column = 0, columnspan = 6, width = 125, height = 18)

    self.addLabel(text = "Manage Services", row = 1, column = 0, columnspan = 6, sticky = "NSEW", font = ("Arial", 12, "bold"))

    servicePanel = self.addPanel(row = 2, column = 0, columnspan = 6)
    servicePanel.addButton(text = "View Services", row = 0, column = 0, command = self.viewServices)
    servicePanel.addButton(text = "Search Services", row = 0, column = 1, command = self.searchServices)
    servicePanel.addButton(text = "Sort Services", row = 0, column = 2, command = self.sortServices)
    servicePanel.addButton(text = "Add Service", row = 0, column = 3, command = self.addService)
    servicePanel.addButton(text = "Edit Service", row = 0, column = 4, command = self.updateService)
    servicePanel.addButton(text = "Delete Service", row = 0, column = 5, command = self.deleteService)

    self.addLabel(text = "Manage Quote Requests", row = 3, column = 0, columnspan = 6, sticky = "NSEW", font = ("Arial", 12, "bold"))

    requestPanel = self.addPanel(row = 4, column = 0, columnspan = 8)
    requestPanel.addButton(text = "View Requests", row = 0, column = 0, command = self.viewRequests)
    requestPanel.addButton(text = "Search Requests", row = 0, column = 1, command = self.searchRequests)
    requestPanel.addButton(text = "Edit Request", row = 0, column = 2, command = self.editRequest)
    requestPanel.addButton(text = "Delete Request", row = 0, column = 3, command = self.deleteRequest)
    requestPanel.addLabel(text = "", row = 0, column = 4)
    requestPanel.addLabel(text = "", row = 0, column = 5)
    requestPanel.addButton(text = "Return to Main Menu", row = 0, column = 6, command = self.mainMenu)

  def viewServices(self):
    # display services with manager cost and client price
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
    else:
      result = "Construction Services:\n\n"
      result += "{:<3} {:<24} {:<10} {:<12} {:<14} {:<30}\n".format("#", "Service", "Category", "Cost", "Client Price", "Description")
      for i in range(len(self.services)):
        service = self.services[i]
        result += "{:<3} {:<24} {:<10} ${:<11,.2f} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.cost, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def displayServices(self, services, title):
    # display service search or sort results
    if len(services) == 0:
      self.outputArea.setText("No matching construction services were found.")
    else:
      result = title + "\n\n"
      result += "{:<3} {:<24} {:<10} {:<12} {:<14} {:<30}\n".format("#", "Service", "Category", "Cost", "Client Price", "Description")
      for i in range(len(services)):
        service = services[i]
        result += "{:<3} {:<24} {:<10} ${:<11,.2f} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.cost, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def searchServices(self):
    # search services by name, category, or description
    self.services = loadServices()
    keyword = self.prompterBox(title = "Search Services", promptString = "Enter keyword:")
    if keyword == "" or keyword is None:
      return

    results = sequentialSearchServices(keyword, self.services)
    self.displayServices(results, "Service Search Results for '" + keyword + "':")

  def sortServices(self):
    # sort services by selected field
    self.services = loadServices()
    sortChoice = self.prompterBox(title = "Sort Services", promptString = "Sort by Name, Cost, or Client Price:")
    if sortChoice == "" or sortChoice is None:
      return

    sortChoice = sortChoice.strip()
    if sortChoice.lower() == "name":
      sortedServices = bubbleSortServicesByName(self.services)
      self.displayServices(sortedServices, "Services Sorted by Name:")
    elif sortChoice.lower() == "cost":
      sortedServices = bubbleSortServicesByCost(self.services)
      self.displayServices(sortedServices, "Services Sorted by Cost:")
    elif sortChoice.lower() == "client price":
      sortedServices = bubbleSortServicesByClientPrice(self.services)
      self.displayServices(sortedServices, "Services Sorted by Client Price:")
    else:
      self.messageBox(title = "Error", message = "Enter Name, Cost, or Client Price.")

  def addService(self):
    # open add service window
    self.master.destroy()
    ManagerServiceAddGUI().mainloop()

  def updateService(self):
    # choose a service to update
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
      return

    self.viewServices()
    target = self.prompterBox(title = "Edit Service", promptString = "Enter service number or name to edit:")
    if target == "" or target is None:
      return

    target = target.strip()
    targetIndex = -1
    if target.isdigit():
      serviceNumber = int(target) - 1
      if serviceNumber >= 0 and serviceNumber < len(self.services):
        targetIndex = serviceNumber
    else:
      for i in range(len(self.services)):
        if target.lower() == self.services[i].name.lower():
          targetIndex = i
          break

    if targetIndex == -1:
      self.messageBox(title = "Error", message = "Service not found.")
      return

    self.master.destroy()
    ManagerServiceEditGUI(targetIndex).mainloop()

  def deleteService(self):
    # delete a service by number or exact name
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
      return

    self.viewServices()
    target = self.prompterBox(title = "Delete Service", promptString = "Enter service number or name to delete:")
    if target == "" or target is None:
      return

    target = target.strip()
    targetIndex = -1
    if target.isdigit():
      serviceNumber = int(target) - 1
      if serviceNumber >= 0 and serviceNumber < len(self.services):
        targetIndex = serviceNumber
    else:
      for i in range(len(self.services)):
        if target.lower() == self.services[i].name.lower():
          targetIndex = i
          break

    if targetIndex == -1:
      self.messageBox(title = "Error", message = "Service not found.")
      return

    deletedService = self.services.pop(targetIndex)
    saveServices(self.services)
    startLogThread("MANAGER", "Service deleted: " + deletedService.name)
    self.outputArea.setText(deletedService.name + " has been deleted.")

  def getRequestBlock(self, request, requestNumber):
    # format one quote request with clear separation
    result = "----------------------------------------\n"
    result += "Request #{}\n".format(requestNumber)
    result += "----------------------------------------\n"
    result += str(request)
    result += "\n\n"
    return result

  def viewRequests(self):
    # display saved client quote requests
    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)
    if len(self.requests) == 0:
      self.outputArea.setText("No client quote requests have been submitted.")
    else:
      result = "Client Quote Requests:\n\n"
      for i in range(len(self.requests)):
        request = self.requests[i]
        result += self.getRequestBlock(request, i + 1)
      self.outputArea.setText(result)

  def displayRequests(self, requests, title):
    # display request search results
    if len(requests) == 0:
      self.outputArea.setText("No matching client quote requests were found.")
    else:
      result = title + "\n\n"
      for i in range(len(requests)):
        request = requests[i]
        result += self.getRequestBlock(request, i + 1)
      self.outputArea.setText(result)

  def searchRequests(self):
    # search quote requests by client, address, or service
    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)
    keyword = self.prompterBox(title = "Search Requests", promptString = "Enter client, address, or service keyword:")
    if keyword == "" or keyword is None:
      return

    results = sequentialSearchRequests(keyword, self.requests)
    self.displayRequests(results, "Quote Request Search Results for '" + keyword + "':")

  def editRequest(self):
    # choose a quote request to update
    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)
    if len(self.requests) == 0:
      self.outputArea.setText("No client quote requests have been submitted.")
      return

    self.viewRequests()
    requestNumberText = self.prompterBox(title = "Edit Request", promptString = "Enter request number to edit:")
    if requestNumberText == "" or requestNumberText is None:
      return

    requestNumberText = requestNumberText.strip()
    if not requestNumberText.isdigit():
      self.messageBox(title = "Error", message = "Enter a valid request number.")
      return

    requestIndex = int(requestNumberText) - 1
    if requestIndex < 0 or requestIndex >= len(self.requests):
      self.messageBox(title = "Error", message = "Request number not found.")
      return

    self.master.destroy()
    ManagerRequestEditGUI(requestIndex).mainloop()

  def deleteRequest(self):
    # delete a quote request by request number
    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)
    if len(self.requests) == 0:
      self.outputArea.setText("No client quote requests have been submitted.")
      return

    self.viewRequests()
    requestNumberText = self.prompterBox(title = "Delete Request", promptString = "Enter request number to delete:")
    if requestNumberText == "" or requestNumberText is None:
      return

    requestNumberText = requestNumberText.strip()
    if not requestNumberText.isdigit():
      self.messageBox(title = "Error", message = "Enter a valid request number.")
      return

    requestIndex = int(requestNumberText) - 1
    if requestIndex < 0 or requestIndex >= len(self.requests):
      self.messageBox(title = "Error", message = "Request number not found.")
      return

    deletedRequest = self.requests.pop(requestIndex)
    saveQuoteRequests(self.requests)
    startLogThread("MANAGER", "Quote request deleted: " + deletedRequest.clientName)
    self.outputArea.setText("Request #{} for {} has been deleted.".format(requestIndex + 1, deletedRequest.clientName))

  def mainMenu(self):
    # return to main menu
    startLogThread("MANAGER", "Manager mode closed")
    self.master.destroy()
    MainMenuGUI().mainloop()

class ManagerServiceAddGUI(EasyFrame):
  """GUI for adding a construction service."""
  def __init__(self):
    EasyFrame.__init__(self, title = "Add Construction Service", width = 520, height = 430)
    centerWindow(self, 520, 430)

    self.services = loadServices()

    self.addLabel(text = "Service Name:", row = 0, column = 0)
    self.nameField = self.addTextField(text = "", row = 0, column = 1, width = 35)

    self.addLabel(text = "Category:", row = 1, column = 0)
    self.categoryField = self.addTextField(text = "", row = 1, column = 1, width = 35)

    self.addLabel(text = "Cost:", row = 2, column = 0)
    self.costField = self.addFloatField(value = 0.0, row = 2, column = 1)

    self.addLabel(text = "Client Price:", row = 3, column = 0)
    self.clientPriceField = self.addFloatField(value = 0.0, row = 3, column = 1)

    self.addLabel(text = "Description:", row = 4, column = 0)
    self.descriptionArea = self.addTextArea("", row = 4, column = 1, width = 40, height = 6)

    actionPanel = self.addPanel(row = 5, column = 0, columnspan = 2)
    actionPanel.addButton(text = "Save Service", row = 0, column = 0, command = self.saveService)
    actionPanel.addButton(text = "Cancel", row = 0, column = 1, command = self.cancel)

  def saveService(self):
    # validate and save a new service
    try:
      name = self.nameField.getText().strip()
      category = self.categoryField.getText().strip()
      cost = self.costField.getNumber()
      clientPrice = self.clientPriceField.getNumber()
      description = self.descriptionArea.getText().strip()

      if name == "" or category == "":
        self.messageBox(title = "Error", message = "Service name and category are required.")
        return

      if cost < 0 or clientPrice < 0:
        self.messageBox(title = "Error", message = "Cost and client price cannot be negative.")
        return

      if description == "":
        description = "No description entered."

      for service in self.services:
        if service.name.lower() == name.lower():
          self.messageBox(title = "Error", message = "That service already exists.")
          return

      self.services.append(ServiceItem(name, category, cost, clientPrice, description))
      saveServices(self.services)
      startLogThread("MANAGER", "Service added: " + name)
      self.messageBox(title = "Service Saved", message = name + " added to services.")
      self.master.destroy()
      ManagerGUI().mainloop()
    except ValueError:
      self.messageBox(title = "Error", message = "Please enter valid numbers.")

  def cancel(self):
    # return to manager mode
    self.master.destroy()
    ManagerGUI().mainloop()

class ManagerServiceEditGUI(EasyFrame):
  """GUI for editing a construction service."""
  def __init__(self, serviceIndex):
    EasyFrame.__init__(self, title = "Edit Construction Service", width = 520, height = 430)
    centerWindow(self, 520, 430)

    self.services = loadServices()
    self.serviceIndex = serviceIndex
    self.service = self.services[serviceIndex]

    self.addLabel(text = "Service Name:", row = 0, column = 0)
    self.nameField = self.addTextField(text = self.service.name, row = 0, column = 1, width = 35)

    self.addLabel(text = "Category:", row = 1, column = 0)
    self.categoryField = self.addTextField(text = self.service.category, row = 1, column = 1, width = 35)

    self.addLabel(text = "Cost:", row = 2, column = 0)
    self.costField = self.addFloatField(value = self.service.cost, row = 2, column = 1)

    self.addLabel(text = "Client Price:", row = 3, column = 0)
    self.clientPriceField = self.addFloatField(value = self.service.clientPrice, row = 3, column = 1)

    self.addLabel(text = "Description:", row = 4, column = 0)
    self.descriptionArea = self.addTextArea(self.service.description, row = 4, column = 1, width = 40, height = 6)

    actionPanel = self.addPanel(row = 5, column = 0, columnspan = 2)
    actionPanel.addButton(text = "Save Changes", row = 0, column = 0, command = self.saveService)
    actionPanel.addButton(text = "Cancel", row = 0, column = 1, command = self.cancel)

  def saveService(self):
    # validate and save service changes
    try:
      name = self.nameField.getText().strip()
      category = self.categoryField.getText().strip()
      cost = self.costField.getNumber()
      clientPrice = self.clientPriceField.getNumber()
      description = self.descriptionArea.getText().strip()

      if name == "" or category == "":
        self.messageBox(title = "Error", message = "Service name and category are required.")
        return

      if cost < 0 or clientPrice < 0:
        self.messageBox(title = "Error", message = "Cost and client price cannot be negative.")
        return

      if description == "":
        description = "No description entered."

      for i in range(len(self.services)):
        if i != self.serviceIndex and self.services[i].name.lower() == name.lower():
          self.messageBox(title = "Error", message = "That service already exists.")
          return

      oldName = self.services[self.serviceIndex].name
      self.services[self.serviceIndex] = ServiceItem(name, category, cost, clientPrice, description)
      saveServices(self.services)
      startLogThread("MANAGER", "Service updated: " + oldName)
      self.messageBox(title = "Service Saved", message = name + " updated.")
      self.master.destroy()
      ManagerGUI().mainloop()
    except ValueError:
      self.messageBox(title = "Error", message = "Please enter valid numbers.")

  def cancel(self):
    # return to manager mode
    self.master.destroy()
    ManagerGUI().mainloop()

class ManagerRequestEditGUI(EasyFrame):
  """GUI for editing a client quote request."""
  def __init__(self, requestIndex):
    EasyFrame.__init__(self, title = "Edit Quote Request", width = 1050, height = 680)
    centerWindow(self, 1050, 680)

    self.services = loadServices()
    self.requests = loadQuoteRequests(self.services)
    self.requestIndex = requestIndex
    self.request = self.requests[requestIndex]
    self.selectedServices = []
    for service in self.request.services:
      self.selectedServices.append(service)

    self.addLabel(text = "Client Information", row = 0, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))

    self.addLabel(text = "Client Name:", row = 1, column = 0)
    self.clientNameField = self.addTextField(text = self.request.clientName, row = 1, column = 1, width = 35)

    self.addLabel(text = "Phone:", row = 2, column = 0)
    self.phoneField = self.addTextField(text = self.request.phone, row = 2, column = 1, width = 35)

    self.addLabel(text = "Email:", row = 3, column = 0)
    self.emailField = self.addTextField(text = self.request.email, row = 3, column = 1, width = 35)

    self.addLabel(text = "Project Address:", row = 4, column = 0)
    self.addressField = self.addTextField(text = self.request.projectAddress, row = 4, column = 1, width = 35)

    self.addLabel(text = "Project State:", row = 5, column = 0)
    stateNames = ["Select State"]
    for stateName in STATE_TAX_RATES:
      stateNames.append(stateName)
    self.stateBox = self.addCombobox(text = self.request.stateName, values = stateNames, row = 5, column = 1)
    self.stateBox.setText(self.request.stateName)

    self.addLabel(text = "Service Selection", row = 6, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))

    servicePanel = self.addPanel(row = 7, column = 0, columnspan = 2)
    servicePanel.addButton(text = "Add Service", row = 0, column = 0, command = self.addService)
    servicePanel.addButton(text = "Remove Service", row = 0, column = 1, command = self.removeService)
    servicePanel.addButton(text = "View Selected Services", row = 0, column = 2, command = self.viewSelectedServices)

    self.addLabel(text = "Project Notes", row = 8, column = 0, columnspan = 2, sticky = "NSEW", font = ("Arial", 12, "bold"))
    self.notesArea = self.addTextArea(self.request.projectNotes, row = 9, column = 0, columnspan = 2, width = 55, height = 4)

    self.outputArea = self.addTextArea(self.getSelectedServicesText(), row = 0, column = 2, rowspan = 10, width = 65, height = 24)

    actionPanel = self.addPanel(row = 10, column = 0, columnspan = 3)
    actionPanel.addButton(text = "View Services", row = 0, column = 0, command = self.viewServices)
    actionPanel.addButton(text = "Save Changes", row = 0, column = 1, command = self.saveRequest)
    actionPanel.addButton(text = "Cancel", row = 0, column = 2, command = self.cancel)

  def viewServices(self):
    # display services that can be added to the request
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
    else:
      result = "Available Construction Services:\n\n"
      result += "{:<3} {:<24} {:<10} {:<14} {:<30}\n".format("#", "Service", "Category", "Estimate", "Description")
      for i in range(len(self.services)):
        service = self.services[i]
        result += "{:<3} {:<24} {:<10} ${:<13,.2f} {:<30}\n".format(i + 1, service.name, service.category, service.clientPrice, service.description)
      self.outputArea.setText(result)

  def addService(self):
    # add a service to the request by number
    self.services = loadServices()
    if len(self.services) == 0:
      self.outputArea.setText("No construction services were found.")
      return

    self.viewServices()
    target = self.prompterBox(title = "Add Service", promptString = "Enter service number:")
    if target == "" or target is None:
      return

    target = target.strip()
    if target == "":
      self.messageBox(title = "Error", message = "Enter a service number.")
      return

    targetIndex = -1
    if target.isdigit():
      serviceNumber = int(target) - 1
      if serviceNumber >= 0 and serviceNumber < len(self.services):
        targetIndex = serviceNumber
    else:
      self.messageBox(title = "Error", message = "Enter a service number.")
      return

    if targetIndex == -1:
      self.messageBox(title = "Error", message = "Service number not found.")
      return

    selectedService = self.services[targetIndex]
    alreadySelected = False
    for service in self.selectedServices:
      if service.name.lower() == selectedService.name.lower():
        alreadySelected = True

    if alreadySelected:
      self.messageBox(title = "Error", message = "That service is already in the request.")
      return

    self.selectedServices.append(selectedService)
    self.outputArea.setText("Added: " + selectedService.name + "\n\n" + self.getSelectedServicesText())

  def removeService(self):
    # remove a selected service from the request
    if len(self.selectedServices) == 0:
      self.outputArea.setText("No services have been selected.")
      return

    self.outputArea.setText(self.getSelectedServicesText())
    target = self.prompterBox(title = "Remove Service", promptString = "Enter selected service number:")
    if target == "" or target is None:
      return

    target = target.strip()
    if not target.isdigit():
      self.messageBox(title = "Error", message = "Enter a selected service number.")
      return

    selectedNumber = int(target) - 1
    if selectedNumber < 0 or selectedNumber >= len(self.selectedServices):
      self.messageBox(title = "Error", message = "Selected service number not found.")
      return

    removedService = self.selectedServices.pop(selectedNumber)
    self.outputArea.setText("Removed: " + removedService.name + "\n\n" + self.getSelectedServicesText())

  def viewSelectedServices(self):
    # display services already selected for the request
    self.outputArea.setText(self.getSelectedServicesText())

  def getSelectedServicesText(self):
    result = "Selected Services:\n"
    if len(self.selectedServices) == 0:
      result += "No services selected."
    else:
      for i in range(len(self.selectedServices)):
        service = self.selectedServices[i]
        result += "{}. {} - ${:,.2f}\n".format(i + 1, service.name, service.clientPrice)
    return result

  def saveRequest(self):
    # validate and save quote request changes
    clientName = self.clientNameField.getText().strip()
    phone = self.phoneField.getText().strip()
    email = self.emailField.getText().strip()
    projectAddress = self.addressField.getText().strip()
    projectNotes = self.notesArea.getText().strip()
    stateName = self.stateBox.getText()

    if clientName == "" or phone == "" or email == "" or projectAddress == "":
      self.messageBox(title = "Error", message = "Client name, phone, email, and project address are required.")
      return

    if stateName not in STATE_TAX_RATES:
      self.messageBox(title = "Error", message = "Please select a state from the list.")
      return

    if len(self.selectedServices) == 0:
      self.messageBox(title = "Error", message = "Add at least one service before saving.")
      return

    if projectNotes == "":
      projectNotes = "No project notes entered."

    estimate = Total(self.selectedServices, stateName)
    self.requests[self.requestIndex] = QuoteRequest(clientName, phone, email, projectAddress, self.selectedServices, projectNotes, stateName, estimate.getSubtotal(), estimate.getTax(), estimate.getTotal())
    saveQuoteRequests(self.requests)
    startLogThread("MANAGER", "Quote request updated: " + clientName)

    self.messageBox(title = "Request Saved", message = "Quote request updated for " + clientName + ".")
    self.master.destroy()
    ManagerGUI().mainloop()

  def cancel(self):
    # return to manager mode
    self.master.destroy()
    ManagerGUI().mainloop()

def startGui():
  """Start the main menu GUI."""
  writeLogBlock("RUN STARTED: {}\n\n".format(ctime()))
  MainMenuGUI().mainloop()
  waitForLogThreads()
  writeLogBlock("\nRUN ENDED: {}\n\n----------------------------------------\n\n".format(ctime()))
