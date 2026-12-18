import numpy as np
def DESBlocks(file: str) -> np.array:
    '''
    Output: 64-Bit DES 
    '''
    with open(file, 'r') as encoded:
        for line in encoded:
            line = line.rstrip()
            n = len(line)             # n is 8 multiplier at all 
            numBytes = int(n / 8)     #The number of bytes in a line, we need 8 bytes
            padding = 8 - (numBytes % 8)
            if padding == 0:
                padding = 8            
            padBits = f'{padding:08b}' 
            line += padBits * padding

            while len(line) > 0:
                yield np.array(list(line[:64]),dtype=np.uint8)
                line = line[64:]

            yield None  # to make new line



def Permute(block: np.array , Ptable: np.array) -> np.array:
    '''
    //input(s): 64-bit block as numpy array
             ,the permutation table as numpy array too

    //output(s): permuted numpy array based on the given table 
                 as numpy array
    '''
    idx = Ptable - 1 #broadcasting -1 because tables in Christof book are 1-based indexed
    return block[idx]


IP_TABLE = np.array([58, 50, 42, 34, 26, 18, 10, 2,
                     60, 52, 44, 36, 28, 20, 12, 4,
                     62, 54, 46, 38, 30, 22, 14, 6,
                     64, 56, 48, 40, 32, 24, 16, 8,
                     57, 49, 41, 33, 25, 17, 9, 1,
                     59, 51, 43, 35, 27, 19, 11, 3,
                     61, 53, 45, 37, 29, 21, 13, 5,
                     63, 55, 47, 39, 31, 23, 15, 7])

def IP(table,block):
    '''
    //input(s): 64-bit block as numpy array
             ,the permutation table as numpy array too

    //output(s): permuted 64-bit of the initial permuation based on the given table 
                 as numpy array
    '''

    return Permute(block,table)

def splitBlock(block: np.ndarray) -> tuple:
    return block[:32], block[32:]

E_TABLE = np.array([32, 1, 2, 3, 4, 5,
                    4, 5, 6, 7, 8, 9,
                    8, 9, 10, 11, 12, 13,
                    12, 13, 14, 15, 16, 17,
                    16, 17, 18, 19, 20, 21,
                    20, 21, 22, 23, 24, 25,
                    24, 25, 26, 27, 28, 29,
                    28, 29, 30, 31, 32, 1])

def Expansion(R: np.ndarray) -> np.ndarray:
    '''
    //input(s): R which is the right half of the splitting
    //output: 48-Bit expanded chunk
    '''
    return Permute(R, E_TABLE)

def xorWithKey(expanded: np.ndarray, subkey: np.ndarray) -> np.ndarray:
    '''
    //input(s): Expanded 48-Bit out of expansion system
    //output: 48-Bit chunk
    '''
    return np.bitwise_xor(expanded, subkey)


S_BOXES = [
    # S1
    [[14,4,13,1,2,15,11,8,3,10,6,12,5,9,0,7],
     [0,15,7,4,14,2,13,1,10,6,12,11,9,5,3,8],
     [4,1,14,8,13,6,2,11,15,12,9,7,3,10,5,0],
     [15,12,8,2,4,9,1,7,5,11,3,14,10,0,6,13]],
    # S2
    [[15,1,8,14,6,11,3,4,9,7,2,13,12,0,5,10],
     [3,13,4,7,15,2,8,14,12,0,1,10,6,9,11,5],
     [0,14,7,11,10,4,13,1,5,8,12,6,9,3,2,15],
     [13,8,10,1,3,15,4,2,11,6,7,12,0,5,14,9]],
    # S3
    [[10,0,9,14,6,3,15,5,1,13,12,7,11,4,2,8],
     [13,7,0,9,3,4,6,10,2,8,5,14,12,11,15,1],
     [13,6,4,9,8,15,3,0,11,1,2,12,5,10,14,7],
     [1,10,13,0,6,9,8,7,4,15,14,3,11,5,2,12]],
    # S4
    [[7,13,14,3,0,6,9,10,1,2,8,5,11,12,4,15],
     [13,8,11,5,6,15,0,3,4,7,2,12,1,10,14,9],
     [10,6,9,0,12,11,7,13,15,1,3,14,5,2,8,4],
     [3,15,0,6,10,1,13,8,9,4,5,11,12,7,2,14]],
    # S5
    [[2,12,4,1,7,10,11,6,8,5,3,15,13,0,14,9],
     [14,11,2,12,4,7,13,1,5,0,15,10,3,9,8,6],
     [4,2,1,11,10,13,7,8,15,9,12,5,6,3,0,14],
     [11,8,12,7,1,14,2,13,6,15,0,9,10,4,5,3]],
    # S6
    [[12,1,10,15,9,2,6,8,0,13,3,4,14,7,5,11],
     [10,15,4,2,7,12,9,5,6,1,13,14,0,11,3,8],
     [9,14,15,5,2,8,12,3,7,0,4,10,1,13,11,6],
     [4,3,2,12,9,5,15,10,11,14,1,7,6,0,8,13]],
    # S7
    [[4,11,2,14,15,0,8,13,3,12,9,7,5,10,6,1],
     [13,0,11,7,4,9,1,10,14,3,5,12,2,15,8,6],
     [1,4,11,13,12,3,7,14,10,15,6,8,0,5,9,2],
     [6,11,13,8,1,4,10,7,9,5,0,15,14,2,3,12]],
    # S8
    [[13,2,8,4,6,15,11,1,10,9,3,14,5,0,12,7],
     [1,15,13,8,10,3,7,4,12,5,6,11,0,14,9,2],
     [7,11,4,1,9,12,14,2,0,6,10,13,15,3,5,8],
     [2,1,14,7,4,10,8,13,15,12,9,0,3,5,6,11]]
]
S_BOXES = np.array(S_BOXES)  # shape: (8, 4, 16)

def S_box(SixInput: np.array,table: np.array) -> np.array:
    '''
    //input(s): SixInput which is the 6_Bit as numpy array
                ,table which is the corresponding table
    //output: 4-Bits as numpy array
    '''
    row = int(str.join('',[str(x) for x in [SixInput[0],SixInput[5]]]),2)
    col = int(str.join('',[str(x) for x in SixInput[1:5]]),2)
    
    out = f'{table[row,col]:04b}'

   
    return np.array(list(out),dtype=np.uint8)



def diffusion(input,table):
    '''
    //input(s): input which is the 48 Bits coming from XOR 
                ,table which is the 3 Dimensional table contains all S tables

    //output: 32-Bit as numpy array
    '''
    out = np.array([],dtype=np.uint8)
    TableIDX = 0
    for i in range(0,48,6):
        FourOut = S_box(input[i:i+6],table[TableIDX])
        out = np.hstack([out,FourOut])
        TableIDX += 1

    return out

P_TABLE = np.array([16, 7, 20, 21, 29, 12, 28, 17,
                    1, 15, 23, 26, 5, 18, 31, 10,
                    2, 8, 24, 14, 32, 27, 3, 9,
                    19, 13, 30, 6, 22, 11, 4, 25])

def P_box(block32: np.ndarray,pTable) -> np.ndarray:
    '''
    //input(s): block32 which is the 32 Bits coming from S-boxes
                ,pTable which is the permuation table of this system

    //output: 32-Bit as numpy array
    '''

    return Permute(block32, pTable)


def f(R: np.array,subKey: np.array, sTables: np.array):
    '''
    //input(s): R is the right half of block
                ,subkey is the subkey (حمادة هلال)
                ,sTables is the s-boxes tables

    //output: 32-Bit as numpy array
    '''

    expanded = Expansion(R)
    Xored = xorWithKey(expanded,subKey)
    SBoxesOut = diffusion(Xored,sTables)

    return P_box(SBoxesOut,P_TABLE)

def FeistelRound(L: np.ndarray, R: np.ndarray, subkey: np.ndarray, sTables: np.ndarray):
    fOut = f(R, subkey, sTables)
    Xored = np.bitwise_xor(L, fOut) 

    newR = Xored
    newL = R

    return newL,newR

def merge(L: np.array,R: np.array) -> np.array:
    return np.hstack([L,R])  #خلي بالك ان اخر P بتاخد العكس
FP_TABLE =np.array([40, 8, 48, 16, 56, 24, 64, 32,
                    39, 7, 47, 15, 55, 23, 63, 31,
                    38, 6, 46, 14, 54, 22, 62, 30,
                    37, 5, 45, 13, 53, 21, 61, 29,
                    36, 4, 44, 12, 52, 20, 60, 28,
                    35, 3, 43, 11, 51, 19, 59, 27,
                    34, 2, 42, 10, 50, 18, 58, 26,
                    33, 1, 41, 9, 49, 17, 57, 25])


def FinalPermutation(table: np.ndarray,block: np.ndarray) -> np.ndarray:
    return Permute(block, table)

def encryptBlock(block: np.array,subkeys: list, sTable: np.array) -> np.array:
    '''
    //Input(s):
        block which is the return value of DESBlocks which is 64 bit chunk of encoded plaintext
        ,subkeys which is the output of key scheduling
        ,sTable which is the s-boxes table(complete one)

    //Output: Is the the DES encryption os single block
    '''

    block = IP(IP_TABLE,block)
    l , r = splitBlock(block)

    for key in subkeys:
        l,r = FeistelRound(l,r,key,sTable)

    preFinal = merge(r,l)

    return FinalPermutation(FP_TABLE,preFinal)  #y

PC1_TABLE = np.array([57, 49, 41, 33, 25, 17, 9,
             1, 58, 50, 42, 34, 26, 18,
             10, 2, 59, 51, 43, 35, 27,
             19, 11, 3, 60, 52, 44, 36,
             63, 55, 47, 39, 31, 23, 15,
             7, 62, 54, 46, 38, 30, 22,
             14, 6, 61, 53, 45, 37, 29,
             21, 13, 5, 28, 20, 12, 4])

PC2_TABLE = np.array([14, 17, 11, 24, 1, 5,
             3, 28, 15, 6, 21, 10,
             23, 19, 12, 4, 26, 8,
             16, 7, 27, 20, 13, 2,
             41, 52, 31, 37, 47, 55,
             30, 40, 51, 45, 33, 48,
             44, 49, 39, 56, 34, 53,
             46, 42, 50, 36, 29, 32])

def PC(key: np.array,PCtable: np.array) -> np.array:
    return Permute(key,PCtable)


def RotLeft(chunk: np.array,shift: int) -> np.array:
    return np.hstack([chunk[shift:],chunk[:shift]])
def transform(c,d,shift,PCtable):
    c,d = RotLeft(c,shift),RotLeft(d,shift)
    preOut = merge(c,d)
    subkey = PC(preOut,PCtable)
    return c,d,subkey


def generateSubkeys(k):
    subkeys = []
    k = np.array(list(k),dtype=np.uint8)
    key56 = PC(k,PC1_TABLE)
    c,d = key56[:28],key56[28:]  #I included the split functionality here
    for i in range(1,17):
        if i in [1,2,9,16]:
            c,d,subkey = transform(c,d,1,PC2_TABLE)
        else:
            c,d,subkey = transform(c,d,2,PC2_TABLE)

        subkeys.append(subkey)

    return subkeys

def encrypt(subkeys,sTable):
    
    with open('y_encoded.txt','a') as encrypted:
        for block in DESBlocks('x_encoded.txt'):
            if block is not None:
                cipherBlock = encryptBlock(block,subkeys,sTable)
                encrypted.write(str.join('',map(str,cipherBlock)))
            else:
                encrypted.write('\n')

def DBlocks(file: str) -> np.array:
    with open(file, 'r') as encoded:
        for line in encoded:
            line = line.rstrip()
            while len(line) > 0:
                yield np.array(list(line[:64]), dtype=np.uint8)
                line = line[64:]
            yield None


def decryptBlock(block: np.array,subkeys: list, sTable: np.array) -> np.array:
    '''
    //Input(s):
        block which is the return value of DESBlocks which is 64 bit chunk of encoded cipher text
        ,subkeys which is the output of key scheduling
        ,sTable which is the s-boxes table(complete one)

    //Output: Is the the DES encryption os single block
    '''

    block = IP(IP_TABLE,block)
    l , r = splitBlock(block)

    
    for key in reversed(subkeys):
        l,r = FeistelRound(l,r,key,sTable)

    preFinal = merge(r,l)

    return FinalPermutation(FP_TABLE,preFinal)  #y



def removePadding(bits: str) -> str:
    lastByte = bits[-8:]
    paddingLen = int(lastByte, base=2)
    if 1 <= paddingLen <= 8:
        return bits[:-8 * paddingLen]
    return bits



def decrypt(subkeys, sTable):
    with open('x_encoded.txt', 'a') as decrypted:
        lineBuffer = ''
        for block in DBlocks('y_encoded.txt'):   
            if block is not None:
                decryptedBlock = decryptBlock(block, subkeys, sTable)
                lineBuffer += ''.join(map(str, decryptedBlock))
            else:
                lineBuffer = removePadding(lineBuffer)   
                decrypted.write(lineBuffer + '\n')
                lineBuffer = ''
                
                
def main():
    import sys
    key = '0110101110010100001100101110011001001100101110100001111111010000' #64-bit key
    subkeys = generateSubkeys(key)

    if sys.argv[1] == 'e' or sys.argv[1].lower() == 'encrypt':
        encrypt(subkeys,S_BOXES)
    elif sys.argv[1] == 'd' or sys.argv[1].lower() == 'decrypt':
        decrypt(subkeys,S_BOXES)

main()