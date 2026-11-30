import sys
import numpy as np
import matplotlib.pyplot as plt

#-------------------------------
def ascii_coder(name):
    bit = ""

    for i in name:
        bit += str(format(ord(i), '08b'))
    
    return bit
#-------------------------------

#-------------------------------
def crc(data, gen, add_zeros):
    if add_zeros:
        data += '0' * (len(gen) - 1)
    temp = list(data)
    for i in range(len(temp) - len(gen) + 1):
        if temp[i] == '1':
            for j in range(len(gen)):
                temp[i + j] = '1' if temp[i + j] != gen[j] else '0'
    return ''.join(temp[-(len(gen) - 1):])
#-------------------------------

#-------------------------------
def gold():
    gl = []
    x_b = 10 
    y_b = 17 
    mask = 31 

    for i in range(31):
        fb_x = ((x_b >> 3) & 1) ^ (x_b & 1)
        fb_y = ((y_b >> 1) & 1) ^ (y_b & 1)
        gl.append((x_b & 1) ^ (y_b & 1))
        x_b = ((x_b >> 1) | (fb_x << 4)) & mask
        y_b = ((y_b >> 1) | (fb_y << 4)) & mask

    return gl
#-------------------------------

Name = input("Введите свое имя латиницей: ")
if not (Name.isascii() and Name.replace(" ", "").isalpha()):
    print("Нужно ввести ЛАТИНИЦЕЙ (буквы и пробелы)")
    sys.exit(1)

N = 10

bit_str = ascii_coder(Name)
bit_int = np.array([int(x) for x in bit_str], dtype=int)

print(f'Начальаня битовая последовательность: <{bit_str}>')

gen = '11011110'

code = crc(bit_str, gen, True)
print(f'CRC: <{code}>')

code_gold = ''.join(map(str, gold()))
print(f'Код Голда: <{code_gold}>')

packet = code_gold + bit_str + code
packet_int = np.array([int(c) for c in packet], dtype=int)
print(f'Итоговая последовательгость: <{packet}>')

upsampling = ''
for x in packet:
    upsampling += x * N

#------------График битов------------
plt.subplot(3, 1, 1)
plt.step([x for x in range(len(bit_int))], bit_int, where='post')
plt.title('Начальная последовательность')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-----------------------------------

#-----------График итоговой пследовательности-------------
plt.subplot(3, 1, 2)
plt.step([int(x) for x in range(len(packet))], packet_int, where='post')
plt.title('Gold + Начальная последовательность + CRC')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#--------------------------------------------------------

#----------Upsampling-----------
plt.subplot(3, 1, 3)
plt.step([x for x in range(len(upsampling))], [int(x) for x in upsampling], where='post')
plt.title('upsampling')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-------------------------------
plt.tight_layout()
plt.show()
