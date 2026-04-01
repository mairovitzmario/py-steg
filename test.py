from models.PNGParser import PNGParser
from models.Steganography import Steganography

# png = PNGParser('files/image.png')
# bmp = png.decompress()
# result = png.compress(bmp)

# with open('files/rez.png', 'wb') as f:
#     f.write(result)


steg = Steganography('files/image.png', 'ggg')

rez = steg.hide()

with open('files/rez.png', 'wb') as f:
    f.write(rez)