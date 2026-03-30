import sys
from utils import conversions
import zlib

def get_data_png(img):
    PNG_HEADER = b'\x89PNG\x0d\x0a\x1a\x0a'

    try:
        with open(img, 'rb') as f:
            data = f.read()
            data_header = data[:8]

            if data_header != PNG_HEADER:
                raise ValueError()

    except FileNotFoundError:
        print(f'File <{img}> not found')
    except ValueError:
        print(f'Invalid file type. Only PNG is supported')

    return data[:8], data[8:]

def parse_chunk(png_data):
    while png_data:
        _chunk_length = png_data[:4] 
        chunk_length = int.from_bytes(_chunk_length, 'big')
        png_data = png_data[4:]

        _type = png_data[:4]
        png_data = png_data[4:]

        chunk_data = png_data[:chunk_length]
        png_data = png_data[chunk_length:]

        _crc = png_data[:4]
        png_data = png_data[4:]
 

        yield chunk_data, _chunk_length, _type
    
def hide_message_png(png_data, msg):
    altered_png_data = b''
    msg_bits = conversions.str_to_bits(msg)
    msg_bits = conversions.int_to_bits(len(msg_bits)) + msg_bits
    msg_ix = 0
    for chunk_data, _chunk_length, _type in parse_chunk(png_data):
        altered_png_data += (_chunk_length + _type)
        new_chunk_data = b''
        for b in chunk_data:
            if msg_ix < len(msg_bits):
                new_b: int = (b & ~1) | msg_bits[msg_ix]
                new_chunk_data+= new_b.to_bytes()
                msg_ix+=1
            else:
                new_chunk_data += b.to_bytes()

        altered_png_data += new_chunk_data
        new_crc = zlib.crc32(_type + new_chunk_data) & 0xFFFFFFFF
        altered_png_data += new_crc.to_bytes(4)
    return altered_png_data



if len(sys.argv) < 3:
    print(f'Usage: {sys.argv[0]} [host_image] [message_to_hide]')

host_image = sys.argv[1]
hidden_message = sys.argv[2]


header, data = get_data_png(host_image)
altered_data = hide_message_png(data, hidden_message)

new_img = header + altered_data

with open('rez.png', 'wb') as f:
    f.write(new_img)
