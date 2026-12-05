import json
import os
import sys

data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets.json")

def load_data():
    if 