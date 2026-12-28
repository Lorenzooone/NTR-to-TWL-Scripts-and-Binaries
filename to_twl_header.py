#!/usr/bin/python3
import os
import sys
from argparse import ArgumentParser

min_size_cartridge_read = 0x200
size_regions_twl_cartridge = 0x80000
size_twl_blowfish_region = 0x3000
old_icon_size = 0x0840
default_mbkx_settings = [0x81, 0x85, 0x89, 0x8D, 0x80, 0x84, 0x88, 0x8C, 0x90, 0x94, 0x98, 0x9C, 0x80, 0x84, 0x88, 0x8C, 0x90, 0x94, 0x98, 0x9C, 0x00, 0x00, 0x00, 0x00, 0x40, 0x37, 0xC0, 0x07, 0x00, 0x37, 0x40, 0x07, 0x00, 0x30, 0x40, 0x00, 0x40, 0x37, 0xC0, 0x07, 0x00, 0x37, 0x40, 0x07, 0x0F, 0x00, 0x00, 0x03]

gamecode_pos = 0x0C
unitcode_pos = 0x12
dsi_flags_in_ds_header_pos = 0x1C
arm9_ram_start_pos = 0x24
arm7_ram_start_pos = 0x34
total_rom_used_ntr_pos = 0x80
unk_rom_offset_pos = 0x88
ntr_rom_region_end_pos = 0x90
twl_rom_region_start_pos = 0x92
ntr_header_size = 0x160

mbkx_settings_pos = 0x180
region_flags_pos = 0x1B0
access_control_pos = 0x1B4
arm7_scfg_flags_pos = 0x1B8
dsi_flags_specific_pos = 0x1BF
device_list_offset_pos = 0x1D4
icon_title_size_pos = 0x208
eula_version_pos = 0x20E
total_rom_used_pos = 0x210
title_id_pos = 0x230
parental_control_ratings_pos = 0x2F0
twl_header_size = 0x1000

arm9i_rom_offset_pos = 0x1C0
arm9i_ram_offset_pos = 0x1C8
arm9i_size_pos = 0x1CC
arm7i_rom_offset_pos = 0x1D0
arm7i_ram_offset_pos = 0x1D8
arm7i_size_pos = 0x1DC

def is_filled_with_value(data, pos, value, length):
	for i in range(length):
		if data[pos + i] != value:
			return False
	return True

def fill_value(data, pos, value, length):
	for i in range(length):
		data[pos + i] = value

def write_list(data, pos, in_list):
	actual_in_list = list(in_list)
	for i in range(len(actual_in_list)):
		data[pos + i] = actual_in_list[i]

def write_le16(data, pos, value):
	data[pos] = value & 0xFF
	data[pos + 1] = (value >> 8) & 0xFF

def write_le32(data, pos, value):
	data[pos] = value & 0xFF
	data[pos + 1] = (value >> 8) & 0xFF
	data[pos + 2] = (value >> 16) & 0xFF
	data[pos + 3] = (value >> 24) & 0xFF

def read_le16(data, pos):
	return (data[pos]) | (data[pos + 1] << 8)

def read_le32(data, pos):
	return (data[pos]) | (data[pos + 1] << 8) | (data[pos + 2] << 16) | (data[pos + 3] << 24)

def is_rom_twl(data):
	# Technically the 2nd may not be needed? But would it launch...?
	return ((data[unitcode_pos] & 2) != 0) or ((data[dsi_flags_in_ds_header_pos] & 1) != 0)

def convert_base_rom_to_twl(data, data_arm7i, data_arm9i, ram_addr_arm7i, ram_addr_arm9i):
	out_data = data[:]
	out_data[unitcode_pos] = 2 # NTR + TWL, NTR doesn't really care about this...
	out_data[dsi_flags_in_ds_header_pos] = 1 # TWL region, no modcrypt shenanigans...

	ram_addr_arm9 = read_le32(data, arm9_ram_start_pos) # Read this data if needed
	ram_addr_arm7 = read_le32(data, arm7_ram_start_pos) # Read this data if needed

	min_size_cartridge_read_mask = 0xFFFFFFFF - (min_size_cartridge_read - 1)

	# Size processing...
	# Put the TWL data in the NTR-accessible region, no need to do stuff
	# like real TWL games and lock it in the TWL cartridge region,
	# the launcher will work properly regardless.
	size_base_ntr = read_le32(data, total_rom_used_ntr_pos)
	size_padded_ntr = (size_base_ntr + min_size_cartridge_read + (min_size_cartridge_read - 1)) & min_size_cartridge_read_mask # Account for footer...
	arm9i_insertion_pos = size_padded_ntr
	arm7i_insertion_pos = arm9i_insertion_pos + ((len(data_arm9i) + (min_size_cartridge_read - 1)) & min_size_cartridge_read_mask)
	size_total_twl = arm7i_insertion_pos + ((len(data_arm7i) + (min_size_cartridge_read - 1)) & min_size_cartridge_read_mask) # Add padded TWL data to the size
	write_le32(out_data, total_rom_used_ntr_pos, size_total_twl) # Set new size

	write_le32(out_data, unk_rom_offset_pos, 0x4BB8) # Set new value

	# Position of the TWL-mandatory blowfish data.
	# Even if unused like in this configuration, it must be there for the
	# cartridge to be properly launchable.
	num_twl_regions = (size_total_twl + (size_regions_twl_cartridge - 1)) // size_regions_twl_cartridge
	write_le16(out_data, ntr_rom_region_end_pos, num_twl_regions)
	write_le16(out_data, twl_rom_region_start_pos, num_twl_regions)
	fill_value(out_data, num_twl_regions * size_regions_twl_cartridge, 0, size_twl_blowfish_region) # Pre-clean area for blowfish stuff

	# Zero everything out
	fill_value(out_data, ntr_header_size, 0, twl_header_size - ntr_header_size)

	if(len(default_mbkx_settings) != 48):
		print("Error! MBK data too small!")

	# Default settings, work fine when launching DS titles in NTR mode
	write_list(out_data, mbkx_settings_pos, default_mbkx_settings)
	write_le32(out_data, region_flags_pos, 0xFFFFFFFF) # Make title region-free
	write_le32(out_data, access_control_pos, 0) # Useless (for now)
	write_le32(out_data, arm7_scfg_flags_pos, 0x80000000) # Bit 31 technically not needed, but why not? Bit 0-2 and 10 ensure sound is in NTR mode and works fine with old engine
	out_data[dsi_flags_specific_pos] = 0 # Make sure the touchscreen is in NDS mode
	write_le32(out_data, device_list_offset_pos, 0x02FFDC00) # Works for homebrew
	write_le32(out_data, icon_title_size_pos, old_icon_size) # Launcher seems to ignore this and read the max anyways...
	out_data[eula_version_pos] = 1 # Do it because... Yes?
	write_le32(out_data, total_rom_used_pos, (num_twl_regions * size_regions_twl_cartridge) + size_twl_blowfish_region) # Ignored by launcher, but might as well set it properly...
	write_list(out_data, title_id_pos, reversed(data[gamecode_pos:gamecode_pos + 4])) # EMAG
	write_le32(out_data, title_id_pos + 4, 0x00030000) # Mark as cartridge
	fill_value(out_data, parental_control_ratings_pos, 0x80, 0x10) # Prevent weird parental lock stuff

	# Now add the ARM9i
	if ram_addr_arm9i is None:
		ram_addr_arm9i = ram_addr_arm9 ^ 0x800000
	is_region_empty = is_filled_with_value(data, arm9i_insertion_pos, 0xFF, len(data_arm9i)) or is_filled_with_value(data, arm9i_insertion_pos, 0, len(data_arm9i))
	if not is_region_empty:
		print("ARM9i target region was not empty!")
	write_list(out_data, arm9i_insertion_pos, data_arm9i)
	write_le32(out_data, arm9i_rom_offset_pos, arm9i_insertion_pos)
	write_le32(out_data, arm9i_ram_offset_pos, ram_addr_arm9i)
	write_le32(out_data, arm9i_size_pos, len(data_arm9i))

	# Now add the ARM7i
	if ram_addr_arm7i is None:
		ram_addr_arm7i = ram_addr_arm7 ^ 0x800000
	is_region_empty = is_filled_with_value(data, arm7i_insertion_pos, 0xFF, len(data_arm7i)) or is_filled_with_value(data, arm7i_insertion_pos, 0, len(data_arm7i))
	if not is_region_empty:
		print("ARM7i target region was not empty!")
	write_list(out_data, arm7i_insertion_pos, data_arm7i)
	write_le32(out_data, arm7i_rom_offset_pos, arm7i_insertion_pos)
	write_le32(out_data, arm7i_ram_offset_pos, ram_addr_arm7i)
	write_le32(out_data, arm7i_size_pos, len(data_arm7i))

	return out_data

def handle_args():
	# Parse program's arguments
	parser = ArgumentParser()
	parser.add_argument("filename_in", help="Filename of the input NTR ROM")
	parser.add_argument("-o", "--out", dest="out_path", default=None,
						help="Filename of the output TWL ROM")
	parser.add_argument("-a7i", "--arm7i", dest="arm7i_path", default=None,
						help="Filename of the input ARM7i to be added")
	parser.add_argument("-a9i", "--arm9i", dest="arm9i_path", default=None,
						help="Filename of the input ARM9i to be added")
	parser.add_argument("-a7irp", "--arm7i_ram_pos", dest="arm7i_ram_addr", default=None,
						help="RAM address of the ARM7i")
	parser.add_argument("-a9irp", "--arm9i_ram_pos", dest="arm9i_ram_addr", default=None,
						help="RAM address of the ARM9i")
	return parser.parse_args()

def main(argv):
	try:
		args = handle_args()
	except SystemExit as e:
		print("Error while parsing arguments!")
		return

	data = []
	data_arm7i = []
	data_arm9i = []
	
	try:
		with open(args.filename_in, "rb") as f:
			data = list(f.read())
	except:
		print("Error while opening input NTR ROM")
		return
	if args.arm7i_path is not None:
		try:
			with open(args.arm7i_path, "rb") as f:
				data_arm7i = list(f.read())
		except:
			print("Error while opening input ARM7i")
			return
	if args.arm9i_path is not None:
		try:
			with open(args.arm9i_path, "rb") as f:
				data_arm9i = list(f.read())
		except:
			print("Error while opening input ARM9i")
			return
	if args.arm7i_ram_addr is not None:
		try:
			args.arm7i_ram_addr = int(args.arm7i_ram_addr, 0)
		except:
			print("Error while reading input ARM7i RAM address")
			return
	if args.arm9i_ram_addr is not None:
		try:
			args.arm9i_ram_addr = int(args.arm9i_ram_addr, 0)
		except:
			print("Error while reading input ARM9i RAM address")
			return

	# Make the size a minimum of 0x200, the size of a cartridge read.
	# For the launcher to launch this, a minimum binary is needed...
	if len(data_arm7i) < min_size_cartridge_read:
		data_arm7i += [0] * (min_size_cartridge_read - len(data_arm7i))

	# Make the size a minimum of 0x200, the size of a cartridge read.
	# For the launcher to launch this, a minimum binary is needed...
	if len(data_arm9i) < min_size_cartridge_read:
		data_arm9i += [0] * (min_size_cartridge_read - len(data_arm9i))

	if is_rom_twl(data):
		print("Error: the provided ROM is already a TWL ROM")
		return

	out_data = convert_base_rom_to_twl(data, data_arm7i, data_arm9i, args.arm7i_ram_addr, args.arm9i_ram_addr)

	print("Converted to TWL header")

	filename_in, extension_in = os.path.splitext(args.filename_in)
	extension_out = ".twl"
	if extension_in.lower() != ".dsi":
		extension_out = ".dsi"
	if args.out_path is None:
		args.out_path = filename_in + extension_out

	try:
		with open(args.out_path, "wb") as f:
			f.write(bytes(out_data))
	except:
		print("Error while writing output TWL ROM")
		print(args.out_path)
		return

	print("Correctly written to: " + str(args.out_path))
	
	print(
		"The following should happen to the output ROM:\n"
		"  - The header should be fixed via ndstool -fh\n"
		"  - The blowfish tables should be properly added via\n"
		"    DSRomEncryptor (optional: --dsidev if doing a dev build)\n"
		"  - If the secure area is decrypted it should be encrypted back\n"
		"  - The header should be fixed again via ndstool -fh\n"
		"  - The NTR ARM7 and ARM9 should be manually altered to use the proper\n"
		"    code in TWL mode and to not lock the memory regions too much via the MPU.\n" # https://problemkaputt.de/gbatek-ds-memory-control-cache-and-tcm.htm
		"  - The header should be fixed once more via ndstool -fh\n"
		"  - (Optional: converted to dev mode and devsigned if doing a dev build)"
		)

if __name__ == '__main__':
	main(sys.argv)
