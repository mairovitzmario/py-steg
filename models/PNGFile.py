class PNGFile:
    def __init__(self, image_url):
        self.header, self.content = self.get_data_png(image_url)
    
    def get_data_png(self, image_url):
        PNG_HEADER = b'\x89PNG\x0d\x0a\x1a\x0a'

        try:
            with open(image_url, 'rb') as f:
                data = f.read()
                data_header = data[:8]

                if data_header != PNG_HEADER:
                    raise ValueError()

        except FileNotFoundError:
            print(f'File <{image_url}> not found')
        except ValueError:
            print(f'Invalid file type. Only PNG is supported')

        return data[:8], data[8:]
    
    def parse_chunk(self):
        tmp_content = self.content
        
        while tmp_content:
            _chunk_length = tmp_content[:4] 
            chunk_length = int.from_bytes(_chunk_length, 'big')
            tmp_content = tmp_content[4:]

            _type = tmp_content[:4]
            tmp_content = tmp_content[4:]

            chunk_data = tmp_content[:chunk_length]
            tmp_content = tmp_content[chunk_length:]

            _crc = tmp_content[:4]
            tmp_content = tmp_content[4:]
    

            yield (_chunk_length, _type, chunk_data,  _crc)