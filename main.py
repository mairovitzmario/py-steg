import sys
from models.Steganography import Steganography

if (sys.argv[1] not in ['hide', 'show']) or (sys.argv[1] == 'hide' and len(sys.argv)!=4) or (sys.argv[1] == 'show' and len(sys.argv)!=3):
    print(f'Usage:')
    print(f'{sys.argv[0]} hide [host_image] [message_to_hide]')
    print(f'{sys.argv[0]} show [host_image]')
    sys.exit(1)

choice = sys.argv[1]
host_image_url = sys.argv[2]
try:
    message = sys.argv[3]
except IndexError:
    message = None

steg = Steganography(host_image_url, message)

if choice == 'hide':
    img = steg.hide()
    with open('hidden.png', 'wb') as f:
        f.write(img)
else:
    msg = steg.show()
    print(msg)
