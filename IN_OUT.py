import sys

def main():
    name = input('Pass the plaintext file name: ')
    if sys.argv[1] == 'e' or sys.argv[1].lower() == 'encode':
        Encode(name)
    elif sys.argv[1] == 'd' or sys.argv[1].lower() == 'decode':
        Decode(name)

def checkText(title: str) -> None:
    if title[-1:-4:-1] != 'txt':
        raise TypeError('File format is not txt')
    return True


def Encode(plainText: int) -> None:
    with open(plainText,'r',encoding='utf-8') as file ,open('x_encoded.txt','a') as code :
        for line2 in file:
            line = line2.upper().rstrip()
            line = line.encode('utf-8')
            encoded = ''
            counter = 0
            for byte in line:
                # print(line2[counter])
                # print(byte)
                # print(bin(byte)[2:])
                code.write(f'{byte:08b}')
                # counter += 1
            code.write('\n')
            # print(encoded)
            # print()
            # code.write(f'{encoded}\n')
          


def Decode(encoded: str) -> None:

    with open(encoded,'r') as encoded, open('x.txt','a',encoding='utf-8') as decoded:
        for line in encoded:
            line = line.rstrip()
            n = len(line)
            j = 0
            line2 = ''
            for i in range(1,int(n/8)):
                i = 8*i
                byte = line[j:i]
                l = chr(int(byte,base = 2))
                decoded.write(l)
                line2 += l
                
                j = i
            decoded.write('\n')


if __name__ == '__main__':
    main()


