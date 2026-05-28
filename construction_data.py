"""

Program: construction_data.py
Author: Austin Wells
Last date modified: 05/02/26

The purpose of this program is to provide data for the construction GUI. It includes a dictionary of state sales tax rates and classes for service items, quote requests, and total calculations.

"""

# state sales tax for all 50 states
STATE_TAX_RATES = {
  "Alabama": 0.0400,
  "Alaska": 0.0000,
  "Arizona": 0.0560,
  "Arkansas": 0.0650,
  "California": 0.0725,
  "Colorado": 0.0290,
  "Connecticut": 0.0635,
  "Delaware": 0.0000,
  "Florida": 0.0600,
  "Georgia": 0.0400,
  "Hawaii": 0.0400,
  "Idaho": 0.0600,
  "Illinois": 0.0625,
  "Indiana": 0.0700,
  "Iowa": 0.0600,
  "Kansas": 0.0650,
  "Kentucky": 0.0600,
  "Louisiana": 0.0500,
  "Maine": 0.0550,
  "Maryland": 0.0600,
  "Massachusetts": 0.0625,
  "Michigan": 0.0600,
  "Minnesota": 0.06875,
  "Mississippi": 0.0700,
  "Missouri": 0.04225,
  "Montana": 0.0000,
  "Nebraska": 0.0550,
  "Nevada": 0.0685,
  "New Hampshire": 0.0000,
  "New Jersey": 0.06625,
  "New Mexico": 0.04875,
  "New York": 0.0400,
  "North Carolina": 0.0475,
  "North Dakota": 0.0500,
  "Ohio": 0.0575,
  "Oklahoma": 0.0450,
  "Oregon": 0.0000,
  "Pennsylvania": 0.0600,
  "Rhode Island": 0.0700,
  "South Carolina": 0.0600,
  "South Dakota": 0.0420,
  "Tennessee": 0.0700,
  "Texas": 0.0625,
  "Utah": 0.0610,
  "Vermont": 0.0600,
  "Virginia": 0.0530,
  "Washington": 0.0650,
  "West Virginia": 0.0600,
  "Wisconsin": 0.0500,
  "Wyoming": 0.0400
}

"""Classes"""

class ServiceItem(object):
  def __init__(self, name, category, cost, clientPrice, description):
    self.name = name
    self.category = category
    self.cost = cost
    self.clientPrice = clientPrice
    self.description = description

  def __str__(self):
    result = "Service: {}".format(self.name)
    result += "\n\nCategory: {}".format(self.category)
    result += "\nCost: ${:,.2f}".format(self.cost)
    result += "\nClient Price: ${:,.2f}".format(self.clientPrice)
    result += "\n\nDescription:\n{}".format(self.description)
    return result

class QuoteRequest(object):
  def __init__(self, clientName, phone, email, projectAddress, services, projectNotes, stateName, subtotal, tax, total):
    self.clientName = clientName
    self.phone = phone
    self.email = email
    self.projectAddress = projectAddress
    self.services = services
    self.projectNotes = projectNotes
    self.stateName = stateName
    self.subtotal = subtotal
    self.tax = tax
    self.total = total

  def getServiceNames(self):
    result = ""
    for service in self.services:
      if result != "":
        result += ", "
      result += service.name
    return result

  def __str__(self):
    result = "Client: {}".format(self.clientName)
    result += "\n\nPhone: {}".format(self.phone)
    result += "\nEmail: {}".format(self.email)
    result += "\nProject Address: {}".format(self.projectAddress)
    result += "\n\nServices:\n{}".format(self.getServiceNames())
    result += "\n\nProject Notes:\n{}".format(self.projectNotes)
    result += "\n\nSubtotal: ${:,.2f}".format(self.subtotal)
    result += "\n{} Sales Tax: ${:,.2f}".format(self.stateName, self.tax)
    result += "\nEstimate Total: ${:,.2f}".format(self.total)
    return result

class Total(object):
  def __init__(self, services, stateName):
    self.services = services
    self.stateName = stateName
    self.taxRate = STATE_TAX_RATES.get(stateName, 0.0)

  def getSubtotal(self):
    subtotal = 0.0
    for service in self.services:
      subtotal += service.clientPrice
    return subtotal

  def getTax(self):
    return self.getSubtotal() * self.taxRate

  def getTotal(self):
    return self.getSubtotal() + self.getTax()

  def __str__(self):
    result = "Subtotal: ${:,.2f}".format(self.getSubtotal())
    result += "\n{} Sales Tax: ${:,.2f}".format(self.stateName, self.getTax())
    result += "\nEstimate Total: ${:,.2f}".format(self.getTotal())
    return result
