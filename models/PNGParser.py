import zlib
from typing import Iterator

class PNGParser:
    def __init__(self, image_url):
        self.header, self.content = self.read_image(image_url)
        self.ihdr, self.data_chunks, self.iend = self.get_chunks()
        self.width = int.from_bytes(self.ihdr[2][:4])
        self.color_type = int.from_bytes(self.ihdr[2][9:10])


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

    
    def decompress(self) -> bytes:
        
        def unfilter():
            pass
        
        # first get all IDATs and add them together
        idat_chunks_list = [chunk[2] for chunk in self.data_chunks if chunk[1] == b'IDAT']
        idat_chunks_blob = b''.join(idat_chunks_list)
        
        decompressed_idat_blob = zlib.decompress(idat_chunks_blob)
         
    


    def compress(self, decompressed_idat_chunks) -> bytes: 
        pass