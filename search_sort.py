"""

Program: search_sort.py
Author: Austin Wells
Last date modified: 05/02/26

The purpose of this program is to search and sort construction company records.

"""

def getSortValue(item, sortType):
  """Return the value used for sorting."""
  if sortType == "serviceName":
    return item.name.lower()
  elif sortType == "serviceCost":
    return item.cost
  elif sortType == "serviceClientPrice":
    return item.clientPrice
  else:
    return ""

def bubbleSort(items, sortType):
  """Bubble sort algorithm."""
  sortedItems = []
  for item in items:
    sortedItems.append(item)

  indexingLength = len(sortedItems) - 1
  isSorted = False

  while not isSorted:
    isSorted = True
    for i in range(0, indexingLength):
      if getSortValue(sortedItems[i], sortType) > getSortValue(sortedItems[i + 1], sortType):
        isSorted = False
        sortedItems[i], sortedItems[i + 1] = sortedItems[i + 1], sortedItems[i]

  return sortedItems

def sequentialSearchServices(keyword, services):
  """Search services by keyword."""
  results = []
  keyword = keyword.lower()

  for service in services:
    if keyword in service.name.lower() or keyword in service.category.lower() or keyword in service.description.lower():
      results.append(service)

  return results

def sequentialSearchRequests(keyword, requests):
  """Search quote requests by keyword."""
  results = []
  keyword = keyword.lower()

  for request in requests:
    if keyword in request.clientName.lower() or keyword in request.projectAddress.lower() or keyword in request.getServiceNames().lower():
      results.append(request)

  return results

def bubbleSortServicesByName(services):
  """Sort services by name using bubble sort."""
  return bubbleSort(services, "serviceName")

def bubbleSortServicesByCost(services):
  """Sort services by cost using bubble sort."""
  return bubbleSort(services, "serviceCost")

def bubbleSortServicesByClientPrice(services):
  """Sort services by client price using bubble sort."""
  return bubbleSort(services, "serviceClientPrice")
