# Dumping Data from W25M512JV NOR Flash with Waveshare CH347 Adapter

This guide documents the process of dumping data from a W25M512JV NOR Flash (512M-bit, 64M-byte) using a Waveshare CH347 USB TO UART/I2C/SPI/JTAG converter on Windows. The method leverages Python with the CH347DLLA64.DLL to read the flash contents, which consists of two 256M-bit dies.

## Hardware Requirements
- W25M512JV NOR Flash. (see https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/?__locale=en&partNo=W25M512JV)
- Waveshare CH347 USB TO UART/I2C/SPI/JTAG converter connected via USB.  (see https://www.waveshare.com/wiki/USB_TO_UART/I2C/SPI/JTAG)
- Jumper wires or a breakout board to connect the flash to the adapter.

## Software Requirements
- Windows operating system.
- Python 3.x installed.
- CH347DLLA64.DLL file (from Waveshare, place in the same directory as the script).
- Text editor or IDE to run and modify the Python script.

## Connection Setup
Connect flash pins to the Waveshare CH347 adapter:
- /CS (Pin 1) to CH347 /CS.
- DO (Pin 2) to CH347 MISO.
- GND (Pin 4) to ground.
- DI (Pin 5) to CH347 MOSI.
- CLK (Pin 6) to CH347 CLK.
- VCC (Pin 8) to 3.3V.
See Pinout of the chip in the datasheet on page 7.

## Procedure
1. **Prepare the Environment**:
   - Install Python and place the CH347DLLA64.DLL in your script directory.
   - Connect the W25M512JV to the Waveshare CH347 adapter as described.

2. **Run the Script**:
   - Use the provided Python script to initialize the SPI interface and dump data.
   - If you just want to dump one of the dies, adjust line 86 of the script to "for die in [0]:" or "for die in [1]:"
   - Dump the data at least twice.

3. **Verify the Output**:
   - Check the generated files (e.g., `flash_dump_die0.bin`, `flash_dump_die1.bin`) in a hex editor.
   - Ensure the files contain the expected data (e.g., `FF` for erased areas or programmed values).
   - Compare hashes.
   - Should you get corrupted data, lower the SPI-clock (spi_cfg.iClock) in line 32 of the script. In my tests 15 MHz was stable (30 MHz resulted in corrupted data). Dumping at 15 MHz takes around 2 Minutes per die (4 min total). Also try to lower the chunk_size in line 83.
## Python Script
The python script dumps the full 64M bytes (32M per die) from the flash.

## Notes
- The clock speed is set to 15 MHz (iClock = 2) for optimal performance.
- Chunk size is set to 2048 bytes

# Technical Description of W25M512JV NOR Flash

The W25M512JV is a 512M-bit (64M-byte) serial flash memory device from Winbond.

## Key Features
- **Capacity**: 512M bits, organized as 64M bytes (Datasheet, Page 3, Table 1).
- **Dual-Die Architecture**: The chip contains two 256M-bit dies within a single package, enabling a total capacity of 64M bytes. Each die can be independently selected using the Software Die Select command (0xC2) as described on Page 29.
- **SPI Interface**: Supports Serial Peripheral Interface (SPI) with clock frequencies up to 104 MHz, offering high-speed data transfer. It operates in multiple SPI modes (e.g., Mode 0 and Mode 3) as noted on Page 10.
- **4-Byte Addressing**: Utilizes a 4-byte address mode (e.g., command 0x13) to access the full 64M-byte address space. (Page 38).
- **Voltage Range**: Operates at a supply voltage of 2.7V to 3.6V, with a typical 3.3V operation (Page 6, Electrical Characteristics).
- **Security Features**: Includes a Status Register for write protection and a unique ID, enhancing data integrity and security (Page 31 for Status Register, Page 60 for Unique ID).

## Operational Considerations
- The dual-die configuration requires proper die selection to access the correct memory segment. (Page 29)
- The chip supports advanced commands like Read Data (0x13) and Read Status (0x05), which are essential for dumping its contents. (Pages 38 and 31, respectively)