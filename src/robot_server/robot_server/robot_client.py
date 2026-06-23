#!/usr/bin/env python3

import requests
import sys

SERVER_URL = 'http://localhost:5000'


def check_status():
    response = requests.get(f'{SERVER_URL}/status')
    print('Server status:', response.json())


def move_robot(shape):
    print(f'Sending command: {shape}')
    response = requests.post(
        f'{SERVER_URL}/move',
        json={'shape': shape}
    )
    print('Response:', response.json())


def main():
    # First check server is alive
    check_status()

    # Test all 3 shapes
    for shape in ['circle', 'square', 'triangle']:
        print(f'\n--- Requesting {shape} ---')
        move_robot(shape)
        import time
        time.sleep(8)  # Wait for turtle to finish drawing


if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Allow single shape: python3 robot_client.py circle
        move_robot(sys.argv[1])
    else:
        main()
