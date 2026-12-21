import time
x=[]
for i in range(20):
    x.append(bytearray(50*1024*1024))  # 50 MB each
    time.sleep(0.1)
print("survived", len(x))
