import sounddevice as sd

print("Host APIs:")
for i, api in enumerate(sd.query_hostapis()):
    print(i, api["name"])

print("\nDevices:")
devices = sd.query_devices()
for i, device in enumerate(devices):
    print(f"{i}: {device['name']} (Input: {device['max_input_channels']}, Output: {device['max_output_channels']})")