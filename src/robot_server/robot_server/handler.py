#!/usr/bin/env python3


class RobotHandler:
    def __init__(self, robot):
        self.robot = robot

    def handle(self, shape: str) -> dict:
        shape = shape.lower().strip()

        if shape == 'circle':
            self.robot.move_circle()
            return {'status': 'success', 'shape': 'circle',
                    'message': 'Turtle drew a circle!'}

        elif shape == 'square':
            self.robot.move_square()
            return {'status': 'success', 'shape': 'square',
                    'message': 'Turtle drew a square!'}

        elif shape == 'triangle':
            self.robot.move_triangle()
            return {'status': 'success', 'shape': 'triangle',
                    'message': 'Turtle drew a triangle!'}

        elif shape == 'parallelogram':
            self.robot.move_parallelogram()
            return {'status': 'success', 'shape': 'parallelogram',
                    'message': 'Turtle drew a parallelogram!'}

        else:
            return {
                'status': 'error',
                'message': (
                    f'Unknown shape: "{shape}". '
                    f'Use circle, square, triangle, or parallelogram.'
                )
            }
