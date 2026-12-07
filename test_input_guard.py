"""Synthetic negative controls only; not a face/leaf accuracy benchmark."""
from PIL import Image
from input_guard import contains_face

def test_solid_colors():
    for color in ('green', 'white', 'black'):
        assert not contains_face(Image.new('RGB', (640, 480), color))

if __name__ == '__main__':
    test_solid_colors()
    print('Three synthetic negative controls passed')
