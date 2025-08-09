import ctypes
import time

# Load the DLL
ch347 = ctypes.windll.LoadLibrary("./CH347DLLA64.dll")

# Define the SPI configuration structure
class spi_config(ctypes.Structure):
    _fields_ = [
        ("iMode", ctypes.c_ubyte),
        ("iClock", ctypes.c_ubyte),
        ("iByteOrder", ctypes.c_ubyte),
        ("iSpiWriteReadInterval", ctypes.c_ushort),
        ("iSpiOutDefaultData", ctypes.c_ubyte),
        ("iChipSelect", ctypes.c_ulong),
        ("CS1Polarity", ctypes.c_ubyte),
        ("CS2Polarity", ctypes.c_ubyte),
        ("iIsAutoDeativeCS", ctypes.c_ushort),
        ("iActiveDelay", ctypes.c_ushort),
        ("iDelayDeactive", ctypes.c_ulong),
    ]

# Open the CH347 device
USB_id = 0
if ch347.CH347OpenDevice(USB_id) == -1:
    print("USB CH347 Open Failed!")
    exit()

# Initialize SPI
spi_cfg = spi_config()
spi_cfg.iMode = 0              # SPI Mode 0
spi_cfg.iClock = 2             # 0=60MHz,1=30,2=15,3=7.5,4=3.75,5=1.875,6≈0.94M,7≈0.47M
spi_cfg.iByteOrder = 1         # MSB first
spi_cfg.iSpiOutDefaultData = 0xff
spi_cfg.iChipSelect = 0x80     # Enable CS
spi_cfg.CS1Polarity = 0        # CS1 active low
spi_cfg.CS2Polarity = 0        # CS2 active low
spi_cfg.iIsAutoDeativeCS = 1   # Auto deactivate CS
spi_cfg.iActiveDelay = 0       # No delay
spi_cfg.iDelayDeactive = 0     # No delay

if ch347.CH347SPI_Init(USB_id, ctypes.byref(spi_cfg)) != 1:
    print("SPI Initialization Failed")
    ch347.CH347CloseDevice(USB_id)
    exit()
else:
    print("SPI Initialization Succeeded")

# Function to select die
def select_die(die_number):
    buffer = (ctypes.c_ubyte * 2)(0xC2, die_number)
    ch347.CH347StreamSPI4(USB_id, 0x80, 2, buffer)
    print(f"Selected Die {die_number}")

# Function to read status register
def read_status_register():
    buffer = (ctypes.c_ubyte * 2)(0x05, 0x00)
    ch347.CH347StreamSPI4(USB_id, 0x80, 2, buffer)
    status = buffer[1]
    print(f"Status Register: {hex(status)}")
    return status

# Function to wait until not busy
def wait_until_not_busy(max_wait=100):
    wait_count = 0
    while read_status_register() & 0x01 and wait_count < max_wait:
        print(f"Waiting for chip to be ready... (Count: {wait_count})")
        time.sleep(0.01)
        wait_count += 1
    if wait_count >= max_wait:
        print("Timeout waiting for chip to be ready!")

# Function to read data with 4-byte address
def read_data_4byte(start_address, num_bytes):
    cmd = [0x13, (start_address >> 24) & 0xFF, (start_address >> 16) & 0xFF,
           (start_address >> 8) & 0xFF, start_address & 0xFF]
    buffer = (ctypes.c_ubyte * (5 + num_bytes))(*cmd, *([0x00] * num_bytes))
    ch347.CH347StreamSPI4(USB_id, 0x80, 5 + num_bytes, buffer)
    print(f"Read Data command sent, first few bytes: {[hex(x) for x in buffer[5:10]]}")
    return buffer[5:]

# Dump data from both dies (start with smaller chunk)
chunk_size = 2048  # Revert to 256 bytes if issues arise
die_size = 32 * 1024 * 1024  # 32M bytes per die

for die in [0, 1]:
    select_die(die)
    wait_until_not_busy()  # Added max_wait to prevent infinite loop
    print(f"Starting dump for Die {die}")
    with open(f"flash_dump_die{die}.bin", "wb") as f:
        for addr in range(0, die_size, chunk_size):
            print(f"Attempting to read at address {hex(addr)}")
            data = read_data_4byte(addr, chunk_size)
            f.write(bytes(data))
            print(f"Written {chunk_size} bytes to file, first byte: {hex(data[0])}")

print("Data dump test completed for both dies.")

# Close the device
ch347.CH347CloseDevice(USB_id)