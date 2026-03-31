import sys
from utils import conversions
import zlib




    
def hide_message_png(png_data, msg):
    altered_png_data = b''
    msg_bits = conversions.str_to_bits(msg)
    msg_bits = conversions.int_to_bits(len(msg_bits)) + msg_bits
    msg_ix = 0

    chunks = list(parse_chunk(png_data))
    idat_chunk_contents = [chunk[3] for chunk in chunks if chunk[1]=='IDAT']



if (sys.argv[1] not in ['hide', 'show']) or (sys.argv[1] == 'hide' and len(sys.argv)!=4) or (sys.argv[1] == 'show' and len(sys.argv)!=3):
    print(f'Usage:')
    print(f'{sys.argv[0]} hide [host_image] [message_to_hide]')
    print(f'{sys.argv[0]} show [host_image]')

host_image = sys.argv[1]
hidden_message = sys.argv[2]


header, data = get_data_png(host_image)
altered_data = hide_message_png(data, hidden_message)

new_img = header + altered_data

with open('rez.png', 'wb') as f:
    f.write(new_img)
