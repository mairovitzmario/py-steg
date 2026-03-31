from models import PNGParser
from utils import conversions

class Steganography:
    def __init__(self, image_url, message=None):
        self.image_url = image_url
        self.message = message
        self.png = PNGParser(image_url)
    
    def show(self):
        pass

    def hide(self):
        if self.message == None:
            raise ValueError("Message is required for hiding")

        altered_png_data = b''
        msg_bits = conversions.str_to_bits(self.message)
        msg_bits = conversions.int_to_bits(len(msg_bits)) + msg_bits
        msg_offset = 0
