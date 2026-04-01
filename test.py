from models.PNGParser import PNGParser
from models.Steganography import Steganography

png = PNGParser('files/cat.png')
bmp = png.decompress()

result = png.compress(bmp)

with open('files/rez.png', 'wb') as f:
    f.write(result)


# steg = Steganography('files/image.png', 'acesta este un test')

# rez = steg.hide()

# with open('files/rez.png', 'wb') as f:
#     f.write(rez)

# steg2 = Steganography('files/rez.png')
# rez = steg2.show()
# print(rez)