"""

Program: construction_images.py
Author: Austin Wells
Last date modified: 05/01/26

The purpose of this program is to create a construction company logo and save it as a GIF.

"""
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(SCRIPT_DIR, "assets")
LOGO_FILE = os.path.join(ASSET_DIR, "Construction_Logo.gif")

def drawRectangle(image, x1, y1, x2, y2, color):
  for y in range(y1, y2 + 1):
    for x in range(x1, x2 + 1):
      if 0 <= x < image.getWidth() and 0 <= y < image.getHeight():
        image.setPixel(x, y, color)

def drawRoof(image, xCenter, yTop, width, height, color):
  halfWidth = width // 2
  for y in range(height):
    rowWidth = int((y / height) * halfWidth)
    drawRectangle(image, xCenter - rowWidth, yTop + y, xCenter + rowWidth, yTop + y, color)

def createConstructionLogo(fileName):
  from dependencies.images import Image

  image = Image(500, 140)

  # background and base
  drawRectangle(image, 0, 0, 499, 139, (27, 47, 72))
  drawRectangle(image, 0, 105, 499, 139, (105, 116, 125))
  drawRectangle(image, 0, 100, 499, 108, (239, 176, 55))

  # centered construction house
  drawRoof(image, 250, 22, 170, 58, (239, 176, 55))
  drawRectangle(image, 170, 78, 330, 118, (232, 236, 239))
  drawRectangle(image, 236, 92, 264, 118, (64, 82, 100))
  drawRectangle(image, 185, 88, 213, 104, (83, 140, 198))
  drawRectangle(image, 287, 88, 315, 104, (83, 140, 198))
  drawRectangle(image, 163, 118, 337, 124, (239, 176, 55))

  image.save(fileName)

def main():
  """Create the logo as a stand-alone program."""
  createConstructionLogo(LOGO_FILE)

if __name__ == "__main__":
  main()
