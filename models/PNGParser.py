import zlib
from typing import Iterator

class PNGParser:
    __BPP_MAP = {
    0: 1, # Grayscale
    2: 3, # RGB
    3: 1, # Palette/Indexed
    4: 2, # Grayscale + Alpha
    6: 4  # RGBA
    }

    def __init__(self, image_url):
        self.header, self.content = self.read_image(image_url)
        self.ihdr, self.data_chunks, self.iend = self.get_chunks()
        self.width = int.from_bytes(self.ihdr[2][:4])
        self.bpp = self.__BPP_MAP[int.from_bytes(self.ihdr[2][9:10])] # get color type and map it to bpp


    def read_image(self, image_url: str) -> tuple[bytes, bytes]:
        """
        Function that reads the bytes from the given image path
        Returns: header (first 8 bytes), content (the PNG chunks)
        """
        PNG_HEADER = b'\x89PNG\x0d\x0a\x1a\x0a'

        try:
            with open(image_url, 'rb') as f:
                data = f.read()
                data_header = data[:8]

                if data_header != PNG_HEADER:
                    raise ValueError()

        except FileNotFoundError:
            raise FileNotFoundError(f'File <{image_url}> not found')
        except ValueError:
            raise ValueError(f'Invalid file type. Only PNG is supported')

        return data[:8], data[8:]
    

    def __get_chunks(self) -> Iterator[tuple[bytes, bytes, bytes, bytes]]:
        """
        Generator that yields each chunk 1 by 1
        Returns: chunk_length, chunk_type, chunk_data, checksum
        """
        offset = 0

        while offset < len(self.content):
            _chunk_length = self.content[offset:offset+4] 
            chunk_length = int.from_bytes(_chunk_length, 'big')
            offset+=4
            
            _type = self.content[offset:offset+4]
            offset+=4

            chunk_data = self.content[offset:offset+chunk_length]
            offset += chunk_length
          
            _crc = self.content[offset:offset+4]
            offset+=4    

            yield (_chunk_length, _type, chunk_data,  _crc)
    

    def get_chunks(self):
        chunks = list(self.__get_chunks())
        ihdr = chunks[0]
        iend = chunks[-1]
        data_chunks = chunks[1:-1]

        return ihdr, data_chunks, iend

    def __flatten_chunk(self, chunk):
        return b''.join(chunk)
    
    def flatten_bitmap(self, bitmap):
        return bytearray(self.__flatten_chunk(bitmap))
    
    def unflatten_bitmap(self, flattened_bitmap: bytes | bytearray, with_filter_byte: bool = 0):
        # row_len = 1<=filter byte> + width*bpp 
        print('unflattened')
        print(len(flattened_bitmap))
        print(flattened_bitmap[0:1])
        row_len = self.width * self.bpp + with_filter_byte
        
        bitmap = [flattened_bitmap[i:i+row_len] for i in range(0, len(flattened_bitmap), row_len)]
        print(len(bitmap[0]))
        print(len(bitmap))
        return bitmap
        

    def decompress(self) -> bytes:
        """
        Decompresses image given in constructor and returns the pixel bitmap
        Returns: IDAT chunks bitmap of ONLY pixels
        """

        def paeth_predictor(a, b, c):
            p = a + b - c
            pa = abs(p - a)
            pb = abs(p - b)
            pc = abs(p - c)
            if pa <= pb and pa <= pc:
                return a
            elif pb <= pc:
                return b
            else:
                return c

        def unfilter(bitmap):
            new_bitmap = []

            for i in range(len(bitmap)):
                filter_type = bitmap[i][0]
                row = bitmap[i][1:]  
                new_row = bytearray()

                for j in range(len(row)):
                    a = new_row[j - self.bpp] if j >= self.bpp else 0
                    b = new_bitmap[i - 1][j] if i > 0 else 0
                    c = new_bitmap[i - 1][j - self.bpp] if (i > 0 and j >= self.bpp) else 0

                    x = row[j]

                    if filter_type == 0:     
                        new_row.append(x)
                    elif filter_type == 1:  
                        new_row.append((x + a) % 256)
                    elif filter_type == 2:  
                        new_row.append((x + b) % 256)
                    elif filter_type == 3:  
                        new_row.append((x + (a + b) // 2) % 256)
                    elif filter_type == 4:  
                        new_row.append((x + paeth_predictor(a, b, c)) % 256)

                new_bitmap.append(bytes(new_row))

            return new_bitmap
        
        # first get all IDATs and add them together
        idat_chunks_list = [chunk[2] for chunk in self.data_chunks if chunk[1] == b'IDAT']
        idat_chunks_blob = self.__flatten_chunk(idat_chunks_list)
        
        # decompress
        decompressed_idat_blob = zlib.decompress(idat_chunks_blob)
        
        # now turn it into matrix
        bitmap = self.unflatten_bitmap(decompressed_idat_blob, with_filter_byte=1)
        bitmap = unfilter(bitmap)

        return bitmap

    def compress(self, decompressed_bit_map) -> bytes: 
        """
        Uses a given pixel bitmap and the constructor's image headers and other chunks != IDAT
        returns: new full image
        """
        # Add filter type 0 each row
        decompressed_bit_map = [b'\x00' + row for row in decompressed_bit_map]

        # put everythink in one big IDAT chunk
        blob = self.__flatten_chunk(decompressed_bit_map)
        compressed_blob = zlib.compress(blob)

        length_b = len(compressed_blob).to_bytes(4)
        type_b = b'IDAT'
        crc_b = zlib.crc32(type_b+compressed_blob).to_bytes(4)

        idat_chunk = length_b + type_b + compressed_blob + crc_b

        filtered_chunks = [chunk for chunk in self.data_chunks if chunk[1] != b'IDAT']
        filtered_chunks = self.__flatten_chunk(filtered_chunks)
        new_png = self.header + self.__flatten_chunk(self.ihdr) + filtered_chunks + idat_chunk + self.__flatten_chunk(self.iend)

        return new_png