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

#------------------------------
def ascii_de_coder(name):
    text = ''

    for i in range(0, len(name), 8):
        text += chr(int(name[i:i+8], 2))

    return text
#------------------------------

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

#------------------------------
def korr(signal, gold_int):
    gold_up = np.repeat(np.array(gold_int, dtype=float), N)
    gold_pm = 2.0 * gold_up - 1.0
    cor = np.correlate(signal, gold_pm, mode='valid')
    
    idx_max = np.argmax(cor)

    signal = signal[idx_max:]

    return cor, idx_max, signal
#------------------------------

#------------------------------
def accumulation(sig, max_el):
    pik = []
    count = 0
    p = 5
    for i in range(len(sig)):
        count += sig[i]
        if (i+1) % 10 == 0:
            pik.append(1 if count > p else 0)
            count = 0
    pik = pik[:max_el]
    return pik
#------------------------------

def spectrum(x, fs):
    K = len(x)
    X = np.fft.fft(x)

    S = np.abs(X)[:K // 2]

    f = np.fft.fftfreq(K, d=1/fs)[:K // 2]
    return f, S

#---------------------------------------------------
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
code_gold_int = [int(x) for x in code_gold]
print(f'Код Голда: <{code_gold}>')

packet = code_gold + bit_str + code
packet_int = np.array([int(c) for c in packet], dtype=int)
print(f'Итоговая последовательгость: <{packet}>')

upsampling = ''
for x in packet:
    upsampling += x * N

zero = [0] * (2*len(upsampling))
shift = int(input(f'Введите значение сдвига от 0 до {len(upsampling)}: '))
if not (0 <= shift <= len(upsampling)):
    print("Сдвиг вне диапазона!")
    sys.exit(1)

for i in range(shift, (len(upsampling) + shift)):
    zero[i] = int(upsampling[i - shift])

sigma = float(input('Введите σ: '))

#Матодидание 0(loc)  
norm = np.random.normal(loc=0, scale=sigma, size=len(zero))
noisy = zero + norm
#----------------------------------------------------------

#-----------------Прием---------------------------

cor_value, idx_max, signal = korr(noisy, code_gold_int)
pik = accumulation(signal, len(packet))
print(f'Количество символов до добавления шума {len(packet)}')
print(f'Количество символов после добавления шума и расшифровки: {len(pik)}')

osnCrc = ''.join(map(str, pik[len(code_gold_int):]))

check = crc(osnCrc, gen, False)
if check == '0' * (len(gen) - 1):
    print("Ошибок нет")
    osn = osnCrc[:len(osnCrc)-7:]

    text = ascii_de_coder(osn)

    print(f'Полученное сообщение: {text}')

else:
    print("Обнаружена ошибка!")


#---------------------------------------------

#--------------Спектры------------------------

f_tx, S_tx = spectrum(zero, N)      # передаваемый
f_rx, S_rx = spectrum(noisy,  N)


sig_short = np.repeat(packet_int, N // 2)
sig_mid   = np.repeat(packet_int, N)
sig_long  = np.repeat(packet_int, 2 * N)

f1, S1 = spectrum(sig_short, N)
f2, S2 = spectrum(sig_mid,   N)
f3, S3 = spectrum(sig_long,  N)

#---------------------------------------------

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

#--------------------------------------------------------

#----------Добавил со сдвигом-----------
plt.subplot(3, 1, 1)
plt.step([x for x in range(len(zero))], zero, where='post')
plt.title('Shift')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-------------------------------

#----------С шумом-----------
plt.subplot(3, 1, 2)
plt.step([x for x in range(len(noisy))], noisy, where='post')
plt.title('Шум')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-------------------------------

#----------С шумом-----------
plt.subplot(3, 1, 3)
plt.step([x for x in range(len(cor_value))], cor_value, where='post')
plt.title('Кореляция')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-------------------------------


plt.tight_layout()
plt.show()

#----------Пики----------
plt.subplot(1, 1, 1)
plt.step([x for x in range(len(pik))], pik, where='post')
plt.title('Пики после суммы')
plt.xlabel('Номер бита')
plt.ylabel('bit')
plt.grid(True)
#-------------------------------

plt.tight_layout()
plt.show()

# ----------Три спектра на одном графике----------
plt.figure(figsize=(10, 5))
plt.plot(f1, S1, label='N/2 = 5 отсчётов на символ')
plt.plot(f2, S2, label='N = 10 отсчётов на символ')
plt.plot(f3, S3, label='2N = 20 отсчётов на символ')
plt.title('Спектры сигналов с разной длительностью символа')
plt.xlabel('Частота, Гц')
plt.ylabel('Амплитуда')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


plt.subplot(2, 1, 1)
plt.plot(f_tx, S_tx)
plt.title('Спектр передаваемого сигнала')
plt.xlabel('Частота, Гц')
plt.ylabel('Амплитуда')
plt.grid(True)

plt.subplot(2, 1, 2)
plt.plot(f_rx, S_rx)
plt.title('Спектр принятого сигнала (зашумленного)')
plt.xlabel('Частота, Гц')
plt.ylabel('Амплитуда')
plt.grid(True)

plt.tight_layout()
plt.show()



