from models.PNGParser import PNGParser
from utils import conversions

class Steganography:
    def __init__(self, image_url, message=None):
        self.image_url = image_url
        self.message = message
        self.png: PNGParser = PNGParser(image_url)
    
    def show(self):
        bitmap = self.png.decompress()
        flattened_bitmap = self.png.flatten_bitmap(bitmap)
        
        msg_length_bits = []
        for b in flattened_bitmap[:16]:
            msg_length_bits.append(b & 1)
        msg_length = conversions.bits_to_int(msg_length_bits)

        msg_bits = []
        for b in flattened_bitmap[16:msg_length+16]:
            msg_bits.append(b & 1)

        return conversions.bits_to_str(msg_bits)
        


    def hide(self):
        if self.message == None:
            raise ValueError("Message is required for hiding")

        msg_bits = conversions.str_to_bits(self.message)

        msg_bits = conversions.int_to_bits(len(msg_bits), byte_count=2) + msg_bits
        msg_offset = 0

        original_bitmap = self.png.decompress()

        new_bitmap = self.png.flatten_bitmap(original_bitmap)
        for i in range(len(new_bitmap)):
            b = new_bitmap[i]
            b = (b & (~1)) | msg_bits[msg_offset]
            new_bitmap[i] = b
            msg_offset +=1
            if msg_offset == len(msg_bits):
                break
        
        new_bitmap = self.png.unflatten_bitmap(new_bitmap)

        return self.png.compress(new_bitmap)
            
