def str_to_bits(txt: str) -> list[bool]:
    bits_arr = []
    for ch in txt:
        int_ch = ord(ch)
        bits_ch = []
        while int_ch > 0:
            bits_ch.append(int_ch%2)
            int_ch//=2
        bits_ch = ([0] * (8 - len(bits_ch))) + bits_ch[::-1]
        bits_arr += bits_ch
    return bits_arr

def bits_to_str(bits_arr: list[bool]) -> str:
    txt = ''
    while bits_arr:
        ch_lst = bits_arr[:8]
        bits_arr = bits_arr[8:]
        ch_int = 0
        for i,x in enumerate(ch_lst[::-1]):
            ch_int += (2**i * x)
        txt += chr(ch_int)
    return txt

if __name__ == '__main__':
    test_cases = ['abcd', 'mario e smecher', '123 eu sunt \n un-- ,.,.,. smecher \n da']
    for case in test_cases:
        print(case, (case == bits_to_str(str_to_bits(case))))
        print()
         
