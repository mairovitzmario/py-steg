from models.PNGParser import PNGParser

png = PNGParser('files/image.png')
bmp = png.decompress()
result = png.compress(bmp)

with open('files/rez.png', 'wb') as f:
    f.write(result)
