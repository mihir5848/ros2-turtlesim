#!/usr/bin/env python3

import json
import os

CONFIG_PATH = '/robot_ws/src/robot_server/robot_server/config.json'


def read_config() -> dict:
    """Read full config file."""
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)


def write_config(config: dict):
    """Write updated config to file."""
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=4)


def get_value(param: str) -> float:
    """Get current value of a parameter."""
    config = read_config()
    if param not in config:
        raise KeyError(f'Unknown parameter: {param}')
    return float(config[param]['value'])


def set_value(param: str, value: float) -> dict:
    """
    Set parameter value.
    Validates against min/max before saving.
    Returns dict with status and message.
    """
    config = read_config()

    if param not in config:
        return {
            'status': 'error',
            'message': f'Unknown parameter: "{param}". '
                       f'Valid params: {list(config.keys())}'
        }

    if param == '_comment':
        return {
            'status': 'error',
            'message': 'Cannot set _comment field.'
        }

    try:
        value = float(value)
    except (TypeError, ValueError):
        return {
            'status': 'error',
            'message': f'Value must be a number. Got: {value}'
        }

    min_val = config[param]['min']
    max_val = config[param]['max']
    unit = config[param]['unit']

    if value < min_val or value > max_val:
        return {
            'status': 'error',
            'message': (
                f'Value {value} is out of safe range for "{param}". '
                f'Allowed: {min_val} to {max_val} {unit}. '
                f'Reason: {config[param]["description"]}'
            )
        }

    config[param]['value'] = value
    write_config(config)

    return {
        'status': 'success',
        'message': f'{param} updated to {value} {unit}',
        'param': param,
        'value': value,
        'min': min_val,
        'max': max_val,
        'unit': unit
    }


def get_all_values() -> dict:
    """
    Return only current values for all params.
    Used by turtlesim_robot to read before drawing.
    """
    config = read_config()
    result = {}
    for key, val in config.items():
        if key != '_comment':
            result[key] = {
                'value': val['value'],
                'min': val['min'],
                'max': val['max'],
                'unit': val['unit'],
                'description': val['description']
            }
    return result
